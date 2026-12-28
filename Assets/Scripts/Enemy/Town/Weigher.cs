using System.Collections;
using UnityEngine;

// The Weigher, first boss. Her arena is a pair of scales and she is the heavier one (Docs/study/WORLDS.md).
//   Drop     she goes up out of the picture, a shadow lies on one pan, she comes down on it. Whoever stands on the other pan is thrown
//            up over her, and her bill is stuck in the wicker: that is the moment to hit her. Twice in phase 2, three times in phase 3.
//   Scoop    he is on her pan: the bill low, drawn back, and once along the floor. Jump it.
//   Hop      he is on the other pan: she jumps over the gap at him, and goes on with a scoop. She throws nothing (2026-12-28).
//   Pecks    three quick ones, each a step nearer.
// From a third of her life on the rope is going, and the pans do not hang still.
public class Weigher : RegionBoss {
    [Header("Hers")]
    [SerializeField] private Scales scales;
    [SerializeField] private EnemyHitbox landing;
    [SerializeField] private EnemyHitbox scoop;
    [SerializeField] private float weight = 4f;
    [Tooltip("Until the fight begins, so that his pan hangs where he can step onto it")] [SerializeField] private float asleep = 1.7f;

    [Header("Drop")]
    [SerializeField] private float squatTime = 0.45f;
    [SerializeField] private float riseSpeed = 52f;
    [SerializeField] private float above = 22f;
    [SerializeField] private float shadowTime = 0.62f;
    [SerializeField] private float fallTime = 0.17f;
    [Tooltip("How long her bill is stuck after the last one. Whoever was thrown is in the air for almost two seconds, and has to come down in time to use it")]
    [SerializeField] private float stuckTime = 1.8f;
    [SerializeField] private float betweenDrops = 0.12f;

    [Header("Scoop")]
    [SerializeField] private float drawTime = 0.46f;
    [SerializeField] private float scoopSpeed = 36f;
    [SerializeField] private float scoopRest = 0.55f;

    [Header("Hop and pecks")]
    [SerializeField] private float hopTime = 0.48f;
    [SerializeField] private float hopHigh = 6f;
    [Tooltip("The second and every later blow of a string")] [SerializeField] private float againTime = 0.24f;
    [SerializeField] private float peckStep = 2.4f;
    [SerializeField] private int ironHurts = 9;
    [SerializeField] private float lastSway = 1.1f;

    private int side = 1;
    private bool stands = true;

    protected override float Floor => scales.Top(side);
    protected override float Left => scales.Centre(side) - Scales.HalfPan;
    protected override float Right => scales.Centre(side) + Scales.HalfPan;
    protected override float Margin => 2.2f;

    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Drop", "Scoop" } : new[] { "Drop", "Scoop", "Pecks" };
    protected override string Opener(int phase) => "Drop";

    private bool SamePan => scales.SideOf(player.position.x) == side;

    protected override void Awake() {
        base.Awake();
        scales.Stand(side, asleep);
    }

    protected override void Quiet() {
        landing.gameObject.SetActive(false);
        scoop.gameObject.SetActive(false);
        health.Staggered = false;
        Show(true);
        // The first time this is called in a fight she puts her whole weight down, and his pan goes up with him. Whatever stopped
        // her in the air, she belongs on a pan again.
        if (!Fighting) return;
        stands = true;
        scales.Stand(side, weight);
    }

    protected override void Update() {
        base.Update();
        if (clips.Now == "stuck" || clips.Now == "free" || !stands) contact.enabled = false;
        if (Phase == 3) scales.Sway = lastSway;
    }

    // The pan carries her, whatever she is doing on it.
    protected override void LateUpdate() {
        base.LateUpdate();
        if (stands) transform.position = new Vector3(transform.position.x, Floor, 0f);
    }

    private void Show(bool on) {
        sprite.enabled = on;
        hurtbox.enabled = on;
    }

    protected override IEnumerator Do(string move) {
        if (move == "Drop") for (int i = phase; i > 0; i--) yield return Drop(i == 1 ? stuckTime : betweenDrops, i == phase);
        else {
            if (!SamePan) yield return Hop();
            if (move == "Pecks") yield return Pecks();
            else for (int i = 1; i <= phase; i++) yield return Scoop(i == 1, i == phase);
        }
    }

    private IEnumerator Drop(float stuckFor, bool first) {
        float squat = Windup(first ? squatTime : againTime), shadow = Windup(first ? shadowTime : shadowTime * 0.8f);
        Face();
        SoundManager.Play(SoundId.BruteTell);
        Squash(1.2f, 0.82f);
        clips.Play("squat", squat);
        yield return new WaitForSeconds(squat);
        Squash(0.8f, 1.25f);

        stands = false;
        scales.Stand(-1, 0f);
        clips.Play("rise");
        SoundManager.Play(SoundId.MatriarchGust);
        float y = transform.position.y, top = y + above;
        while (y < top) {
            y += riseSpeed * Time.deltaTime;
            Trail();
            transform.position = new Vector3(transform.position.x, y, 0f);
            yield return null;
        }
        Show(false);

        side = scales.SideOf(player.position.x);
        float x = Inside(player.position.x);
        for (float t = 0f; t < shadow; t += Time.deltaTime) {
            // It follows him for the first half, then it lies where it lies.
            if (t < shadow * 0.45f && scales.SideOf(player.position.x) == side) x = Inside(player.position.x);
            Mark(x, Mathf.Lerp(0.4f, 1f, t / shadow));
            yield return null;
        }
        Show(true);
        // Near the rim she turns inward: her bill has to hit wicker, not air.
        float off = x - scales.Centre(side);
        Face(Mathf.Abs(off) > 2f ? (off > 0f ? -1 : 1) : player.position.x >= x ? 1 : -1);
        clips.Play("fall");
        SoundManager.Play(SoundId.MatriarchDive);
        for (float t = 0f; t < fallTime; t += Time.deltaTime) {
            float k = t / fallTime;
            transform.position = new Vector3(x, Mathf.Lerp(Floor + above, Floor, k * k), 0f);
            Trail();
            // It hangs on her, and would come down with her.
            Mark(x, 1f);
            yield return null;
        }
        marker.enabled = false;
        transform.position = new Vector3(x, Floor, 0f);
        stands = true;
        scales.Stand(side, weight);
        scales.Slam(side);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.35f, 2.6f);
        Squash(1.3f, 0.74f);
        clips.Play("stuck");
        health.Staggered = true;
        yield return Hit(landing, 0.12f);
        yield return new WaitForSeconds(stuckFor);
        health.Staggered = false;
        clips.Play("free");
        yield return new WaitForSeconds(stuckFor > 0.5f ? 0.3f : 0.1f);
    }

    private IEnumerator Scoop(bool first, bool ends) {
        float draw = Windup(first ? drawTime : againTime);
        Face();
        int way = facing;
        SoundManager.Play(SoundId.EnemyTell);
        clips.Play("draw", draw);
        yield return new WaitForSeconds(draw);
        Squash(1.22f, 0.86f);
        clips.Play("scoop");
        SoundManager.Play(SoundId.MatriarchDive);
        scoop.gameObject.SetActive(true);
        float x = transform.position.x, end = Inside(way > 0 ? Right : Left);
        // Never less than a moment, or from the rim there would be no blow at all.
        for (float t = 0f; t < 0.16f || !Mathf.Approximately(x, end); t += Time.deltaTime) {
            x = Mathf.MoveTowards(x, end, scoopSpeed * Time.deltaTime);
            transform.position = new Vector3(x, transform.position.y, 0f);
            Trail();
            yield return null;
        }
        scoop.gameObject.SetActive(false);
        if (!ends) { yield return new WaitForSeconds(0.08f); yield break; }
        clips.Play("lift");
        yield return new WaitForSeconds(scoopRest);
    }

    // Over the gap to where he stands. Her pan goes up when she leaves it and his goes down when she lands.
    private IEnumerator Hop() {
        Face();
        SoundManager.Play(SoundId.BruteTell);
        Squash(1.2f, 0.82f);
        clips.Play("squat", Windup(squatTime * 0.8f));
        yield return new WaitForSeconds(Windup(squatTime * 0.8f));
        stands = false;
        scales.Stand(-1, 0f);
        Vector2 from = transform.position;
        side = scales.SideOf(player.position.x);
        float x = Inside(player.position.x);
        Squash(0.82f, 1.2f);
        SoundManager.Play(SoundId.MatriarchGust);
        for (float t = 0f; t < hopTime; t += Time.deltaTime) {
            float k = t / hopTime;
            clips.Play(k < 0.5f ? "rise" : "fall");
            transform.position = new Vector3(Mathf.Lerp(from.x, x, k), Mathf.Lerp(from.y, Floor, k) + hopHigh * 4f * k * (1f - k), 0f);
            Mark(x, 0.5f + 0.5f * k);
            Trail();
            yield return null;
        }
        marker.enabled = false;
        transform.position = new Vector3(x, Floor, 0f);
        stands = true;
        scales.Stand(side, weight);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.2f, 1.8f);
        Squash(1.3f, 0.74f);
        yield return Hit(landing, 0.1f);
        yield return new WaitForSeconds(0.12f);
    }

    private IEnumerator Pecks() {
        for (int i = 0; i < 3; i++) {
            Face();
            float draw = Windup(i == 0 ? drawTime * 0.85f : againTime);
            if (i == 0) SoundManager.Play(SoundId.EnemyTell);
            clips.Play("draw", draw);
            yield return new WaitForSeconds(draw);
            clips.Play("scoop");
            Squash(1.2f, 0.88f);
            SoundManager.Play(SoundId.MatriarchDive);
            scoop.gameObject.SetActive(true);
            float x = transform.position.x, end = Inside(x + facing * peckStep);
            for (float t = 0f; t < 0.11f; t += Time.deltaTime) {
                x = Mathf.MoveTowards(x, end, 24f * Time.deltaTime);
                transform.position = new Vector3(x, transform.position.y, 0f);
                Trail();
                yield return null;
            }
            scoop.gameObject.SetActive(false);
        }
        clips.Play("lift");
        yield return new WaitForSeconds(scoopRest);
    }

    // An iron he knocked at her.
    public bool StruckBy(Vector2 iron) {
        if (health.IsDead || !hurtbox.enabled || !hurtbox.bounds.Contains(new Vector3(iron.x, iron.y, hurtbox.bounds.center.z))) return false;
        health.TakeDamage(ironHurts, iron);
        SoundManager.PlayFrom(SoundId.Clang, iron);
        Shake(0.15f, 1.6f);
        return true;
    }

    protected override void Cleared() {
        scales.Sway = 0f;
        foreach (IronWeight i in FindObjectsByType<IronWeight>(FindObjectsSortMode.None)) Destroy(i.gameObject);
    }

    // No fall. She takes the belt off, weight by weight, her pan rises with every one, and then she is lighter than he is.
    protected override IEnumerator Ending() {
        const float each = 0.6f;
        clips.Play("dead", each * 5f);
        for (int left = 3; left >= 0; left--) {
            yield return new WaitForSeconds(each);
            scales.Stand(side, left);
            SoundManager.PlayFrom(SoundId.Clang, transform.position);
        }
        yield return new WaitForSeconds(each);
        clips.Play("light");
        stands = false;
        scales.Stand(-1, 0f);
        float y = transform.position.y;
        for (float t = 0f; t < 2.6f; t += Time.deltaTime) {
            y += Mathf.Lerp(1f, 7f, t / 2.6f) * Time.deltaTime;
            transform.position = new Vector3(transform.position.x, y, 0f);
            glow.intensity = light0 * Mathf.Lerp(1f, 3f, t / 2.6f);
            yield return null;
        }
    }
}

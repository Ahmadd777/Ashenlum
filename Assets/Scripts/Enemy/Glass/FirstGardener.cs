using System.Collections;
using UnityEngine;

// The first gardener. She keeps the sleeper asleep: whatever grows on her is cut (Docs/study/WORLDS.md).
//   Low     shears along the ground, long. Jump it.
//   High    he is over her, on a step or a gallery: she rises under him and cuts upwards. Step aside.
//   Sow     she shakes out her hat. Thorns stand where the seeds fall; a blow sends one back.
//   Twice   low, round, and low again (phase 3).
//   Weed    a step he grew stands there. She cannot leave it, whatever else she was about to do.
// One rule decides the fight: cut while the ground comes up, and the shears are in the sleeper's back. They stick, and that is the moment.
// He can wait for it, or grow a step at the right time and make her cut.
public class FirstGardener : RegionBoss {
    [Header("Hers")]
    [SerializeField] private EnemyHitbox low;
    [SerializeField] private EnemyHitbox high;
    [SerializeField] private SpatSeed seedPrefab;
    [SerializeField] private Vector2 hand = new(3f, 5f);

    [Header("Round")]
    [SerializeField] private float walk = 6.5f;
    [SerializeField] private float comesFor = 1.5f;
    [SerializeField] private float cutsFrom = 8.5f;

    [Header("Low")]
    [SerializeField] private float tellTime = 0.9f;
    [SerializeField] private float lungeSpeed = 34f, lungeFor = 7f, shutFor = 0.12f;
    [SerializeField] private float liftTime = 0.75f;
    [Tooltip("How long the shears stick, per phase")] [SerializeField] private float[] stuckTime = { 2.8f, 2.5f, 2.2f };
    [SerializeField] private float secondTell = 0.5f;

    [Header("High")]
    [SerializeField] private float aimTime = 0.8f;
    [SerializeField] private float leap = 4.6f, leapTime = 0.62f;
    [Tooltip("So far over her ground counts as over her")] [SerializeField] private float over = 3.4f;

    [Header("Sow")]
    [SerializeField] private float shakeTime = 0.85f;
    [SerializeField] private float pull = 30f, apart = 4.5f;

    private float air;
    private bool seated = true;

    // The ground is alive, so it is asked every time.
    protected override float Floor => Sleeper.GroundAt(transform.position.x);
    protected override float Margin => 1.8f;

    protected override string[] Moves(int phase) => phase switch { 1 => new[] { "Low", "Sow" }, 2 => new[] { "Low", "High", "Sow" }, _ => new[] { "Twice", "High", "Sow" } };
    protected override string Opener(int phase) => phase == 2 ? "High" : "Twice";

    private bool Over => player.position.y - Floor > over;

    protected override void Quiet() {
        low.gameObject.SetActive(false);
        high.gameObject.SetActive(false);
        health.Staggered = false;
        air = 0f;
        if (seated) { hurtbox.enabled = false; clips.Play("sit"); }
    }

    protected override void Update() {
        base.Update();
        if (clips.Now == "stuck" || clips.Now == "lift" || clips.Now == "cry") contact.enabled = false;
    }

    private void LateUpdate() {
        float ground = Mathf.Round(Floor * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;
        transform.position = new Vector3(transform.position.x, ground + air, 0f);
    }

    // A heap with a hat on it gets up.
    public IEnumerator Wake() {
        seated = false;
        clips.Play("wake", 1.2f);
        SoundManager.Play(SoundId.MotherReed);
        Shake(1.1f, 1.4f);
        yield return new WaitForSeconds(1.2f);
        clips.Play("idle");
        hurtbox.enabled = true;
    }

    protected override IEnumerator Do(string move) {
        SeedPod weed = SeedPod.Nearest(transform.position, 40f);
        if (weed != null) { yield return Weed(weed); yield break; }
        if (move == "Sow") { yield return Sow(); yield break; }
        // Somebody over her is cut from below, whatever the bag says, and nobody on the ground is.
        if (Over && phase > 1) move = "High";
        else if (Over) { yield return Sow(); yield break; }
        else if (move == "High") move = "Low";
        yield return Come(move == "High" ? 1.2f : cutsFrom);
        weed = SeedPod.Nearest(transform.position, 40f);
        if (weed != null) yield return Weed(weed);
        else if (move == "High") yield return High();
        else yield return Low(tellTime, move == "Twice");
    }

    private IEnumerator Come(float near) {
        clips.Play("walk");
        for (float t = 0f; t < comesFor && Gap > near; t += Time.deltaTime) {
            Face();
            transform.position += Vector3.right * (facing * walk * Time.deltaTime);
            if (SeedPod.Nearest(transform.position, 40f) != null) yield break;
            yield return null;
        }
    }

    private IEnumerator Weed(SeedPod weed) {
        float x = weed.transform.position.x;
        clips.Play("walk");
        // She has seen it. For a moment she forgets that he is there.
        for (float t = 0f; t < 3.4f && Mathf.Abs(x - transform.position.x) > 5f; t += Time.deltaTime) {
            Face(x > transform.position.x ? 1 : -1);
            transform.position += Vector3.right * (facing * walk * 1.7f * Time.deltaTime);
            yield return null;
        }
        Face(x > transform.position.x ? 1 : -1);
        yield return Low(tellTime * 0.85f, false, weed);
    }

    private IEnumerator Low(float tell, bool again, SeedPod weed = null) {
        if (weed == null) Face();
        SoundManager.Play(SoundId.EnemyTell);
        clips.Play("tell", Windup(tell));
        yield return new WaitForSeconds(Windup(tell));
        clips.Play("snip", 0.16f);
        SoundManager.Play(SoundId.MirrorSlash);
        low.gameObject.SetActive(true);
        float x = transform.position.x, end = Inside(x + facing * (weed == null ? lungeFor : 1.5f));
        for (float t = 0f; t < 0.2f || !Mathf.Approximately(x, end); t += Time.deltaTime) {
            x = Mathf.MoveTowards(x, end, lungeSpeed * Time.deltaTime);
            transform.position = new Vector3(x, transform.position.y, 0f);
            yield return null;
        }
        yield return new WaitForSeconds(shutFor);
        low.gameObject.SetActive(false);
        foreach (float off in new[] { 2f, 5f }) SeedPod.Nearest(transform.position + Vector3.right * (facing * off), 2.6f)?.Cut();
        SoundManager.Play(SoundId.Clang);
        if (Sleeper.Swells) { yield return Stuck(); yield break; }
        clips.Play("lift", liftTime);
        if (again) {
            yield return new WaitForSeconds(0.22f);
            yield return Low(secondTell, false);
        } else yield return new WaitForSeconds(liftTime);
    }

    // The ground came up into the blades.
    private IEnumerator Stuck() {
        clips.Play("stuck");
        health.Staggered = true;
        Sleeper.Flinch();
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.4f, 2.8f);
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.08f);
        yield return new WaitForSeconds(stuckTime[phase - 1]);
        health.Staggered = false;
        clips.Play("lift", 0.4f);
        yield return new WaitForSeconds(0.4f);
    }

    private IEnumerator High() {
        SoundManager.Play(SoundId.BruteTell);
        clips.Play("aim", Windup(aimTime));
        for (float t = 0f; t < Windup(aimTime); t += Time.deltaTime) {
            // She shuffles after him until the glint. Then the place is decided.
            if (t < Windup(aimTime) * 0.6f && Gap > 0.8f) {
                Face();
                transform.position = new Vector3(Inside(transform.position.x + facing * walk * 0.8f * Time.deltaTime), transform.position.y, 0f);
            }
            yield return null;
        }
        clips.Play("reach", 0.14f);
        SoundManager.Play(SoundId.MirrorSlash);
        high.gameObject.SetActive(true);
        for (float t = 0f; t < leapTime; t += Time.deltaTime) {
            float k = t / leapTime * 2f - 1f;
            air = leap * (1f - k * k);
            if (k > 0f) high.gameObject.SetActive(false);
            yield return null;
        }
        air = 0f;
        high.gameObject.SetActive(false);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.2f, 1.6f);
        clips.Play("lift", liftTime);
        yield return new WaitForSeconds(liftTime);
    }

    private IEnumerator Sow() {
        Face();
        SoundManager.Play(SoundId.BruteTell);
        clips.Play("shake", Windup(shakeTime));
        yield return new WaitForSeconds(Windup(shakeTime));
        clips.Play("sow");
        int n = phase + 2;
        Vector3 from = transform.position + new Vector3(hand.x * facing, hand.y, 0f);
        for (int i = 0; i < n; i++) {
            // The first at him, the others around him, near ones first.
            float off = (i + 1) / 2 * apart * (i % 2 == 0 ? 1f : -1f), x = Mathf.Clamp(player.position.x + off, Left + 0.6f, Right - 0.6f);
            float t = 0.95f + 0.09f * i;
            Instantiate(seedPrefab, from, Quaternion.identity).Launch(new Vector2((x - from.x) / t, (player.position.y - from.y) / t + 0.5f * pull * t), pull, transform);
            SoundManager.PlayFrom(SoundId.EnemyShot, from);
            yield return new WaitForSeconds(0.07f);
        }
        yield return new WaitForSeconds(0.9f);
    }

    protected override void Cleared() {
        foreach (SpatSeed s in FindObjectsByType<SpatSeed>(FindObjectsSortMode.None)) Destroy(s.gameObject);
    }

    // No blood. She sits down where she sat before, and everything she ever cut grows over her.
    protected override IEnumerator Ending() {
        air = 0f;
        clips.Play("dead", 4.4f);
        for (int i = 0; i < 5; i++) {
            SoundManager.PlayFrom(i < 2 ? SoundId.BirdFeathers : SoundId.MotherReed, transform.position);
            yield return new WaitForSeconds(1f);
        }
        Buried?.Invoke(transform.position.x, facing);
    }

    // Where the heap stays from now on.
    public System.Action<float, int> Buried;
}

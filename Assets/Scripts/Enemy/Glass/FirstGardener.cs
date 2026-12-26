using System.Collections;
using UnityEngine;

// The first gardener. She keeps the sleeper asleep: whatever grows on her is cut (Docs/study/WORLDS.md).
// HIS BLADE IS NOT WHAT HURTS HER (Docs/study/bosses.md, 4). Struck, a red seed falls out of her apron, flies past him and takes root. If it is left to bloom, everything she ever cut
// tears at her. So she leaves whatever she is doing and goes for it, and he has to keep her off it: a few blows in a row and she turns on him, for one attack. That is the time the plant needs.
//   Low     shears along the ground, long. Jump it. What he grew in front of it is cut as well, so he does not stand before his own plant.
//   High    she rises and cuts upwards. Stay on the ground, or step aside if he is over her.
//   Twice   low, round, and low again (part 3).
//   Sow     from far away she throws bindweed round his plant. While that stands it does not grow: now he is the one who weeds (from part 2).
// In part 3 two seeds fall at once, to both sides, and she runs. Every bloom stays and carries him: at the end the room is the garden she never allowed.
public class FirstGardener : RegionBoss {
    [Header("Hers")]
    [SerializeField] private EnemyHitbox low;
    [SerializeField] private EnemyHitbox high;
    [SerializeField] private Sprout sproutPrefab;
    [SerializeField] private Bindweed weedPrefab;
    [SerializeField] private SpriteRenderer vines;
    [SerializeField] private Sprite[] holds;
    [SerializeField] private Vector2 hand = new(3f, 5f);
    [Tooltip("Where the spear is. The first plant comes out of that")] [SerializeField] private Transform wound;

    [Header("What hurts her")]
    [Tooltip("What one bloom tears out of her")] [SerializeField] private int bloomWorth = 30;
    [Tooltip("What is left of a blow of his")] [SerializeField, Range(0f, 1f)] private float scratch = 0.3f;
    [Tooltip("So many blows until a seed falls")] [SerializeField] private int seedAfter = 2;
    [Tooltip("So many blows until she turns on him. For the same plant it takes one more every time: she is not drawn off for ever")] [SerializeField] private int temper = 3;
    [SerializeField] private float throws = 12f, nearest = 8f;

    [Header("Round")]
    [SerializeField] private float walk = 6.5f;
    [Tooltip("How much faster she goes for a plant, per part")] [SerializeField] private float[] hurry = { 1f, 1.2f, 1.65f };
    [SerializeField] private float comesFor = 1.5f;
    [SerializeField] private float cutsFrom = 8.5f;
    [SerializeField] private float noticeTime = 0.45f;

    [Header("Low")]
    [SerializeField] private float tellTime = 0.9f;
    [SerializeField] private float lungeSpeed = 34f, lungeFor = 7f, shutFor = 0.12f;
    [SerializeField] private float liftTime = 0.75f;
    [SerializeField] private float secondTell = 0.5f;

    [Header("High")]
    [SerializeField] private float aimTime = 0.8f;
    [SerializeField] private float leap = 4.6f, leapTime = 0.62f;
    [Tooltip("So far over her ground counts as over her")] [SerializeField] private float over = 3.4f;

    [Header("Sow")]
    [SerializeField] private float shakeTime = 0.85f;
    [SerializeField] private float sowsFrom = 8f, sowsEvery = 10f;

    private SeedPod[] pods;
    private Sprout seen, bloomed;
    private float air, sowAt;
    private bool seated = true, named, tending, tearing;
    private int anger, sinceSeed = 1, blooms, owed, drawn;

    // For the test player.
    public bool Tending => tending;
    public bool Angry => anger >= Patience;
    public int Blooms => blooms;

    // The ground is alive, so it is asked every time.
    protected override float Floor => Sleeper.GroundAt(transform.position.x);
    protected override float Margin => 1.8f;

    protected override string[] Moves(int phase) => phase == 3 ? new[] { "Twice", "High" } : new[] { "Low", "High" };

    private int Patience => temper + Mathf.Min(drawn, 2);
    private bool Over => player.position.y - Floor > over;

    protected override void Awake() {
        base.Awake();
        health.Meets = Struck;
        // Only the garden can end it.
        health.Holds = 0.01f;
    }

    protected override void Quiet() {
        low.gameObject.SetActive(false);
        high.gameObject.SetActive(false);
        vines.enabled = false;
        tending = false;
        air = 0f;
        if (seated) { hurtbox.enabled = false; clips.Play("sit"); }
    }

    protected override void Update() {
        base.Update();
        // He has to stand next to her for this fight, so standing next to her costs nothing. Only when she comes for him her body hurts.
        contact.enabled = clips.Now == "walk" && !tending;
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

    // She is at work. Something red grows out of the wound, she goes there and cuts it, and only then does she look at him: so everybody has seen what she cannot bear.
    protected override IEnumerator Enter() {
        pods = System.Array.FindAll(FindObjectsByType<SeedPod>(FindObjectsSortMode.None), p => p.transform.position.x > Left - 1f && p.transform.position.x < Right + 1f);
        foreach (SeedPod p in pods) p.transform.parent.gameObject.SetActive(false);
        yield return new WaitForSeconds(1.35f);
        Sprout first = Instantiate(sproutPrefab);
        first.Hurry(0.62f);
        first.Root(wound.position.x);
        yield return new WaitForSeconds(1f);
        yield return Tend(first);
        clips.Play("idle");
        yield return new WaitForSeconds(0.35f);
        Face();
        Cry(0.8f);
        Named();
        named = true;
        yield return new WaitForSeconds(1.2f);
    }

    protected override IEnumerator Rest() {
        yield return new WaitForSeconds(Sprout.Nearest(transform.position.x) != null ? 0.08f : phase == 1 ? 0.6f : 0.4f);
        // One that opened while she was still held by the last.
        if (owed > 0) Stagger(1f);
    }

    protected override IEnumerator Do(string move) {
        Sprout plant = Sprout.Nearest(transform.position.x);
        if (plant != null && anger < Patience) { yield return Tend(plant); yield break; }
        anger = 0;
        if (plant != null) drawn++;
        if (Over) move = "High";
        if (plant == null) yield return Come(move == "High" ? 3f : cutsFrom);
        if (move == "High") yield return High();
        else yield return Low(tellTime, move == "Twice");
    }

    private IEnumerator Come(float near) {
        clips.Play("walk");
        for (float t = 0f; t < comesFor && Gap > near; t += Time.deltaTime) {
            Face();
            transform.position += Vector3.right * (facing * walk * Time.deltaTime);
            if (Sprout.Nearest(transform.position.x) != null) yield break;
            yield return null;
        }
    }

    // HIS PLANT

    private int Struck(int damage, Vector2 from) {
        if (tearing) return damage;
        if (!named) return 0;
        anger++;
        sinceSeed++;
        if (sinceSeed >= seedAfter && Sprout.Coming() < (phase == 3 ? 2 : 1)) {
            sinceSeed = 0;
            float side = from.x >= transform.position.x ? 1f : -1f;
            // Past him, so that he already stands between her and it.
            Drop(side);
            if (phase == 3) Drop(-side);
        }
        return Mathf.Max(1, Mathf.RoundToInt(damage * scratch));
    }

    private void Drop(float side) {
        float me = transform.position.x, a = Left + 2f, b = Right - 2f, wish = me + side * throws, x = wish, best = float.MaxValue;
        // The place nearest to that which is neither at her feet nor in a plant that stands already. When the room is full she gets it easier.
        for (float to = a; to <= b; to += 0.5f) {
            float worth = Mathf.Abs(to - wish) + (Sprout.Taken(to, 4.2f) ? 40f : 0f) + 5f * Mathf.Max(0f, nearest - Mathf.Abs(to - me));
            if (worth < best) { best = worth; x = to; }
        }
        Sprout s = Instantiate(sproutPrefab);
        s.Opened += Torn;
        s.Launch((Vector2)transform.position + new Vector2(0f, 3.4f), x, 0.85f);
        SoundManager.PlayFrom(SoundId.Pickup, transform.position);
    }

    // She has seen it. Whatever else she was about to do, she goes there and cuts it.
    private IEnumerator Tend(Sprout plant) {
        tending = true;
        Face(plant.X >= transform.position.x ? 1 : -1);
        if (seen != plant) {
            seen = plant;
            drawn = 0;
            clips.Play("idle");
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            for (float t = 0f; t < noticeTime && anger < Patience; t += Time.deltaTime) yield return null;
        }
        if (phase > 1 && Mathf.Abs(plant.X - transform.position.x) > sowsFrom && Time.time > sowAt && !plant.Choked) {
            sowAt = Time.time + sowsEvery;
            yield return Sow(plant);
            yield break;
        }
        clips.Play("walk");
        while (plant != null && plant.Grows && Mathf.Abs(plant.X - transform.position.x) > 5.2f) {
            if (named && anger >= Patience) yield break;
            Face(plant.X >= transform.position.x ? 1 : -1);
            transform.position += Vector3.right * (facing * walk * hurry[phase - 1] * Time.deltaTime);
            yield return null;
        }
        if (plant == null || !plant.Grows) yield break;
        // Too near to swing: a step back first.
        for (float t = 0f; t < 0.6f && Mathf.Abs(plant.X - transform.position.x) < 2.6f; t += Time.deltaTime) {
            float x = transform.position.x - facing * walk * Time.deltaTime;
            if (!Mathf.Approximately(x, Inside(x))) break;
            transform.position = new Vector3(x, transform.position.y, 0f);
            yield return null;
        }
        yield return Low(tellTime * 0.95f, false, plant);
    }

    // The bloom opened. Everything she ever cut comes for her.
    private void Torn(Sprout s) {
        blooms++;
        owed++;
        bloomed = s;
        if (!health.IsDead) Stagger(1f);
    }

    protected override IEnumerator Down(float seconds) {
        Quiet();
        contact.gameObject.SetActive(false);
        Face(bloomed.X >= transform.position.x ? 1 : -1);
        clips.Play("cry", 0.4f);
        int times = Mathf.Max(1, owed);
        owed = 0;
        // It runs along the ground from the plant to her: that is how one knows who did it.
        float from = bloomed.X, to = transform.position.x;
        for (int i = 1; i <= 7; i++) {
            float x = Mathf.Lerp(from, to, i / 7f);
            IceBits.At(new Vector2(x, Sleeper.GroundAt(x)), 5, 0.6f, 8f, i % 2 == 0 ? Sprout.Leaf : Sprout.Petal);
            SoundManager.PlayFrom(SoundId.MotherReed, new Vector2(x, Floor));
            yield return new WaitForSeconds(0.055f);
        }
        vines.enabled = true;
        for (int i = 0; i < 3; i++) {
            vines.sprite = holds[i];
            // A blow of his in the same moment makes her safe for a breath: the tear waits for that.
            int had = health.CurrentHP;
            for (int n = 0; n < 12 && health.CurrentHP == had; n++) { Tear(i == 2, times); if (health.CurrentHP == had) yield return null; }
            if (TimeManager.Instance != null) TimeManager.Instance.HitStop(i == 2 ? 0.1f : 0.04f);
            Shake(0.25f, 1.8f + 0.5f * i);
            SoundManager.Play(i == 2 ? SoundId.BossSlam : SoundId.HitDealt);
            IceBits.At((Vector2)transform.position + Vector2.up * (1.5f + i), 9, 1.4f, 9f, i == 1 ? Sprout.Petal : Sprout.Leaf);
            yield return new WaitForSeconds(0.24f);
        }
        clips.Play("stuck");
        yield return new WaitForSeconds(0.7f);
        for (int i = 1; i >= 0; i--) { vines.sprite = holds[i]; yield return new WaitForSeconds(0.08f); }
        vines.enabled = false;
        clips.Play("lift", 0.3f);
        yield return new WaitForSeconds(0.3f);
        anger = 0;
        contact.gameObject.SetActive(true);
    }

    private void Tear(bool last, int times) {
        int worth = bloomWorth * times / 3;
        if (last && health.CurrentHP <= worth + 8) {
            health.Holds = 0f;
            worth = health.CurrentHP;
        }
        tearing = true;
        health.TakeBurn(worth, transform.position);
        tearing = false;
    }

    // HER SHEARS

    private IEnumerator Low(float tell, bool again, Sprout plant = null) {
        if (plant == null) Face();
        else Face(plant.X >= transform.position.x ? 1 : -1);
        SoundManager.Play(SoundId.EnemyTell);
        clips.Play("tell", Windup(tell));
        for (float t = 0f; t < Windup(tell); t += Time.deltaTime) {
            // Even now he can save it, up to the glint.
            if (plant != null && named && anger >= Patience && t < Windup(tell) * 0.75f) yield break;
            yield return null;
        }
        clips.Play("snip", 0.16f);
        SoundManager.Play(SoundId.MirrorSlash);
        tending = false;
        low.gameObject.SetActive(true);
        float x = transform.position.x, start = x, end = Inside(x + facing * (plant == null ? lungeFor : 1.5f));
        for (float t = 0f; t < 0.2f || !Mathf.Approximately(x, end); t += Time.deltaTime) {
            x = Mathf.MoveTowards(x, end, lungeSpeed * Time.deltaTime);
            transform.position = new Vector3(x, transform.position.y, 0f);
            Sprout.Mow(start + facing * 1.5f, x + facing * 7.6f);
            yield return null;
        }
        yield return new WaitForSeconds(shutFor);
        low.gameObject.SetActive(false);
        SoundManager.Play(SoundId.Clang);
        clips.Play("lift", liftTime);
        if (again) {
            yield return new WaitForSeconds(0.22f);
            yield return Low(secondTell, false);
        } else yield return new WaitForSeconds(liftTime);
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

    // One on each side of his plant, and one where he stands.
    private IEnumerator Sow(Sprout plant) {
        SoundManager.Play(SoundId.BruteTell);
        clips.Play("shake", Windup(shakeTime));
        for (float t = 0f; t < Windup(shakeTime); t += Time.deltaTime) yield return null;
        clips.Play("sow");
        float at = plant != null ? plant.X : player.position.x;
        Vector2 from = transform.position + new Vector3(hand.x * facing, hand.y, 0f);
        float[] to = { at - 1.5f, at + 1.5f, player.position.x };
        for (int i = 0; i < to.Length; i++) {
            if (i == 2 && Mathf.Abs(to[i] - at) < 3f) break;
            Instantiate(weedPrefab).Launch(from, Mathf.Clamp(to[i], Left + 0.8f, Right - 0.8f), 1f + 0.12f * i);
            SoundManager.PlayFrom(SoundId.EnemyShot, from);
            yield return new WaitForSeconds(0.09f);
        }
        yield return new WaitForSeconds(0.7f);
    }

    protected override void Cleared() {
        Bindweed.Clear();
        // Nobody holds it back any more.
        Sprout.HurryAll();
        if (pods != null) foreach (SeedPod p in pods) if (p != null) p.transform.parent.gameObject.SetActive(true);
    }

    // No blood. She sits down where she sat before, and everything she ever cut grows over her.
    protected override IEnumerator Ending() {
        air = 0f;
        vines.enabled = true;
        vines.sprite = holds[3];
        clips.Play("dead", 4.4f);
        for (int i = 0; i < 5; i++) {
            SoundManager.PlayFrom(i < 2 ? SoundId.BirdFeathers : SoundId.MotherReed, transform.position);
            if (i == 2) vines.sprite = holds[1];
            if (i == 3) vines.enabled = false;
            yield return new WaitForSeconds(1f);
        }
        Buried?.Invoke(transform.position.x, facing);
    }

    // Where the heap stays from now on.
    public System.Action<float, int> Buried;
}

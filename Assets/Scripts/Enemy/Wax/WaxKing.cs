using System.Collections;
using UnityEngine;

// The King of Light in a coat of wax (Docs/regions/Wax.md). To stay bright he burns his own house: every part of the fight is lower, darker and smaller than the one before,
// and so is he. Under the coat there is only an old small bird with one flame, who runs away.
public class WaxKing : RegionBoss {
    [Header("The King")]
    [SerializeField] private SinkingHall hall;
    [SerializeField] private EnemyHitbox sweepBig, sweepSmall;
    [SerializeField] private BoneFlame flame;
    [SerializeField] private CrownFlame crownFlame;
    [SerializeField] private Material plain;
    [SerializeField] private LastGift gift;
    [SerializeField] private float strides = 10f, hurries = 13f, flees = 14f, charges = 32f;
    [SerializeField] private float apart = 2.4f, volley = 0.62f;
    [Tooltip("How long he rests between two moves, in each part")] [SerializeField] private float[] rests = { 0.42f, 0.24f, 0.1f };

    private static readonly string[] Coats = { "a", "b", "c" };
    // The bit of life he keeps: he is not killed, he is taken from or given to.
    private const float Rest0 = 0.03f;
    private bool kneels, kept, given;
    private float knelt;
    public bool Kneels => kneels;
    private Gloom gloom;
    private CrownFlame thrown;

    protected override float Floor => hall != null ? hall.Top : base.Floor;
    protected override string[] Moves(int phase) => phase == 3 ? new[] { "flee" } : phase == 2 ? new[] { "sweep", "charge", "stamp", "light" } : new[] { "sweep", "stamp", "charge" };
    protected override string Opener(int phase) => phase == 2 ? "light" : phase == 1 ? "charge" : null;
    protected override float Margin => 2f;
    // The old bird has no strength left to hold out long, but nobody may skip him either.
    protected override int Part => Mathf.Max(phase, base.Part);

    protected override void Awake() {
        base.Awake();
        clips.Suit = "a";
        clips.Play("sit");
        gloom = new GameObject("Gloom").AddComponent<Gloom>();
        gloom.Wear(plain);
        gloom.Other = transform;
        health.Holds = 0.62f;
        gift.gameObject.SetActive(false);
        gift.Given += () => given = true;
        health.Meets = Met;
    }

    protected override void OnDestroy() {
        base.OnDestroy();
        if (gloom != null) Destroy(gloom.gameObject);
        if (thrown != null) Destroy(thrown.gameObject);
    }

    protected override void Update() {
        base.Update();
        // The old bird hurts nobody by being touched, and the big one not while he stoops for his flame.
        contact.enabled &= phase < 3 && clips.Now != "bare" && clips.Now != "cry";
        if (Fighting && Doing == "" || hall != null && hall.Sinking) transform.position = new Vector3(transform.position.x, Floor, 0f);
    }

    protected override void Quiet() {
        if (sweepBig != null) sweepBig.gameObject.SetActive(false);
        if (sweepSmall != null) sweepSmall.gameObject.SetActive(false);
        if (thrown != null) Destroy(thrown.gameObject);
        thrown = null;
        health.Staggered = false;
    }

    protected override IEnumerator Enter() {
        // He looks up first. He was not expecting anybody.
        yield return new WaitForSeconds(1.1f);
        Face();
        Cry(1f);
        Named();
        yield return new WaitForSeconds(1.4f);
    }

    // One of the great candles burns down for him: the floor goes, his coat runs off, and the light with it.
    protected override IEnumerator Turns() {
        health.Holds = phase == 2 ? 0.24f : Rest0;
        clips.Play("stagger");
        SoundManager.Play(SoundId.Break);
        Shake(0.6f, 2f);
        yield return new WaitForSeconds(0.8f);
        hall.Sink(phase);
        float dark = phase == 2 ? 0.45f : 1f, was = gloom.Deep;
        IceBits.At((Vector2)transform.position + Vector2.up * 2.5f, 26, 1.6f, 9f, new[] { new Color(0.6f, 0.13f, 0.16f), new Color(0.82f, 0.31f, 0.24f), new Color(1f, 0.95f, 0.86f) });
        clips.Suit = Coats[phase - 1];
        for (float t = 0f; t < 1f || hall.Sinking; t += Time.deltaTime) {
            gloom.Deep = Mathf.Lerp(was, dark, t / 3f);
            Shake(0.1f, 0.5f);
            yield return null;
        }
        gloom.Deep = dark;
        if (phase == 2) { Cry(0.8f); yield return new WaitForSeconds(0.9f); }
        else { clips.Play("hurt"); yield return new WaitForSeconds(1.4f); }
    }

    protected override IEnumerator Do(string move) => move switch {
        "sweep" => Sweep(),
        "light" => Row(),
        "stamp" => Stamp(),
        "charge" => Charge(),
        _ => Flee(),
    };

    protected override IEnumerator Rest() { yield return new WaitForSeconds(rests[phase - 1]); }

    private void Step(float speed) => Go(transform.position.x + facing * speed * Time.deltaTime, Floor);

    // The whole sleeve goes over the floor before him, and at once back again; the smaller he is, the more often. Over it, or behind him.
    private IEnumerator Sweep() {
        yield return Chase("walk", phase == 1 ? 5f : 3.8f, phase == 1 ? strides : hurries, 1.1f);
        int times = phase == 1 ? 2 : 3;
        EnemyHitbox box = phase == 1 ? sweepBig : sweepSmall;
        for (int n = 0; n < times; n++) {
            Face();
            float tell = Windup(n == 0 ? 0.48f : 0.24f);
            clips.Play("sweeptell", tell);
            if (n == 0) SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            yield return new WaitForSeconds(tell);
            clips.Play("sweep", 0.2f);
            SoundManager.PlayFrom(SoundId.GolemSlam, transform.position);
            Shake(0.12f, 1f);
            yield return Rush(transform.position.x + facing * 3.4f, 26f, box);
        }
        clips.Play("idle");
        yield return new WaitForSeconds(0.42f);
    }

    // From one end of the hall to the other and back, and where he ran the floor burns. Over him, not away from him.
    private IEnumerator Charge() {
        for (int n = 0; n < phase; n++) {
            Face();
            float tell = Windup(n == 0 ? 0.55f : 0.3f), next = transform.position.x;
            clips.Play("lighttell", tell);
            if (n == 0) SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            yield return new WaitForSeconds(tell);
            clips.Play("sweep");
            SoundManager.PlayFrom(SoundId.MatriarchDive, transform.position);
            yield return Rush(facing > 0 ? Right - 2.5f : Left + 2.5f, charges, phase == 1 ? sweepBig : sweepSmall, x => {
                if (Mathf.Abs(x - next) < 3f) return;
                next = x;
                Instantiate(flame, new Vector3(x - facing * 1.5f, Floor, 0f), Quaternion.identity);
            });
            Shake(0.2f, 1.6f);
        }
        clips.Play("idle");
        yield return new WaitForSeconds(0.4f);
    }

    // The floor burns from wall to wall but for one gap, and the gap walks. He walks with it.
    private IEnumerator Row() {
        float tell = Windup(0.6f);
        Face();
        clips.Play("lighttell", tell);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(tell);
        clips.Play("light");
        int slots = Mathf.FloorToInt((Right - Left - 1f) / apart);
        int gap = Mathf.Clamp(Mathf.RoundToInt((player.position.x - Left - 1f) / apart), 1, slots - 2), way = gap > slots / 2 ? -1 : 1;
        int rows = phase == 1 ? 4 : 5;
        for (int r = 0; r < rows; r++) {
            for (int i = 0; i < slots; i++) {
                float x = Left + 1f + (i + 0.5f) * apart;
                if (i == gap || i == gap + way || Mathf.Abs(x - transform.position.x) < 1.6f) continue;
                Instantiate(flame, new Vector3(x, Floor, 0f), Quaternion.identity);
            }
            SoundManager.PlayFrom(SoundId.Ignite, player.position);
            gap = Mathf.Clamp(gap + way, 1, slots - 2);
            yield return new WaitForSeconds(volley);
        }
        clips.Play("bare");
        yield return new WaitForSeconds(0.45f);
    }

    // He leaps at him, twice, three times. With the last one the flame falls off his head, and without it he is only a bird in a coat:
    // he runs for it. Whoever puts it out before he has it can strike him as long as he looks for another.
    private IEnumerator Stamp() {
        int times = phase + 1;
        for (int n = 0; n < times; n++) {
            Face();
            float tell = Windup(n == 0 ? 0.46f : 0.26f);
            Squash(1.2f, 0.82f);
            clips.Play("throwtell", tell);
            if (n == 0) SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            yield return new WaitForSeconds(tell);
            clips.Play("throw");
            float to = Inside(player.position.x);
            Mark(to, 0.8f);
            yield return Leap(to, phase == 1 ? 6f : 7f, phase == 1 ? 0.56f : 0.48f);
            marker.enabled = false;
            SoundManager.PlayFrom(SoundId.BossSlam, transform.position);
            Shake(0.2f, 1.8f);
            // The shadow says where he comes down, so nothing beyond the shadow may hurt.
            yield return Hit(sweepSmall, 0.06f);
        }
        float x = Inside(transform.position.x + facing * 8f);
        if (Mathf.Abs(x - transform.position.x) < 6f) x = Inside(transform.position.x - facing * 8f);
        thrown = Instantiate(crownFlame);
        thrown.Throw((Vector2)transform.position + Vector2.up * (phase == 1 ? 5.4f : 3.6f), x, hall);
        clips.Play("bare");
        health.Staggered = true;
        yield return new WaitForSeconds(0.55f);
        while (thrown != null && !thrown.Out && Mathf.Abs(thrown.transform.position.x - transform.position.x) > 0.8f) {
            Face(thrown.transform.position.x > transform.position.x ? 1 : -1);
            Step(phase == 1 ? 6f : 8f);
            yield return null;
        }
        if (thrown != null && thrown.Out) {
            clips.Play("stagger");
            SoundManager.PlayFrom(SoundId.WakerCry, transform.position);
            yield return new WaitForSeconds(1.8f);
        }
        health.Staggered = false;
        if (thrown != null) Destroy(thrown.gameObject);
        thrown = null;
        SoundManager.PlayFrom(SoundId.Ignite, transform.position);
        clips.Play("cry", 0.2f);
        yield return new WaitForSeconds(0.2f);
    }

    // Now he is the one who is afraid. He strikes only with his back to the wall, and then he jumps over the hero to get away.
    private IEnumerator Flee() {
        clips.Play("walk");
        for (float t = 0f; t < 1.4f; t += Time.deltaTime) {
            if (health.Normalized <= Rest0 + 0.01f) { yield return Kneel(); yield break; }
            int away = player.position.x > transform.position.x ? -1 : 1;
            bool wall = away < 0 ? transform.position.x < Left + 3f : transform.position.x > Right - 3f;
            if (wall && Gap < 6f) { yield return Cornered(); clips.Play("walk"); continue; }
            Face(away);
            if (!wall) { Step(flees); Trail(); }
            yield return null;
        }
        // Out of breath: he looks round.
        Face();
        clips.Play("hurt");
        yield return new WaitForSeconds(0.5f);
    }

    // The blows still in the air when he goes down do not count as an answer.
    private int Met(int damage, Vector2 from) {
        if (!kneels) return damage;
        if (Time.time > knelt + 1.6f && !given) kept = true;
        return 0;
    }

    // He cannot run any more. He holds the flame out, and what happens now is not his to say.
    private IEnumerator Kneel() {
        kneels = true;
        knelt = Time.time;
        BossBar.Hide();
        MusicDirector.Fight("");
        Face();
        clips.Play("hurt");
        yield return new WaitForSeconds(1.6f);
        gift.gameObject.SetActive(true);
        while (!kept && !given) { Face(); yield return null; }
        gift.gameObject.SetActive(false);
        clips.Play(kept ? "dead" : "idle");
        SoundManager.Play(kept ? SoundId.LampOut : SoundId.Ignite);
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        if (run != null) {
            run.defeatedBosses.Add("KingOfLum");
            GameManager.Instance.RegisterEvent(given ? "end_give" : "end_keep");
            GameManager.Instance.SaveNow();
        }
        yield return new WaitForSeconds(1.2f);
        LastWords.Say(given);
        while (true) yield return null;
    }

    private IEnumerator Cornered() {
        Face();
        clips.Play("lighttell", 0.6f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(0.42f);
        clips.Play("throw");
        for (int i = 1; i <= 3; i++) {
            float x = transform.position.x + facing * i * 2f;
            if (x > Left + 0.5f && x < Right - 0.5f) Instantiate(flame, new Vector3(x, Floor, 0f), Quaternion.identity);
            yield return new WaitForSeconds(0.06f);
        }
        yield return new WaitForSeconds(0.25f);
        clips.Play("walk");
        yield return Leap(transform.position.x + facing * 15f, 6f, 0.52f);
    }

    protected override void Cleared() {
        foreach (BoneFlame f in FindObjectsByType<BoneFlame>(FindObjectsSortMode.None)) Destroy(f.gameObject);
    }
}

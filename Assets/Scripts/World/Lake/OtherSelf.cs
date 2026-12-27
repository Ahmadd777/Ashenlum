using System.Collections;
using UnityEngine;

// His own picture in the ice. One day it stopped doing what he does.
// It is as small and as quick as he is. While they are on the same side it is a duel; its fire grows before every blow.
// It never lies about and waits. Struck while it stands ready it turns the blade aside and answers at once. It is open for the half second after its own
// blows, from behind, and when both strike in the same moment: then the blades meet and it is thrown back.
//   CUT    it runs up, one stroke, and a second one the other way
//   DASH   low, straight through him; later it sends a wave back from where it stops
//   DIVE   over his head and down, through the ice: that is how it gets to the other side
// While it is on the other side it walks foot against foot with him, and then:
//   UNDER  it knocks, the ice cracks where he stands, and it comes up through it
//   KNOCKS three times, a spear of ice each time, where he is
// The hole it leaves is the way to it. Whoever goes through it at once finds it unprepared.
// It cannot be killed: it is he. In the end it is out of light, and he has to give it some of his.
public class OtherSelf : RegionBoss {
    [Header("Its own")]
    [SerializeField] private EnemyHitbox blade;
    [SerializeField] private EnemyHitbox back, body, heel, crown;
    [SerializeField] private IceWave wave;
    [SerializeField] private Upthrust spear;
    [SerializeField] private OtherSelfGift gift;

    [Header("Moves")]
    [SerializeField] private float runs = 15f;
    [SerializeField] private float dashes = 25f, dives = 36f, high = 8.5f, warns = 0.85f, gapes = 4.5f, follows = 1.5f, bare = 0.55f, meets = 0.3f, reels = 0.9f, answers = 0.34f, caught = 1.8f, knockEvery = 0.62f;

    private bool below, given, turned;
    private float strikesAt = -9f;
    private int backs;
    private bool clashed;
    private float clashedAt = -9f;
    private int lurked;
    private LakeTwins twins;

    public bool Below => below;
    // Whoever plays it for a test has to know where it will come up.
    public float ComesAt { get; private set; } = float.NaN;
    private bool Apart => player != null && Lake.Here != null && Lake.Here.IsBelow(player.position.y) != below;

    protected override float Floor => Lake.Here != null ? Lake.Here.Level(below) : base.Floor;
    protected override float Margin => 1.2f;
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "CUT", "DASH" } : phase == 2 ? new[] { "CUT", "DASH", "DIVE" } : new[] { "CUT", "DASH", "DIVE", "CUT" };
    protected override string Opener(int phase) => "DIVE";

    protected override void Awake() {
        base.Awake();
        gift.gameObject.SetActive(false);
        gift.Given += () => given = true;
        health.Meets = Met;
        visual.gameObject.SetActive(false);
    }

    protected override void Update() => contact.enabled = false;

    protected override void Quiet() {
        foreach (EnemyHitbox h in new[] { blade, back, body, heel, crown }) if (h != null) h.gameObject.SetActive(false);
        ComesAt = float.NaN;
    }

    protected override void Cleared() {
        foreach (IceWave w in FindObjectsByType<IceWave>(FindObjectsSortMode.None)) Destroy(w.gameObject);
        if (ThinIce.Here != null) ThinIce.Here.Heal();
    }

    // What becomes of his blow.
    private int Met(int damage, Vector2 from) {
        bool behind = (from.x - transform.position.x) * facing < -0.3f, open = health.Staggered || clips.Now is "spent" or "stagger" or "land" or "fall" or "brake" or "kneel";
        // Two in the back. For the third it has turned round.
        if (open || behind && ++backs <= 2) return damage;
        if (behind) { backs = 0; Face(); }
        Vector2 between = new((transform.position.x + from.x) * 0.5f, transform.position.y + 0.9f);
        float left = strikesAt - Time.time;
        // Both in the same moment. It does not fall for that twice running.
        if (left > -0.08f && left < meets && Time.time - clashedAt > 4f) {
            clashed = true;
            clashedAt = Time.time;
            IceBits.At(between, 14, 0.6f, 9f, IceBits.Hot);
            SoundManager.PlayFrom(SoundId.HammerFalls, between);
            Stagger(reels);
            return damage;
        }
        SoundManager.PlayFrom(SoundId.Clang, between);
        PixelSpark.Show(between, facing > 0, false);
        turned = true;
        return 0;
    }

    // The blades have met: it is thrown back over the ice, and he has to run if he wants to use it.
    protected override IEnumerator Down(float seconds) {
        if (!clashed) { yield return base.Down(seconds); yield break; }
        clashed = false;
        Quiet();
        clips.Play("stagger", 0.3f);
        Shake(0.3f, 2.2f);
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.12f);
        yield return Slides(player.position.x > transform.position.x ? -6.5f : 6.5f, 0.3f);
        yield return new WaitForSeconds(seconds);
        turned = false;
    }

    // Between two moves it circles him. It does not sleep.
    protected override IEnumerator Rest() {
        float time = phase == 1 ? 0.55f : phase == 2 ? 0.4f : 0.3f;
        for (float t = 0f; t < time && !turned; t += Time.deltaTime) { if (!Apart) Face(); yield return null; }
    }

    // THE MEETING. It stands exactly where his reflection stood, and the reflection is gone.
    public void Appear(Transform him, bool right) {
        player = him;
        twins = FindFirstObjectByType<LakeTwins>();
        below = !Lake.Here.IsBelow(him.position.y);
        Go(him.position.x, Floor);
        Face(right ? 1 : -1);
        visual.gameObject.SetActive(true);
        clips.Play("idle");
        if (twins != null) twins.Alone = true;
    }

    public void Show(string clip, float time = 0f) => clips.Play(clip, time);
    public void Look() => Face();

    protected override IEnumerator Do(string move) {
        if (Apart) {
            turned = false;
            backs = 0;
            lurked++;
            if (phase > 1 && lurked % 2 == 0) yield return Knocks();
            yield return Under();
            yield break;
        }
        if (turned) { yield return Answer(); yield break; }
        switch (move) {
            case "CUT": yield return Cut(); break;
            case "DASH": yield return Dash(); break;
            default: yield return Dive(); break;
        }
    }

    // ON HIS SIDE

    private IEnumerator Near(float want, float most) {
        for (float t = 0f; t < most && Gap > want && !Apart && !turned; t += Time.deltaTime) {
            Face();
            Now("run");
            Go(transform.position.x + facing * runs * Time.deltaTime, Floor);
            yield return null;
        }
    }

    private void Now(string clip) { if (clips.Now != clip) clips.Play(clip); }

    private IEnumerator Slides(float way, float time) {
        float from = transform.position.x;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float k = t / time;
            Go(from + way * (1f - (1f - k) * (1f - k)), Floor);
            yield return null;
        }
    }

    // It has turned his blade aside, and here is its own.
    private IEnumerator Answer() {
        turned = false;
        Face();
        clips.Play("tell2", answers);
        strikesAt = Time.time + answers;
        yield return new WaitForSeconds(answers);
        clips.Play("cut2", 0.3f);
        SoundManager.PlayFrom(SoundId.MirrorSlash, transform.position);
        StartCoroutine(Hit(back, 0.14f));
        yield return Slides(facing * 3f, 0.2f);
        yield return Spent(bare);
    }

    private IEnumerator Cut() {
        yield return Near(4.6f, 1.1f);
        if (turned) { yield return Answer(); yield break; }
        Face();
        clips.Play("tell", Windup(0.62f));
        strikesAt = Time.time + Windup(0.62f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(Windup(0.62f));
        turned = false;
        clips.Play("cut", 0.3f);
        SoundManager.PlayFrom(SoundId.MirrorSlash, transform.position);
        StartCoroutine(Hit(blade, 0.14f));
        yield return Slides(facing * 4.2f, 0.2f);
        yield return new WaitForSeconds(0.12f);
        if (!Apart) {
            Face();
            clips.Play("tell2", Windup(0.5f));
            strikesAt = Time.time + Windup(0.5f);
            yield return new WaitForSeconds(Windup(0.5f));
            clips.Play("cut2", 0.3f);
            SoundManager.PlayFrom(SoundId.MirrorSlash, transform.position);
            StartCoroutine(Hit(back, 0.14f));
            yield return Slides(facing * 3.4f, 0.2f);
            yield return new WaitForSeconds(0.1f);
        }
        yield return Spent(bare);
    }

    private IEnumerator Dash() {
        // It needs room for that.
        if (Gap < 5f) {
            Face();
            float away = Mathf.Abs(transform.position.x - Left) > Mathf.Abs(Right - transform.position.x) ? -1f : 1f;
            clips.Play("leap", 0.2f);
            yield return Arc(new Vector2(Inside(transform.position.x + away * 8f), Floor), 2.6f, 0.42f);
        }
        Face();
        clips.Play("low", Windup(0.72f));
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(Windup(0.72f));
        clips.Play("dash");
        SoundManager.PlayFrom(SoundId.MirrorDash, transform.position);
        body.gameObject.SetActive(true);
        float to = Inside(player.position.x + facing * 6f);
        while (Mathf.Abs(to - transform.position.x) > 0.3f) {
            Go(Mathf.MoveTowards(transform.position.x, to, dashes * Time.deltaTime), Floor);
            yield return null;
        }
        body.gameObject.SetActive(false);
        clips.Play("brake", 0.2f);
        yield return new WaitForSeconds(0.2f);
        if (phase > 1 && !Apart) {
            // The wave comes back from where it stopped.
            Face();
            clips.Play("tell2", Windup(0.42f));
            yield return new WaitForSeconds(Windup(0.42f));
            clips.Play("cut2", 0.28f);
            SoundManager.PlayFrom(SoundId.MirrorSlam, transform.position);
            Wave(transform.position.x + facing * 1.4f, facing);
            yield return new WaitForSeconds(0.28f);
        }
        yield return Spent(bare);
    }

    private IEnumerator Dive() {
        Face();
        clips.Play("low", 0.3f);
        yield return new WaitForSeconds(0.3f);
        clips.Play("leap", 0.3f);
        SoundManager.PlayFrom(SoundId.Jump, transform.position);
        Vector2 from = transform.position;
        for (float t = 0f; t < 0.42f; t += Time.deltaTime) {
            float k = t / 0.42f;
            Go(Mathf.Lerp(from.x, Over(player.position.x), k * k * (3f - 2f * k)), Floor + high * (1f - (1f - k) * (1f - k)));
            yield return null;
        }
        // It hangs over him and lets him see where it will come down.
        float x = Over(player.position.x);
        ComesAt = x;
        clips.Play("hang", Windup(0.5f));
        SoundManager.PlayFrom(SoundId.EnemyDive, transform.position);
        for (float t = 0f; t < Windup(0.5f); t += Time.deltaTime) {
            Go(Mathf.MoveTowards(transform.position.x, x, 14f * Time.deltaTime), Floor + high);
            Mark(x, 0.4f + 0.6f * t / Windup(0.5f));
            yield return null;
        }
        marker.enabled = false;
        clips.Play("dive");
        heel.gameObject.SetActive(true);
        while (transform.position.y > Floor + 0.1f) {
            Go(x, Mathf.MoveTowards(transform.position.y, Floor, dives * Time.deltaTime));
            yield return null;
        }
        heel.gameObject.SetActive(false);
        ComesAt = float.NaN;
        Shake(0.25f, 1.8f);
        SoundManager.PlayFrom(SoundId.MirrorSlam, transform.position);
        Wave(x + 1.2f, 1);
        Wave(x - 1.2f, -1);
        bool open = ThinIce.Here != null && (ThinIce.Here.Break(x, 0.02f, gapes) || ThinIce.Here.Open(x));
        if (!open) { clips.Play("land", 0.2f); yield return new WaitForSeconds(0.2f); yield return Spent(bare); yield break; }

        // Through. It comes out on the other side like he would.
        yield return null;
        below = !below;
        Go(x, Floor - 0.6f);
        clips.Play("fall");
        float side = x > Middle ? -1f : 1f;
        yield return Arc(new Vector2(Inside(x + side * 4.4f), Floor), 4.5f, 0.75f);
        clips.Play("land", 0.2f);
        yield return new WaitForSeconds(0.2f);
        // He went after it.
        if (!Apart) { yield return Spent(bare); yield break; }
        for (float t = 0f; t < 0.7f; t += Time.deltaTime) { Now("idle"); if (!Apart) { Surprised(); yield break; } yield return null; }
    }

    // Holes are only made where both sides are free.
    private float Over(float x) {
        x = Inside(x);
        for (float d = 0f; d < 6f; d += 0.5f) {
            if (ThinIce.Here == null || ThinIce.Here.Breaks(x + d)) return Inside(x + d);
            if (ThinIce.Here.Breaks(x - d)) return Inside(x - d);
        }
        return x;
    }

    private void Wave(float x, int way) => Instantiate(wave, new Vector3(x, Floor, 0f), Quaternion.identity).Run(way);

    private void Surprised() {
        clips.Play("stagger", 0.4f);
        Stagger(caught);
    }

    private IEnumerator Spent(float seconds) {
        turned = false;
        clips.Play("spent");
        for (float t = 0f; t < seconds; t += Time.deltaTime) yield return null;
    }

    private IEnumerator Arc(Vector2 to, float rise, float time) {
        Vector2 from = transform.position;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float k = t / time;
            Go(Mathf.Lerp(from.x, to.x, k), Mathf.Lerp(from.y, to.y, k) + rise * 4f * k * (1f - k));
            yield return null;
        }
        Go(to.x, to.y);
    }

    // FROM THE OTHER SIDE

    // Foot against foot, a little late. False when he came through to it in the meantime.
    private IEnumerator Follow(float seconds) {
        for (float t = 0f; t < seconds; t += Time.deltaTime) {
            if (!Apart) yield break;
            float d = Over(player.position.x) - transform.position.x;
            if (Mathf.Abs(d) > 0.3f) {
                Face(d > 0f ? 1 : -1);
                Now("run");
                Go(Mathf.MoveTowards(transform.position.x, transform.position.x + d, runs * 1.05f * Time.deltaTime), Floor);
            } else Now("idle");
            yield return null;
        }
    }

    private IEnumerator Under() {
        yield return Follow(Windup(follows));
        if (!Apart) { Surprised(); yield break; }
        float x = Over(player.position.x), warn = Windup(warns);
        Go(x, Floor);
        ComesAt = x;
        Face();
        clips.Play("knock", warn);
        SoundManager.PlayFrom(SoundId.BellToll, player.position);
        bool breaks = ThinIce.Here != null && ThinIce.Here.Break(x, warn, gapes);
        for (float t = 0f; t < warn; t += Time.deltaTime) {
            // Where it is open already nothing cracks. There the water boils.
            if (!breaks && Mathf.Repeat(t, 0.16f) < Time.deltaTime) IceBits.At(new Vector2(x, Lake.Here.Level(!below)), 4, 1.2f, 8f);
            if (!Apart) { Surprised(); yield break; }
            yield return null;
        }

        below = !below;
        clips.Play("burst", 0.42f);
        SoundManager.PlayFrom(SoundId.MirrorSlash, transform.position);
        Shake(0.25f, 1.6f);
        crown.gameObject.SetActive(true);
        for (float t = 0f; t < 0.34f; t += Time.deltaTime) {
            float k = t / 0.34f;
            Go(x, Floor - 1f + 7.5f * (1f - (1f - k) * (1f - k)));
            yield return null;
        }
        crown.gameObject.SetActive(false);
        ComesAt = float.NaN;
        clips.Play("fall");
        float side = player.position.x > x ? 1f : -1f;
        if (Inside(x + side * 4.6f) != x + side * 4.6f) side = -side;
        yield return Arc(new Vector2(x + side * 4.6f, Floor), 0.6f, 0.5f);
        clips.Play("land", 0.2f);
        yield return new WaitForSeconds(0.2f);
        yield return Spent(bare + 0.25f);
    }

    private IEnumerator Knocks() {
        yield return Follow(0.6f);
        for (int i = 0; i < (phase == 3 ? 4 : 3) && Apart; i++) {
            float x = Inside(player.position.x);
            Go(x, Floor);
            clips.Play("knock", knockEvery);
            SoundManager.PlayFrom(SoundId.HitDealt, player.position);
            Instantiate(spear, new Vector3(x, Lake.Here.Level(!below), 0f), Quaternion.identity).Rise(Windup(0.62f), 0.4f);
            for (float t = 0f; t < knockEvery; t += Time.deltaTime) yield return null;
        }
        Now("idle");
        yield return new WaitForSeconds(0.35f);
    }

    // THE END. It is out of light. He knows how that is.
    protected override IEnumerator Ending() {
        if (Apart) { below = !below; Go(player.position.x + 2.5f, Floor); }
        clips.Play("kneel", 1.2f);
        for (float t = 0f; t < 1.2f; t += Time.deltaTime) {
            Go(transform.position.x, Mathf.MoveTowards(transform.position.y, Floor, 20f * Time.deltaTime));
            glow.intensity = light0 * (1f - t / 1.2f);
            yield return null;
        }
        MusicDirector.Fight("");
        gift.gameObject.SetActive(true);
        while (!given) {
            // The two of them stay on one side.
            if (Apart) { below = !below; Go(player.position.x + (player.position.x > Middle ? -2.5f : 2.5f), Floor); }
            yield return null;
        }
        gift.gameObject.SetActive(false);
        Face();
        clips.Play("warm", 1.7f);
        for (float t = 0f; t < 1.9f; t += Time.deltaTime) { glow.intensity = light0 * 2f * Mathf.Clamp01(t / 1.4f); yield return null; }
        clips.Play("whole");
        yield return new WaitForSeconds(1.3f);

        // Back to where it belongs: under his feet.
        SoundManager.Play(SoundId.Reveal);
        LakeRing.At(new Vector2(transform.position.x, Lake.Here.Middle(below)), 5f);
        if (twins != null) { twins.Alone = false; twins.Warm = true; }
    }
}

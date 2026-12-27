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
    [SerializeField] private float strides = 4.6f, hurries = 7f, flees = 9.5f;
    [SerializeField] private float apart = 2.4f, volley = 0.85f;
    [Tooltip("How long he rests between two moves, in each part")] [SerializeField] private float[] rests = { 0.4f, 0.25f, 0.1f };

    private static readonly string[] Coats = { "a", "b", "c" };
    private Gloom gloom;
    private CrownFlame thrown;

    protected override float Floor => hall != null ? hall.Top : base.Floor;
    protected override string[] Moves(int phase) => phase == 3 ? new[] { "flee" } : new[] { "sweep", "light", "throw" };
    protected override string Opener(int phase) => phase == 2 ? "light" : null;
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
    }

    protected override void OnDestroy() {
        base.OnDestroy();
        if (gloom != null) Destroy(gloom.gameObject);
        if (thrown != null) Destroy(thrown.gameObject);
    }

    protected override void Update() {
        base.Update();
        // The old bird hurts nobody by being touched, and the big one not while he stoops for his flame.
        contact.enabled &= phase < 3 && clips.Now != "bare";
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
        health.Holds = phase == 2 ? 0.24f : 0f;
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
        "throw" => Throw(),
        _ => Flee(),
    };

    protected override IEnumerator Rest() { yield return new WaitForSeconds(rests[phase - 1]); }

    private void Step(float speed) => Go(transform.position.x + facing * speed * Time.deltaTime, Floor);

    // The whole sleeve goes over the floor before him. Over it, or away.
    private IEnumerator Sweep() {
        float reach = phase == 1 ? 5f : 3.8f;
        int times = phase == 1 ? 1 : 2;
        for (int n = 0; n < times; n++) {
            clips.Play("walk");
            for (float t = 0f; t < 1.3f && Gap > reach; t += Time.deltaTime) { Face(); Step(phase == 1 ? strides : hurries); yield return null; }
            Face();
            float tell = Windup(n == 0 ? 0.64f : 0.5f);
            clips.Play("sweeptell", tell);
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            yield return new WaitForSeconds(tell);
            clips.Play("sweep", 0.3f);
            SoundManager.PlayFrom(SoundId.GolemSlam, transform.position);
            Shake(0.15f, 1f);
            EnemyHitbox box = phase == 1 ? sweepBig : sweepSmall;
            box.gameObject.SetActive(true);
            for (float t = 0f; t < 0.2f; t += Time.deltaTime) { Step(9f); yield return null; }
            box.gameObject.SetActive(false);
            yield return new WaitForSeconds(n == times - 1 ? 0.5f : 0.2f);
        }
    }

    // The floor burns from wall to wall but for one gap, and the gap walks. He walks with it.
    private IEnumerator Row() {
        float tell = Windup(0.75f);
        Face();
        clips.Play("lighttell", tell);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(tell);
        clips.Play("light");
        int slots = Mathf.FloorToInt((Right - Left - 1f) / apart);
        int gap = Mathf.Clamp(Mathf.RoundToInt((player.position.x - Left - 1f) / apart), 1, slots - 2), way = gap > slots / 2 ? -1 : 1;
        int rows = phase == 1 ? 5 : 6;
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
        yield return new WaitForSeconds(0.8f);
    }

    // Without the flame he is only a bird in a coat. He has to go and get it, and the way leads past the hero.
    private IEnumerator Throw() {
        Face();
        float tell = Windup(0.62f);
        clips.Play("throwtell", tell);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(tell);
        clips.Play("throw");
        float x = Inside(player.position.x);
        if (Mathf.Abs(x - transform.position.x) < 7f) x = Inside(transform.position.x + facing * 7f);
        thrown = Instantiate(crownFlame);
        thrown.Throw((Vector2)transform.position + Vector2.up * (phase == 1 ? 5.4f : 3.6f), x, hall);
        yield return new WaitForSeconds(0.9f);
        clips.Play("bare");
        health.Staggered = true;
        float speed = phase == 1 ? 2.6f : 3.6f;
        while (thrown != null && !thrown.Out && Mathf.Abs(thrown.transform.position.x - transform.position.x) > 0.8f) {
            Face(thrown.transform.position.x > transform.position.x ? 1 : -1);
            Step(speed);
            yield return null;
        }
        if (thrown != null && thrown.Out) {
            clips.Play("stagger");
            SoundManager.PlayFrom(SoundId.WakerCry, transform.position);
            yield return new WaitForSeconds(2.2f);
        }
        health.Staggered = false;
        if (thrown != null) Destroy(thrown.gameObject);
        thrown = null;
        SoundManager.PlayFrom(SoundId.Ignite, transform.position);
        clips.Play("cry", 0.3f);
        yield return new WaitForSeconds(0.4f);
    }

    // Now he is the one who is afraid. He strikes only with his back to the wall, and then he jumps over the hero to get away.
    private IEnumerator Flee() {
        clips.Play("walk");
        for (float t = 0f; t < 2.2f; t += Time.deltaTime) {
            int away = player.position.x > transform.position.x ? -1 : 1;
            bool wall = away < 0 ? transform.position.x < Left + 3f : transform.position.x > Right - 3f;
            if (wall && Gap < 6f) { yield return Cornered(); clips.Play("walk"); continue; }
            Face(away);
            if (!wall) Step(flees);
            yield return null;
        }
        // Out of breath: he looks round.
        Face();
        clips.Play("hurt");
        yield return new WaitForSeconds(0.9f);
    }

    private IEnumerator Cornered() {
        Face();
        clips.Play("lighttell", 0.6f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(0.6f);
        clips.Play("throw");
        for (int i = 1; i <= 3; i++) {
            float x = transform.position.x + facing * i * 2f;
            if (x > Left + 0.5f && x < Right - 0.5f) Instantiate(flame, new Vector3(x, Floor, 0f), Quaternion.identity);
            yield return new WaitForSeconds(0.12f);
        }
        yield return new WaitForSeconds(0.5f);
        float from = transform.position.x, to = Inside(from + facing * 14f);
        clips.Play("walk");
        for (float t = 0f; t < 0.8f; t += Time.deltaTime) {
            float k = t / 0.8f;
            Go(Mathf.Lerp(from, to, k), Floor + 6f * 4f * k * (1f - k));
            yield return null;
        }
        Go(to, Floor);
    }

    protected override void Cleared() {
        foreach (BoneFlame f in FindObjectsByType<BoneFlame>(FindObjectsSortMode.None)) Destroy(f.gameObject);
    }
}

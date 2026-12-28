using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// The Swift (Docs/regions/Swift.md), the hardest fight of the game and on nobody's way. He has never stood on the ground. He fights in lines: a line stands in the air, and then he
// has been there. The hero has one point of life in here, so every line is the last one. He can only be hit where a line ends and he turns: go to him, not away from him.
//   Lines   one after the other, each through where the hero is now
//   Net     many at once, with one place left to stand in
//   Comb    straight down, every second lane, and then the others
// His bar runs out, he falls - and opens his wings a hand above the stone. The second half is twice as quick, and at the end of it the light goes.
public class Swift : RegionBoss {
    [Header("His")]
    [SerializeField] private Material plain;
    [SerializeField] private float speed = 95f, high = 15f;
    [Tooltip("The first warning of a string, and every later one, in each part")] [SerializeField] private float[] first = { 0.5f, 0.42f, 0.36f }, again = { 0.34f, 0.27f, 0.22f };
    [Tooltip("How long he turns at the end of a string")] [SerializeField] private float[] turns = { 0.85f, 0.7f, 0.6f };
    [SerializeField] private int[] strings = { 3, 5, 7 };

    private static int tries;
    private readonly List<SwiftLine> lines = new();
    private PlayerHealth his;
    private Collider2D body;
    private Gloom gloom;
    private bool risen, lost;
    private Vector2 home;
    private RegionEncounter room;

    // What the ones who try it will count.
    public static int Tries => tries;

    public bool Open => hurtbox.enabled;
    // For the test player: where it is safe, if there is such a place just now.
    public float Safe { get; private set; } = float.NaN;
    public Vector2 Ends { get; private set; }
    public float Ground => Floor;
    public float LeftEnd => Left;
    public float RightEnd => Right;

    // Two bars out of one life. Part one is the first of them.
    protected override int Part => !risen ? 1 : health.Normalized > 0.24f ? 2 : 3;
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Lines", "Net" } : new[] { "Lines", "Net", "Comb" };
    protected override string Opener(int phase) => phase == 1 ? "Lines" : "Net";
    protected override float Margin => 1f;

    protected override void Awake() {
        base.Awake();
        health.Holds = 0.5f;
        home = transform.position;
        gloom = new GameObject("Gloom").AddComponent<Gloom>();
        gloom.Wear(plain);
        gloom.Other = transform;
    }

    protected override void OnDestroy() {
        base.OnDestroy();
        if (gloom != null) Destroy(gloom.gameObject);
        Clear();
    }

    protected override void Quiet() {
        if (health != null) hurtbox.enabled = false;
        Safe = float.NaN;
    }

    private void Clear() {
        foreach (SwiftLine l in lines) if (l != null) Destroy(l.gameObject);
        lines.Clear();
    }

    protected override void Update() {
        contact.enabled = false;
        if (!Fighting || health.IsDead) {
            if (!Fighting) transform.position += Vector3.up * (Mathf.Sin(Time.time * 2f) * 0.4f * Time.deltaTime);
            return;
        }
        if (his == null) { his = player.GetComponentInParent<PlayerHealth>(); body = player.GetComponent<Collider2D>(); }
        // The rule of this place.
        if (his.CurrentHP > 1) his.Drain(his.CurrentHP - 1);
    }

    private float Bar => risen ? Mathf.Clamp01(health.Normalized / 0.5f) : Mathf.Clamp01((health.Normalized - 0.5f) / 0.5f);

    protected override IEnumerator Enter() {
        tries++;
        Face();
        // The first time he lets himself be looked at. After that nobody has to wait.
        if (tries == 1) yield return new WaitForSeconds(1f);
        Cry(0.4f);
        BossBar.Show("The Swift", () => health == null || health.IsDead ? 0f : Bar, new float[0]);
        yield return new WaitForSeconds(tries == 1 ? 0.8f : 0.35f);
    }

    protected override IEnumerator Turns() {
        if (phase == 3) {
            Cry(0.5f);
            for (float t = 0f; t < 0.7f; t += Time.deltaTime) { gloom.Deep = t / 0.7f; yield return null; }
            gloom.Deep = 1f;
        }
    }

    protected override IEnumerator Rest() { yield return new WaitForSeconds(phase == 1 ? 0.25f : 0.1f); }

    protected override IEnumerator Do(string move) {
        yield return move == "Net" ? Net() : move == "Comb" ? Comb() : Lines();
        if (!risen && health.Normalized <= 0.505f) yield return Rises();
    }

    // No black picture, no walk back: the line stands white for a breath, and he is at the edge of the stone again.
    private IEnumerator Lost() {
        SoundManager.Play(SoundId.HitTaken);
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.3f);
        Shake(0.25f, 2.4f);
        yield return new WaitForSeconds(0.12f);
        if (SwiftRoad.Here != null) SwiftRoad.Here.Fall(new Vector2(Left + 3.4f, Floor + 0.86f));
        Clear();
        visual.gameObject.SetActive(true);
        gloom.Deep = 0f;
        risen = lost = false;
        health.Holds = 0.5f;
        transform.position = home;
        if (room == null) foreach (RegionEncounter e in FindObjectsByType<RegionEncounter>(FindObjectsSortMode.None)) room = e;
        Anew();
        if (room != null) room.Again();
    }

    // LINES

    private bool Hurts(SwiftLine l) => his != null && body != null && his.CurrentHP > 0 && l.Meets(body.bounds);

    private void Strike(SwiftLine l) {
        l.Strike();
        if (!lost && Hurts(l)) { lost = true; StartCoroutine(Lost()); }
    }

    private IEnumerator Fly(Vector2 to) {
        Vector2 from = transform.position;
        Aim(to - from);
        clips.Play("line");
        float all = Mathf.Max(0.03f, Vector2.Distance(from, to) / speed);
        for (float t = 0f; t < all; t += Time.deltaTime) {
            transform.position = Vector2.Lerp(from, to, t / all);
            Afterimage.Of(sprite, new Color(1f, 1f, 1f, 0.6f));
            yield return null;
        }
        transform.position = to;
    }

    // Along the line, but never on his back.
    private void Aim(Vector2 way) {
        Face(way.x >= 0f ? 1 : -1);
        visual.localRotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(way.y * facing, Mathf.Abs(way.x)) * Mathf.Rad2Deg);
    }

    private Vector2 Heart => body != null ? (Vector2)body.bounds.center : (Vector2)player.position;

    // Through him and out on the other side. The last one of a string ends low, where he can be reached.
    private Vector2 Beyond(Vector2 from, bool low) {
        Vector2 him = Heart, way = (him - from).normalized;
        if (Mathf.Abs(way.x) < 0.25f) way = new Vector2(way.x < 0f ? -0.25f : 0.25f, way.y).normalized;
        float far = low ? 5.5f : 11f;
        Vector2 to = him + way * far;
        to.x = Mathf.Clamp(to.x, Left + 1.5f, Right - 1.5f);
        to.y = Mathf.Clamp(to.y, Floor + (low ? 1.2f : 1.5f), Floor + (low ? 3f : high));
        // From a corner there is no way on: over him, then.
        if (Mathf.Abs(to.x - him.x) < 2.5f) to = new Vector2(Mathf.Clamp(him.x - Mathf.Sign(to.x - Middle) * 6f, Left + 1.5f, Right - 1.5f), low ? Floor + 2f : Floor + 8f);
        return to;
    }

    private IEnumerator Lines() {
        int n = strings[phase - 1];
        for (int i = 0; i < n; i++) {
            float tell = i == 0 ? first[phase - 1] : again[phase - 1];
            Vector2 from = transform.position, to = Beyond(from, i == n - 1);
            Aim(to - from);
            clips.Play("tell", tell);
            if (i == 0) SoundManager.PlayFrom(SoundId.EnemyTell, from);
            SwiftLine l = SwiftLine.Draw(from, to, tell, plain);
            lines.Add(l);
            Ends = to;
            yield return new WaitForSeconds(tell);
            StartCoroutine(Fly(to));
            Strike(l);
            yield return new WaitForSeconds(Vector2.Distance(from, to) / speed + 0.05f);
        }
        yield return Turn(turns[phase - 1]);
    }

    private IEnumerator Net() {
        int n = phase == 1 ? 5 : phase == 2 ? 8 : 10;
        float tell = phase == 1 ? 1.05f : phase == 2 ? 0.9f : 0.8f, him = player.position.x;
        // One place on the stone he can get to in that time. It is chosen first, and everything else is drawn around it.
        float s = him + (Random.value < 0.5f ? -1f : 1f) * Random.Range(3f, 6.5f);
        if (s < Left + 3f || s > Right - 3f) s = him - (s - him);
        Vector2 safe = new(s, Floor + 0.9f);
        Safe = s;
        clips.Play("tell", tell);
        yield return Fly(new Vector2(Mathf.Clamp(him > Middle ? him - 9f : him + 9f, Left + 2f, Right - 2f), Floor + 11f));
        visual.localRotation = Quaternion.identity;
        clips.Play("tell", tell);
        SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
        var net = new List<SwiftLine>();
        for (int i = 0, tried = 0; i < n && tried < 200; tried++) {
            // Every line comes down somewhere on the stone near him, so that standing still is never the answer.
            float down = Mathf.Lerp(him - 11f, him + 11f, (i + Random.value) / n), lean = Random.Range(-13f, 13f);
            if (i == 0) down = him;
            Vector2 a = new(down - lean, Floor + 20f), b = new(down + lean * 0.12f, Floor);
            if (SwiftLine.Off(safe, a, b) < 1.7f || SwiftLine.Off(safe + Vector2.up * 1.4f, a, b) < 1.5f) { if (i == 0 && Mathf.Abs(lean) < 1f) i++; continue; }
            SwiftLine l = SwiftLine.Draw(a, b, tell, plain);
            lines.Add(l);
            net.Add(l);
            i++;
        }
        yield return new WaitForSeconds(tell);
        visual.gameObject.SetActive(false);
        foreach (SwiftLine l in net) { Strike(l); if (phase > 1) continue; yield return new WaitForSeconds(0.03f); }
        Shake(0.2f, 2f);
        yield return new WaitForSeconds(0.12f);
        Safe = float.NaN;
        visual.gameObject.SetActive(true);
        // And he himself, low, to where the hero got out.
        float side = player.position.x > Middle ? -1f : 1f;
        transform.position = new Vector3(Mathf.Clamp(player.position.x + side * 12f, Left + 1.5f, Right - 1.5f), Floor + 7f, 0f);
        yield return Lines1();
    }

    private IEnumerator Lines1() {
        Vector2 from = transform.position, to = Beyond(from, true);
        float tell = first[phase - 1];
        Aim(to - from);
        clips.Play("tell", tell);
        SwiftLine l = SwiftLine.Draw(from, to, tell, plain);
        lines.Add(l);
        Ends = to;
        yield return new WaitForSeconds(tell);
        StartCoroutine(Fly(to));
        Strike(l);
        yield return new WaitForSeconds(Vector2.Distance(from, to) / speed + 0.05f);
        yield return Turn(turns[phase - 1]);
    }

    private IEnumerator Comb() {
        const float Lane = 3.6f;
        float tell = phase == 2 ? 0.62f : 0.5f;
        int rounds = phase;
        SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
        yield return Fly(new Vector2(Middle, Floor + 13f));
        visual.localRotation = Quaternion.identity;
        // The lanes lie so that he stands in the middle of one, and that one is the first to go.
        float zero = player.position.x;
        for (int r = 0; r < rounds; r++) {
            clips.Play("tell", tell);
            var now = new List<SwiftLine>();
            for (int k = -14; k <= 14; k++) {
                float x = zero + k * Lane * 0.5f;
                if ((k & 1) != (r & 1) || x < Left - 0.5f || x > Right + 0.5f) continue;
                SwiftLine l = SwiftLine.Draw(new Vector2(x, Floor + 20f), new Vector2(x, Floor - 0.2f), tell, plain);
                lines.Add(l);
                now.Add(l);
            }
            float best = 99f;
            for (int k = -14; k <= 14; k++) {
                float x = zero + k * Lane * 0.5f;
                if ((k & 1) == (r & 1) || x < Left + 0.6f || x > Right - 0.6f || Mathf.Abs(x - player.position.x) >= best) continue;
                best = Mathf.Abs(x - player.position.x);
                Safe = x;
            }
            yield return new WaitForSeconds(tell);
            foreach (SwiftLine l in now) Strike(l);
            Shake(0.12f, 1.2f);
            yield return new WaitForSeconds(0.06f);
        }
        Safe = float.NaN;
        yield return Lines1();
    }

    // Even he has to turn round. It is the only time anybody has ever touched him.
    private IEnumerator Turn(float seconds) {
        visual.localRotation = Quaternion.identity;
        Face();
        clips.Play("turn");
        hurtbox.enabled = true;
        Vector2 at = transform.position;
        float had = health.Normalized;
        for (float t = 0f; t < seconds; t += Time.deltaTime) {
            transform.position = at + Vector2.up * (Mathf.Sin(t * 9f) * 0.12f);
            // Three blows and he is off, however quick the weapon.
            if (had - health.Normalized > 0.085f) break;
            yield return null;
        }
        hurtbox.enabled = false;
    }

    // THE FALL. The bar is empty, the music stops, he drops like a stone. A hand above the ground he opens his wings.
    private IEnumerator Rises() {
        Clear();
        BossBar.Hide();
        MusicDirector.Fight("");
        clips.Play("stagger");
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.25f);
        Vector2 up = new(Mathf.Clamp(transform.position.x, Left + 5f, Right - 5f), Floor + 11f);
        yield return Glide(up, 0.35f);
        yield return new WaitForSeconds(0.5f);
        for (float v = 0f, y = up.y; y > Floor + 0.9f;) { v += 26f * Time.deltaTime; y -= v * Time.deltaTime; transform.position = new Vector3(up.x, Mathf.Max(y, Floor + 0.9f), 0f); yield return null; }
        // Nothing for longer than one can bear.
        clips.Play("stagger");
        yield return new WaitForSeconds(1.1f);
        risen = true;
        health.Holds = 0f;
        Cry(0.7f);
        Squash(1.4f, 1.4f);
        LightFlash.Ring(transform.position, 20f, 0.6f, new Color(1f, 0.3f, 0.34f));
        SoundManager.Play(SoundId.MatriarchGust);
        MusicDirector.Fight("BossKing");
        BossBar.Show("The Swift", () => health == null || health.IsDead ? 0f : Bar, 0.48f);
        yield return Glide(new Vector2(up.x, Floor + 9f), 0.45f);
    }

    protected override void Cleared() {
        Clear();
        visual.gameObject.SetActive(true);
        visual.localRotation = Quaternion.identity;
    }

    // He lands. He has never done that before, and he looks at his feet.
    protected override IEnumerator Ending() {
        MusicDirector.Fight("");
        clips.Play("turn");
        Vector2 from = transform.position, to = new(Mathf.Clamp(from.x, Left + 4f, Right - 4f), Floor + 0.55f);
        float dark = gloom.Deep;
        for (float t = 0f; t < 2.2f; t += Time.deltaTime) {
            float k = t / 2.2f;
            transform.position = Vector2.Lerp(from, to, k * k * (3f - 2f * k)) + Vector2.right * (Mathf.Sin(t * 3f) * 1.2f * (1f - k));
            gloom.Deep = dark * (1f - k);
            yield return null;
        }
        transform.position = to;
        clips.Play("dead", 2.4f);
        yield return new WaitForSeconds(4.2f);
    }
}

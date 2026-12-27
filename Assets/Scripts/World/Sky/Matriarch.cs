using System.Collections;
using UnityEngine;

// Her young flew away one after the other, so she nailed the sky down. She does not come down to him: this fight is won in the air.
// In the nest she only passes through it:
//   Swoop    she leaves the picture, the air along the floor begins to run, and she comes through with her claws open. He jumps over her.
//   Gale     from one end she blows him to the other, with stones in the wind.
//   Kites    her young come down on red threads. One that sticks in the floor can be struck loose, and that hurts her more than any blade.
// Then the storm takes both of them up over the clouds, and there is no floor any more, only her young, and none of them carries him for long:
//   Pass     the same swoop, at the height he stands at. Then she hangs beside another kite than his, and he has to get there.
//   Rise     the air under him runs upwards, and she comes up through it. Whatever kite was there is gone.
//   Pull     she hooks the kite he stands on and tears it away.
//   Young    near the end they come down on every kite but one.
// Whoever falls is thrown up again by the storm, and pays for it.
public class Matriarch : RegionBoss {
    [Header("Hers")]
    [SerializeField] private EnemyHitbox claws;
    [SerializeField] private EnemyHitbox hookHit;
    [SerializeField] private Transform hook;
    [SerializeField] private Transform[] links;
    [SerializeField] private DivingKite kitePrefab;
    [SerializeField] private GaleStone stonePrefab;

    [Header("The nest")]
    [Tooltip("Wind along the floor before she comes: to the right, to the left")] [SerializeField] private WindStream[] warns;
    [Tooltip("The gale: to the right, to the left")] [SerializeField] private WindStream[] gales;
    [SerializeField] private Rising rising;

    [Header("Over the clouds")]
    [SerializeField] private StepKite stepPrefab;
    [Tooltip("The air under him, before she comes up")] [SerializeField] private WindStream under;
    [Tooltip("The middle of the picture down in the nest, and up there")] [SerializeField] private Vector2 low, high;
    [SerializeField] private float passSpeed = 30f, riseSpeed = 34f, hangs = 2.1f, lift = 26f;
    [SerializeField] private int falls = 10;

    // Where the young hang, seen from the middle of the picture. Every way between two of them is one jump.
    private static readonly Vector2[] five = { new(-14.5f, -4.6f), new(-7.2f, -1.2f), new(0f, -5f), new(7.2f, -1.2f), new(14.5f, -4.6f) };
    private static readonly Vector2[] four = { new(-13f, -1.4f), new(-4.5f, -4.8f), new(4.5f, -1.4f), new(13f, -4.8f) };

    [Header("Moves")]
    [SerializeField] private float swoopSpeed = 33f;
    [SerializeField] private float outside = 7f, push = 7.5f, blows = 3.6f, freed = 7f;

    private PlayerMovement legs;
    private bool swings, thrown;
    private float swing;
    private Vector2 at;
    private Coroutine rain;
    private Rigidbody2D him;
    private PlayerHealth his;
    private Vector2 look;
    private float lifted;
    private bool lifting;

    // Whether there is still a floor.
    public bool Aloft { get; private set; }
    public Vector2 Look => look;

    protected override float Margin => 3.5f;
    protected override int Part => health.Normalized <= 0.4f ? 3 : health.Normalized <= 0.78f ? 2 : 1;
    protected override float[] Marks => new[] { 0.78f, 0.4f };
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Swoop", "Gale", "Kites" } : phase == 2 ? new[] { "Pass", "Rise", "Pull" } : new[] { "Pass", "Rise", "Pull", "Young" };
    protected override string Opener(int phase) => phase == 3 ? "Young" : "Pass";

    protected override void Quiet() {
        claws.gameObject.SetActive(false);
        hookHit.gameObject.SetActive(false);
        swings = thrown = false;
        hook.gameObject.SetActive(false);
        foreach (Transform l in links) l.gameObject.SetActive(false);
        foreach (WindStream w in warns) if (w != null) w.gameObject.SetActive(false);
        foreach (WindStream w in gales) if (w != null) w.gameObject.SetActive(false);
        if (under != null) under.gameObject.SetActive(false);
        foreach (StepKite k in StepKite.All) k.Fear(false);
        if (legs != null) legs.Gust = 0f;
    }

    protected override void OnDestroy() {
        if (legs != null) legs.Gust = 0f;
        base.OnDestroy();
    }

    protected override void Update() {
        if (Aloft) Storm();
        string now = clips.Now;
        // Taking off she brushes past him. That is no attack.
        contact.enabled = !Aloft && (now == "idle" || now == "crouch");
        bool low = now == "stagger", flies = now == "fly", dives = now == "swoop";
        hurtbox.offset = low ? new Vector2(1f, 2f) : dives ? new Vector2(1f, 2.6f) : flies ? new Vector2(0.4f, 3.8f) : new Vector2(0.4f, 3.2f);
        hurtbox.size = low ? new Vector2(6f, 4f) : dives ? new Vector2(7f, 3.4f) : new Vector2(4.6f, 5.4f);
    }

    protected override IEnumerator Do(string move) {
        Knows();
        yield return move == "Swoop" ? Swoop() : move == "Gale" ? Gale() : move == "Kites" ? Kites() : move == "Pass" ? Pass() : move == "Rise" ? Rise() : move == "Pull" ? Pull() : Young();
    }

    private void Knows() {
        if (legs != null) return;
        legs = player.GetComponentInParent<PlayerMovement>();
        him = player.GetComponentInParent<Rigidbody2D>();
        his = player.GetComponentInParent<PlayerHealth>();
    }

    // In the air she may leave the picture. Only on the floor the ends hold her.
    private IEnumerator Fly(Vector2 to, float time) {
        Vector2 from = transform.position;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            transform.position = Vector2.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t / time));
            yield return null;
        }
        transform.position = to;
    }

    private IEnumerator Up() {
        Face();
        clips.Play("crouch", Windup(0.6f));
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(Windup(0.6f));
        clips.Play("fly");
        SoundManager.Play(SoundId.Gust);
    }

    private IEnumerator Land(float x, float time) {
        clips.Play("fly");
        yield return Fly(new Vector2(Inside(x), Floor), time);
        Face();
        clips.Play("land", 0.4f);
        SoundManager.Play(SoundId.WardenSlam);
        Shake(0.15f, 1f);
        yield return new WaitForSeconds(0.4f);
        clips.Play("idle");
    }

    private IEnumerator Swoop() {
        yield return Up();
        int side = transform.position.x > Middle ? 1 : -1;
        Face(side);
        yield return Fly(new Vector2(side > 0 ? Right + outside : Left - outside, Floor + 9f), 0.75f);
        for (int i = 0, n = phase == 3 ? 2 : 1; i < n; i++) {
            int way = -side;
            // First the air runs, then she comes.
            WindStream warn = warns[way > 0 ? 0 : 1];
            warn.gameObject.SetActive(true);
            SoundManager.Play(SoundId.MatriarchDive);
            Face(way);
            clips.Play("swoop");
            transform.position = new Vector3(side > 0 ? Right + outside : Left - outside, Floor, 0f);
            yield return new WaitForSeconds(Windup(0.85f));
            claws.gameObject.SetActive(true);
            float end = side > 0 ? Left - outside : Right + outside;
            // The last time she stays, at the far end.
            bool stays = i == n - 1;
            float stop = side > 0 ? Left + 5f : Right - 5f;
            while ((end - transform.position.x) * way > 0f && !(stays && (stop - transform.position.x) * way < 0f)) {
                transform.position += Vector3.right * (way * swoopSpeed * Time.deltaTime);
                yield return null;
            }
            claws.gameObject.SetActive(false);
            warn.gameObject.SetActive(false);
            side = way;
        }
        clips.Play("land", 0.5f);
        SoundManager.Play(SoundId.WardenSlam);
        Shake(0.2f, 1.4f);
        // Her claws have to let go of the floor first.
        yield return new WaitForSeconds(0.9f);
        clips.Play("idle");
    }

    private Vector2 Foot => (Vector2)transform.position + new Vector2(1.4f * facing, 1.7f);

    // THE STORM. It holds the picture, and it does not let him fall.
    private void Storm() {
        PixelFrame.HoldStill(look);
        if (him == null || his.CurrentHP <= 0) return;
        if (him.position.y < look.y - 10.6f && lifted <= 0f) {
            lifted = 1.2f;
            SoundManager.Play(SoundId.MatriarchGust);
            Shake(0.2f, 1.2f);
            // On the way up nobody has shown him yet what he is to stand on.
            if (!lifting && !health.IsDead) his.TakeDamage(falls, him.position + Vector2.down);
            legs.Launch();
        }
        if (lifted <= 0f) return;
        lifted -= Time.deltaTime;
        if (him.position.y > look.y + 1.5f || legs.LastOnGroundTime > 0f && him.position.y > look.y - 7f) { lifted = 0f; return; }
        him.linearVelocity = new Vector2(him.linearVelocity.x, lift);
    }

    // The chains tear, and the storm takes the two of them. Her young come up from under the nest: he only has to step on one.
    protected override IEnumerator Turns() {
        Knows();
        health.Holds = phase == 2 ? 0.4f : 0.02f;
        if (phase == 3) {
            Cry(1f);
            // One of them goes, the others spread out, and now they swing.
            StepKite.All[StepKite.All.Count - 1].Leave();
            StepKite.All.RemoveAt(StepKite.All.Count - 1);
            rain ??= StartCoroutine(Rain());
            yield return new WaitForSeconds(1f);
            yield break;
        }
        yield return Up();
        yield return Fly(new Vector2(Middle, Floor + 10f), 0.7f);
        Cry(1.4f);
        clips.Play("cry", 0.7f);
        for (float t = 0f; t < 1.4f; t += Time.deltaTime) {
            if (Mathf.Repeat(t, 0.4f) < Time.deltaTime) { SoundManager.Play(SoundId.Clang); Shake(0.4f, 1.5f + t * 1.5f); }
            yield return null;
        }
        SoundManager.Play(SoundId.Break);
        Shake(1f, 3f);
        rising.Set(true);
        look = low;
        Aloft = lifting = true;
        for (int i = 0; i < five.Length; i++) Instantiate(stepPrefab).Set(new Vector2(low.x + five[i].x, Floor - 7f - i % 2 * 2f), low + five[i], him);
        clips.Play("fly");
        for (float t = 0f; t < 4.5f; t += Time.deltaTime) {
            bool aboard = StepKite.All.Exists(k => k.Carries);
            // It waits for him a moment. After that the wind fetches him.
            if (aboard || t > 3f) break;
            yield return null;
        }
        for (float t = 0f; t < 4.6f; t += Time.deltaTime) {
            look = Vector2.Lerp(low, high, Mathf.SmoothStep(0f, 1f, t / 4.6f));
            transform.position = new Vector3(Middle, look.y + 3f + Mathf.Sin(t * 2f) * 0.6f, 0f);
            Face();
            if (Mathf.Repeat(t, 0.7f) < Time.deltaTime) { SoundManager.Play(SoundId.MatriarchGust); Shake(0.3f, 0.8f); }
            yield return null;
        }
        look = high;
        lifting = false;
    }

    // Every step: where each of them hangs.
    private void FixedUpdate() {
        if (!Aloft) return;
        Vector2[] places = phase == 3 ? four : five;
        for (int i = 0; i < StepKite.All.Count && i < places.Length; i++) {
            float swing = phase == 3 ? Mathf.Sin(Time.time * 0.8f + i * 1.6f) * 1.6f : 0f;
            StepKite.All[i].Home = look + places[i] + Vector2.right * swing;
        }
    }

    // The one under him, or the nearest.
    private StepKite His() {
        StepKite best = null;
        float near = 999f;
        foreach (StepKite k in StepKite.All) {
            float d = k.Carries ? -1f : k.Up ? Vector2.Distance(k.transform.position, player.position) : 900f;
            if (d < near) { near = d; best = k; }
        }
        return best;
    }

    // She never hangs where he is, but always where he can get to.
    private StepKite Other() {
        StepKite mine = His(), best = null;
        float near = 999f;
        foreach (StepKite k in StepKite.All) {
            if (k == mine || !k.Up) continue;
            float d = Mathf.Abs(k.transform.position.x - player.position.x);
            if (d < near) { near = d; best = k; }
        }
        return best != null ? best : mine;
    }

    private IEnumerator Hang(float time, float seconds) {
        StepKite by = Other();
        float side = by.transform.position.x > player.position.x ? 1f : -1f;
        if (Mathf.Abs(by.transform.position.x + side * 4.4f - look.x) > 16.5f) side = -side;
        Vector2 Beside() => (Vector2)by.transform.position + new Vector2(side * 4.4f, -1.6f);
        clips.Play("fly");
        yield return Fly(Beside(), time);
        for (float t = 0f; t < seconds; t += Time.deltaTime) {
            Face();
            if (by.Up) transform.position = Vector2.MoveTowards(transform.position, Beside() + Vector2.up * (Mathf.Sin(t * 5f) * 0.3f), 9f * Time.deltaTime);
            yield return null;
        }
    }

    private IEnumerator Pass() {
        for (int i = 0, n = phase == 3 ? 2 : 1; i < n; i++) {
            int way = i == 0 ? transform.position.x > look.x ? -1 : 1 : -facing;
            clips.Play("fly");
            if (i == 0) yield return Fly(new Vector2(look.x - way * 27f, look.y + 2f), 0.7f);
            Face(way);
            // As high as the kite under him, however high he is jumping.
            StepKite carrier = His();
            float y = Mathf.Clamp(carrier != null && carrier.Up ? carrier.Top : player.position.y - 0.8f, look.y - 7f, look.y + 3f);
            WindStream warn = warns[way > 0 ? 0 : 1];
            warn.transform.position = new Vector3(warn.transform.position.x, y + 0.7f, 0f);
            warn.gameObject.SetActive(true);
            SoundManager.Play(SoundId.MatriarchDive);
            clips.Play("swoop");
            transform.position = new Vector3(look.x - way * 27f, y - 1.2f, 0f);
            yield return new WaitForSeconds(Windup(0.9f));
            claws.gameObject.SetActive(true);
            while ((look.x + way * 27f - transform.position.x) * way > 0f) {
                transform.position += Vector3.right * (way * passSpeed * Time.deltaTime);
                yield return null;
            }
            claws.gameObject.SetActive(false);
            warn.gameObject.SetActive(false);
        }
        yield return Hang(0.7f, Windup(hangs));
    }

    private IEnumerator Rise() {
        clips.Play("fly");
        yield return Fly(new Vector2(transform.position.x, look.y - 19f), 0.7f);
        under.gameObject.SetActive(true);
        SoundManager.Play(SoundId.MatriarchDive);
        float x = player.position.x, tell = Windup(1f);
        for (float t = 0f; t < tell; t += Time.deltaTime) {
            if (t < tell - 0.42f) x = Mathf.Clamp(player.position.x, look.x - 16f, look.x + 16f);
            under.transform.position = new Vector3(x, look.y - 13f, 0f);
            yield return null;
        }
        transform.position = new Vector3(x, look.y - 17f, 0f);
        Face();
        clips.Play("swoop");
        SoundManager.Play(SoundId.MatriarchGust);
        claws.gameObject.SetActive(true);
        while (transform.position.y < look.y + 4f) {
            transform.position += Vector3.up * (riseSpeed * Time.deltaTime);
            foreach (StepKite k in StepKite.All)
                if (k.Up && Mathf.Abs(k.transform.position.x - x) < 3.4f && Mathf.Abs(k.transform.position.y - transform.position.y - 2f) < 1.5f) k.Lose(new Vector2(k.transform.position.x > x ? 4f : -4f, 16f));
            yield return null;
        }
        claws.gameObject.SetActive(false);
        under.gameObject.SetActive(false);
        yield return Hang(0.6f, Windup(hangs));
    }

    private IEnumerator Pull() {
        clips.Play("fly");
        float side = player.position.x > look.x ? -1f : 1f;
        yield return Fly(new Vector2(look.x + side * 11f, look.y + 1f), 0.7f);
        Face();
        hook.gameObject.SetActive(true);
        foreach (Transform l in links) l.gameObject.SetActive(true);
        swings = true;
        swing = 0f;
        float tell = Windup(1f);
        clips.Play("aim", tell);
        SoundManager.PlayFrom(SoundId.WardenHeat, transform.position);
        StepKite prey = His();
        prey.Fear(true);
        for (float t = 0f; t < tell; t += Time.deltaTime) {
            swing += Time.deltaTime * Mathf.Lerp(7f, 17f, t / tell);
            yield return null;
        }
        swings = false;
        thrown = true;
        clips.Play("throw");
        SoundManager.Play(SoundId.MatriarchGust);
        Vector2 from = at;
        float time = Mathf.Clamp(Vector2.Distance(from, prey.transform.position) / 42f, 0.2f, 0.5f);
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float k = t / time;
            at = Vector2.Lerp(from, prey.transform.position, k) + Vector2.up * (4f * k * (1f - k) * 2f);
            if (k > 0.85f && !hookHit.gameObject.activeSelf) hookHit.gameObject.SetActive(true);
            yield return null;
        }
        at = prey.transform.position;
        SoundManager.Play(SoundId.Clang);
        Shake(0.2f, 1.6f);
        PixelSpark.Show(at, facing > 0, true);
        yield return new WaitForSeconds(0.08f);
        hookHit.gameObject.SetActive(false);
        prey.Lose(new Vector2(-facing * 12f, 6f));
        for (float t = 0f; t < 0.3f; t += Time.deltaTime) { at = Vector2.Lerp(at, Foot, t / 0.3f); yield return null; }
        thrown = false;
        hook.gameObject.SetActive(false);
        foreach (Transform l in links) l.gameObject.SetActive(false);
        yield return Hang(0.6f, Windup(hangs));
    }

    // Threads come down on all of them but one. The one without a thread is his.
    private IEnumerator Young() {
        clips.Play("fly");
        yield return Fly(look + Vector2.up * 4.5f, 0.7f);
        SoundManager.Play(SoundId.MatriarchCry);
        clips.Play("cry", 0.6f);
        // Not the one he is on: he has to move.
        StepKite safe = Other();
        foreach (StepKite k in StepKite.All.ToArray()) {
            if (k == safe) continue;
            Instantiate(kitePrefab, Vector3.zero, Quaternion.identity).Fall(k.Home.x, k.Home.y, k.Home.x > look.x ? 1 : -1, 1.15f, this);
            yield return new WaitForSeconds(0.12f);
        }
        yield return new WaitForSeconds(2f);
        health.Holds = 0f;
        yield return Hang(0.6f, Windup(hangs));
    }

    private void LateUpdate() {
        // Up there she cannot stand.
        if (Aloft && clips.Now == "idle") clips.Play("fly");
        if (!swings && !thrown) return;
        // While she swings it the foot is up.
        Vector2 foot = Foot;
        if (swings) at = foot + new Vector2(Mathf.Cos(-swing) * facing, Mathf.Sin(-swing)) * 2.1f;
        if (!Aloft) at.y = Mathf.Max(at.y, thrown ? Floor : Floor + 1.2f);
        float dot = 1f / PixelWorld.DotsPerUnit;
        Vector3 Dot(Vector2 p) => new(Mathf.Round(p.x / dot) * dot, Mathf.Round(p.y / dot) * dot, 0f);
        hook.position = Dot(at);
        hook.rotation = Quaternion.Euler(0f, 0f, swings ? Mathf.Round(-swing * facing * Mathf.Rad2Deg / 90f) * 90f + 90f : 0f);
        Vector2 ring = at + (swings ? (foot - at).normalized : Vector2.up) * 1.9f * (swings ? 0.4f : 1f);
        // As many links as the way is long.
        int need = Mathf.Clamp(Mathf.CeilToInt(Vector2.Distance(foot, ring) / 0.5f), 1, links.Length);
        for (int i = 0; i < links.Length; i++) {
            bool shows = i < need;
            if (links[i].gameObject.activeSelf != shows) links[i].gameObject.SetActive(shows);
            if (shows) links[i].position = Dot(Vector2.Lerp(foot, ring, (i + 0.5f) / need));
        }
    }

    private IEnumerator Gale() {
        yield return Up();
        bool left = player.position.x > Middle;
        yield return Land(left ? Left + 4f : Right - 4f, 0.8f);
        Face(left ? 1 : -1);
        clips.Play("crouch", Windup(0.8f));
        SoundManager.Play(SoundId.MatriarchCry);
        yield return new WaitForSeconds(Windup(0.8f));
        clips.Play("beat");
        WindStream gale = gales[left ? 0 : 1];
        gale.gameObject.SetActive(true);
        float next = 0.5f, beats = 0f;
        bool high = Random.value < 0.5f;
        for (float t = 0f; t < blows; t += Time.deltaTime) {
            legs.Gust = facing * push * Mathf.Clamp01(t / 0.3f);
            if ((beats -= Time.deltaTime) < 0f) { beats = 0.45f; SoundManager.Play(SoundId.MatriarchGust); Shake(0.12f, 0.6f); }
            if ((next -= Time.deltaTime) < 0f) {
                next = phase == 1 ? 0.85f : 0.68f;
                // One to jump over, one to stay under.
                Instantiate(stonePrefab, new Vector3(left ? Left - 3f : Right + 3f, Floor + (high ? 3.7f : 0.7f), 0f), Quaternion.identity).Fly(new Vector2(facing * 15f, 0f));
                high = !high;
            }
            yield return null;
        }
        legs.Gust = 0f;
        gale.gameObject.SetActive(false);
        // Out of breath.
        clips.Play("land", 1f);
        yield return new WaitForSeconds(1f);
        clips.Play("idle");
    }

    private IEnumerator Kites() {
        yield return Up();
        yield return Fly(new Vector2(Middle, Floor + 8.5f), 0.7f);
        SoundManager.Play(SoundId.MatriarchCry);
        for (int wave = 0, waves = phase == 3 ? 2 : 1; wave < waves; wave++) {
            int n = 3 + phase;
            float apart = 5.2f, him = Mathf.Clamp(player.position.x, Left + 2f, Right - 2f);
            for (int i = 0; i < n; i++) {
                // The first on him, the next to both sides, further and further out.
                float x = him + (i + 1) / 2 * apart * (i % 2 == 0 ? 1f : -1f);
                if (x < Left + 1f || x > Right - 1f) continue;
                Instantiate(kitePrefab, Vector3.zero, Quaternion.identity).Fall(x, Floor, x > Middle ? 1 : -1, 0.9f, this);
                yield return new WaitForSeconds(0.2f);
            }
            yield return new WaitForSeconds(1.2f);
        }
        yield return Land(player.position.x > Middle ? Left + 6f : Right - 6f, 0.8f);
        yield return new WaitForSeconds(0.4f);
    }

    // One of them is loose.
    public void Lost(Vector2 where) {
        if (!Fighting || health.IsDead) return;
        health.TakeDamage(Mathf.RoundToInt(freed), where);
    }

    // What the nest passes on its way up falls past it.
    private IEnumerator Rain() {
        while (true) {
            yield return new WaitForSeconds(Random.Range(3.4f, 4.6f));
            float x = Mathf.Clamp(player.position.x + Random.Range(-4f, 4f), look.x - 18f, look.x + 18f);
            Instantiate(stonePrefab, new Vector3(x, look.y + 13f, 0f), Quaternion.identity).Drop(look.y - 10.5f, 1f);
        }
    }

    protected override void Cleared() {
        foreach (DivingKite k in FindObjectsByType<DivingKite>(FindObjectsSortMode.None)) k.Leave();
        foreach (GaleStone s in FindObjectsByType<GaleStone>(FindObjectsSortMode.None)) Destroy(s.gameObject);
        rising.Set(false);
    }

    // She looks at them, and then she lets go: of the threads, of the sky, of him. The nest comes up to meet him, and she is the last to leave.
    protected override IEnumerator Ending() {
        clips.Play("cry", 1.4f);
        Vector2 from = look;
        for (float t = 0f, next = 0.8f; t < 5f; t += Time.deltaTime) {
            glow.intensity = light0 * Mathf.Lerp(3f, 1f, t / 4f);
            look = Vector2.Lerp(from, low, Mathf.SmoothStep(0f, 1f, (t - 0.8f) / 4f));
            transform.position = Vector2.MoveTowards(transform.position, look + Vector2.up * 3f, 9f * Time.deltaTime);
            if (t > next && t < 4f) {
                next = t + 0.3f;
                Instantiate(kitePrefab, transform.position + new Vector3(Random.Range(-3f, 3f), Random.Range(1.5f, 5f), 0f), Quaternion.identity).Leave();
            }
            yield return null;
        }
        clips.Play("fly");
        foreach (StepKite k in StepKite.All.ToArray()) k.Leave();
        StepKite.All.Clear();
        SoundManager.Play(SoundId.MatriarchCry);
        for (float t = 0f, up = 2f; t < 2.6f; t += Time.deltaTime) {
            up += 14f * Time.deltaTime;
            transform.position += new Vector3(facing * 4f, up, 0f) * Time.deltaTime;
            yield return null;
        }
        Aloft = false;
        // What she had taken stays in the nest.
        sprite.enabled = false;
        transform.position = new Vector3(Middle, Floor + 2f, 0f);
    }
}

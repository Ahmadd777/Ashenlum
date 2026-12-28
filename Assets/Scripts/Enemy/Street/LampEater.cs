using System.Collections;
using UnityEngine;

// She swallowed the lamps of the square, and that is how he sees her: a light under the water. The water is hers and the street is his.
// WET SHE CANNOT BE HURT, and dry she does not want to fight (Docs/study/bosses.md, 4). Stranded, she drags herself to the drain at the far wall to call the water back.
// His blows hold her up. Every so many a lamp falls out of her and goes back to its post, and for that she turns on him, once. If she gets to the wheel he has a moment to beat her off it.
//   Burst    her light comes after him, stands still, and up she comes with her beak open. Do not be there.
//   Spit     she fills her pouch and spits lamps. They burn on the water. A blow puts one out.
//   Skim     from one end to the other along the water, beak low. Jump her. From the second phase on a wave comes back from the wall.
//   Peck     (dry) the beak comes down in front of her. Also at whoever stands in her way.
//   Leap     (dry) up, and down on him.
// The bell over the square hangs out of reach. When he has lasted a few of her attacks it comes down, and whoever strikes it takes the water from her.
public class LampEater : RegionBoss {
    [Header("Hers")]
    [SerializeField] private SpriteRenderer deep;
    [SerializeField] private EnemyHitbox jaws, beak, breast, feet;
    [SerializeField] private BurningLamp lampPrefab;
    [SerializeField] private Swell wavePrefab;
    [SerializeField] private Sprite freeLamp;
    [SerializeField] private Vector2 mouth = new(6.5f, 2.6f);

    [Header("The square")]
    [SerializeField] private ChainBell bell;
    [SerializeField] private float street = 7f, eaves = 6.4f;
    [SerializeField] private float lookHigh = 27.6f, lookLow = 15.6f;
    [Tooltip("So many attacks until the bell comes down, per phase")] [SerializeField] private int[] lasts = { 2, 2, 3 };
    [Tooltip("Whatever happens, after this the water comes by itself")] [SerializeField] private float dry = 45f;
    [Tooltip("So long she lies there when the water has just left her")] [SerializeField] private float stranded = 1.5f;

    [Header("Burst")]
    [SerializeField] private float hunts = 0.95f;
    [SerializeField] private float huntSpeed = 17f, stillTime = 0.52f, againAfter = 0.4f, floats = 0.5f;

    [Header("Spit")]
    [SerializeField] private float fillTime = 0.95f;
    [SerializeField] private float flight = 1.05f, pull = 30f, apart = 4.6f;

    [Header("Skim")]
    [SerializeField] private float backTime = 0.6f;
    [SerializeField] private float skimSpeed = 38f, dazed = 0.35f;

    [Header("Dry")]
    [Tooltip("The wheels at both walls")] [SerializeField] private Transform[] drains;
    [Tooltip("How fast she drags herself to one, per phase")] [SerializeField] private float[] crawl = { 3.4f, 4.2f, 5.2f };
    [Tooltip("A blow stops her for so long")] [SerializeField] private float heldUp = 0.3f;
    [Tooltip("So far from the wheel her beak is on it")] [SerializeField] private float reach = 5.8f;
    [SerializeField] private float turnTime = 1.7f, flung = 6f;
    [Tooltip("So many blows until she lets go of it")] [SerializeField] private int letsGo = 3;
    [Tooltip("In her way for so long, and she pecks")] [SerializeField] private float bears = 0.55f;
    [SerializeField] private float walk = 13f;
    [SerializeField] private float aimTime = 0.5f, secondAim = 0.28f, after = 0.45f;
    [SerializeField] private float crouchTime = 0.48f, leap = 7f, leapTime = 0.56f;

    private const float Deepest = 5f, Hidden = 3.2f, Legs = 1.45f;
    private float depth = Deepest, goal = Deepest, air, dive = 9f;
    private int lasted, freed, struck, drain;
    private float held, crowded;
    private bool begun, angry, full, leaps;

    // Which of her lamps is free now.
    public System.Action<int> Freed;
    public Transform[] Posts { get; set; } = new Transform[0];
    // For the test player.
    public bool Turning { get; private set; }
    public int Toward => drains[drain].position.x > transform.position.x ? 1 : -1;

    private static bool Wet => !Tide.Out && Tide.Level > Tide.Low + 9f;
    // On the water, or where the water was.
    protected override float Floor => Mathf.Max(street, Tide.Level);
    protected override float Margin => 3.5f;

    protected override string[] Moves(int phase) => Wet
        ? phase == 1 ? new[] { "Burst", "Skim" } : new[] { "Burst", "Skim", "Burst", "Skim" }
        : new[] { "Drag", "Drag on" };
    protected override string Opener(int phase) => "Skim";

    protected override void Awake() {
        base.Awake();
        Tide.Rung += Stranded;
        health.Meets = Struck;
        hurtbox.enabled = false;
        sprite.enabled = false;
    }

    protected override void OnDestroy() {
        Tide.Rung -= Stranded;
        Tide.Hold(false);
        base.OnDestroy();
    }

    protected override void Quiet() {
        foreach (EnemyHitbox h in new[] { jaws, beak, breast, feet }) h.gameObject.SetActive(false);
        health.Staggered = false;
        air = 0f;
        dive = 9f;
        Turning = false;
        // Between two attacks she is under water, if there is any.
        goal = Fighting && !Wet ? 0f : Deepest;
    }

    private void Stranded() {
        if (!Fighting || health.IsDead) return;
        Tide.DryFor(dry);
        lasted = 0;
        full = angry = false;
        held = crowded = 0f;
        // The one she has further to go to.
        drain = Mathf.Abs(drains[0].position.x - transform.position.x) > Mathf.Abs(drains[1].position.x - transform.position.x) ? 0 : 1;
        bell.Up();
        goal = 0f;
        Stagger(stranded);
    }

    // In the water a blow only makes a splash. In the street it counts, up to the end of this part: then she has had enough and the water comes.
    private int Struck(int amount, Vector2 from) {
        if (Wet || !Tide.Out || full) { Splash.At(Mathf.MoveTowards(transform.position.x, from.x, 2.5f), Mathf.Max(Tide.Level, street), 0.7f); return 0; }
        held = heldUp;
        struck++;
        int worth = Mathf.RoundToInt(health.CurrentHP / Mathf.Max(0.001f, health.Normalized)), end = phase == 3 ? 0 : Mathf.FloorToInt(worth * Marks[phase - 1]);
        amount = Mathf.Min(amount, health.CurrentHP - end);
        float left = (float)(health.CurrentHP - amount) / worth;
        int lamps = Posts.Length;
        // The last one goes when she does.
        while (freed < lamps - 1 && left <= 1f - (freed + 1f) / lamps + 0.012f) { angry = true; StartCoroutine(Home(freed++)); }
        if (phase < 3 && health.CurrentHP - amount <= end) full = true;
        return amount;
    }

    // The water leaves her in the middle of whatever she did.
    protected override IEnumerator Down(float seconds) {
        clips.Play("stagger", 0.4f);
        Shake(0.4f, 2.2f);
        goal = 0f;
        while (!Tide.Dry) yield return null;
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.3f, 2.4f);
        yield return new WaitForSeconds(seconds);
    }

    // A third of her is gone: she cries for the water, and it comes.
    protected override IEnumerator Turns() {
        Cry(0.9f);
        Tide.Back();
        yield return new WaitForSeconds(1.2f);
        clips.Play("stand");
        while (!Wet) yield return null;
    }

    protected override IEnumerator Rest() { yield return new WaitForSeconds(Wet ? 0.12f : 0.05f); }

    protected override void Update() {
        if (!begun && Fighting) {
            begun = true;
            Tide.Hold(true);
            Tide.Back();
            bell.Up();
            goal = 0f;
        }
        if (!Fighting) {
            // Nobody has disturbed her yet: a light that goes round under the water, or a very large bird asleep in the street.
            goal = Wet ? Deepest : 0f;
            transform.position = new Vector3(Middle + (Wet ? 8f * Mathf.Sin(Time.time * 0.45f) : 4f), transform.position.y, 0f);
            if (Wet) Face(Mathf.Cos(Time.time * 0.45f) > 0f ? 1 : -1);
        }
        string now = clips.Now;
        if (now == "idle" && !Wet) clips.Play("stand");
        else if (now == "stand" && Wet) clips.Play("idle");
        if (now == "stagger" || now == "cry" || now == "dead") goal = 0f;
        // Only what comes at him hurts. He has to stand next to her while she drags herself along.
        contact.enabled = now == "skim" || now == "air";
    }

    protected override void LateUpdate() {
        base.LateUpdate();
        bool was = depth < Hidden;
        depth = Mathf.MoveTowards(depth, goal, dive * Time.deltaTime);
        if (was != depth < Hidden && Wet) { Splash.At(transform.position.x, Tide.Level, 1.6f); SoundManager.PlayFrom(SoundId.Splash, transform.position); }
        sprite.enabled = depth < Hidden;
        hurtbox.enabled = Fighting && !health.IsDead && depth < 1.5f;

        const float dots = PixelWorld.DotsPerUnit;
        float y = Mathf.Round((Floor + air - depth) * dots) / dots;
        transform.position = new Vector3(transform.position.x, y, 0f);
        // The pictures with legs are drawn from the soles, the others from the water.
        bool paddles = Tide.Level > street + Legs && (clips.Now == "cry" || clips.Now == "stand" || clips.Now == "walk");
        visual.localPosition = new Vector3(0f, paddles ? -Legs : 0f, 0f);

        deep.enabled = depth > 1.6f && Tide.Level > street + 2f;
        deep.transform.position = new Vector3(transform.position.x, Tide.Level - Mathf.Clamp(depth, 3f, Mathf.Max(3f, Tide.Level - street)), 0f);
        deep.flipX = facing < 0;
        float shine = Mathf.Clamp01((depth - 1.4f) / 1.8f) * (0.86f + 0.14f * Mathf.Sin(Time.time * 7f));
        deep.color = new Color(1f, 1f, 1f, shine);

        if (Fighting) PixelFrame.HoldStill(new Vector2(Middle, Mathf.Lerp(lookLow, lookHigh, Mathf.InverseLerp(Tide.Low, Tide.High, Tide.Level))));
    }

    private void X(float x) => transform.position = new Vector3(x, transform.position.y, 0f);

    protected override IEnumerator Do(string move) {
        if (Wet) {
            if (++lasted > lasts[phase - 1]) bell.Down();
            // Nobody comes up through a roof. Lamps are thrown at nobody but the one who hides under it.
            bool roofed = Mathf.Abs(player.position.x - Middle) > Right - Middle - eaves && player.position.y > Tide.Level + 1.5f;
            if (move == "Peck" || roofed && move != "Spit") move = "Spit";
            if (move == "Leap") move = "Burst";
            if (move == "Burst") yield return Burst(phase + 1);
            else if (move == "Spit") yield return Spit();
            // There and back: he has to get over her twice.
            else for (int i = 0; i < Mathf.Min(phase, 2); i++) yield return Skim();
        } else yield return Drag();
    }

    private IEnumerator Drag() {
        while (Tide.Out && !full) {
            if (angry) {
                angry = false;
                // By turns, so he has to look which it is.
                leaps = !leaps;
                if (leaps && Gap > 3f) yield return Leap(); else yield return Peck();
                continue;
            }
            float to = drains[drain].position.x, way = Mathf.Sign(to - transform.position.x), ahead = (player.position.x - transform.position.x) * way;
            Face((int)way);
            if (Mathf.Abs(to - transform.position.x) <= reach) { yield return TurnWheel(); continue; }
            crowded = ahead > 0.5f && ahead < 7.5f && player.position.y < street + 4f ? crowded + Time.deltaTime : 0f;
            if (crowded > bears) { crowded = 0f; yield return Peck(); continue; }
            held -= Time.deltaTime;
            if (held > 0f) clips.Play("stagger");
            else { clips.Play("walk"); X(Inside(transform.position.x + way * crawl[phase - 1] * Time.deltaTime)); }
            yield return null;
        }
        if (full) yield break;
        clips.Play("stand");
        while (!Wet && !Tide.Out) yield return null;
    }

    // Her beak on the wheel: it creaks, faster and faster. He beats her off it, or the water is back.
    private IEnumerator TurnWheel() {
        Turning = true;
        struck = 0;
        clips.Play("aim", 0.3f);
        SoundManager.Play(SoundId.BruteTell);
        Transform wheel = drains[drain];
        float next = 0f, time = Windup(turnTime);
        int turn = 0;
        for (float t = 0f; t < time && struck < letsGo && !full; t += Time.deltaTime) {
            if (t >= next) {
                next = t + Mathf.Lerp(0.34f, 0.14f, t / time);
                wheel.localRotation = Quaternion.Euler(0f, 0f, 90f * ++turn);
                SoundManager.PlayFrom(SoundId.Clang, wheel.position);
                Shake(0.1f, 0.8f);
            }
            yield return null;
        }
        Turning = false;
        if (full) yield break;
        if (struck < letsGo) { clips.Play("peck", 0.12f); Tide.Back(); yield return new WaitForSeconds(0.5f); yield break; }
        // Off it, and some way back.
        clips.Play("land", 0.4f);
        SoundManager.PlayFrom(SoundId.LampEaterCry, transform.position);
        float from = transform.position.x, back = Inside(from + (from < Middle ? flung : -flung));
        for (float t = 0f; t < 1f; t += Time.deltaTime / 0.35f) {
            X(Mathf.Lerp(from, back, t));
            air = 1.4f * (1f - (t * 2f - 1f) * (t * 2f - 1f));
            yield return null;
        }
        air = 0f;
        angry = true;
        yield return new WaitForSeconds(0.3f);
    }

    // Under water, to where it begins.
    private IEnumerator Swim(float to, float speed) {
        goal = Deepest;
        while (depth < Hidden) yield return null;
        while (Mathf.Abs(transform.position.x - to) > 0.1f) {
            Face(to > transform.position.x ? 1 : -1);
            X(Mathf.MoveTowards(transform.position.x, to, speed * Time.deltaTime));
            yield return null;
        }
    }

    private IEnumerator Surface(string clip, float time = 0f) {
        clips.Play(clip, time);
        dive = 22f;
        goal = 0f;
        while (depth > 0.05f) yield return null;
        dive = 9f;
    }

    // Afloat and out of breath: his moment, as long as the water stands.
    private IEnumerator Afloat(float seconds) {
        clips.Play("swim");
        for (float t = 0f; t < seconds; t += Time.deltaTime) yield return null;
        goal = Deepest;
        while (depth < Hidden) yield return null;
    }

    private IEnumerator Burst(int times) {
        float far = Right - Middle - eaves;
        for (int i = 0; i < times; i++) {
            goal = Deepest;
            while (depth < Hidden) yield return null;
            float x = transform.position.x;
            for (float t = 0f; t < Windup(i == 0 ? hunts : againAfter); t += Time.deltaTime) {
                Face();
                x = Mathf.MoveTowards(x, Mathf.Clamp(player.position.x, Middle - far, Middle + far), huntSpeed * Time.deltaTime);
                X(x);
                yield return null;
            }
            // It stands still and gets brighter. That is all the warning there is, and it is enough.
            SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
            dive = 3.2f;
            goal = Hidden + 0.2f;
            float wait = Windup(i == 0 ? stillTime : stillTime * 0.75f);
            for (float t = 0f; t < wait; t += Time.deltaTime) {
                X(x + 0.0625f * Mathf.Round(Mathf.Sin(t * 70f)));
                yield return null;
            }
            X(x);
            clips.Play("rise", 0.9f);
            SoundManager.Play(SoundId.LampEaterSnap);
            Shake(0.3f, 1.8f);
            dive = 46f;
            goal = 1.4f;
            jaws.gameObject.SetActive(true);
            yield return new WaitForSeconds(0.24f);
            jaws.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.2f);
            dive = 9f;
        }
        Face();
        Splash.At(transform.position.x, Tide.Level, 1.4f);
        goal = 0f;
        yield return Afloat(floats);
    }

    private IEnumerator Spit() {
        yield return Swim(player.position.x > Middle ? Left + eaves + 2.4f : Right - eaves - 2.4f, 34f);
        Face();
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return Surface("fill", Windup(fillTime));
        yield return new WaitForSeconds(Mathf.Max(0.2f, Windup(fillTime) - 0.3f));
        int n = phase + 2;
        for (int i = 0; i < n; i++) {
            clips.Play("spit", 0.22f);
            Vector2 at = (Vector2)transform.position + new Vector2(mouth.x * facing, mouth.y);
            // The first at him, the others around him.
            float off = (i + 1) / 2 * apart * (i % 2 == 0 ? 1f : -1f), x = Mathf.Clamp(player.position.x + off, Left + 1f, Right - 1f), t = flight + 0.06f * i;
            Instantiate(lampPrefab, at, Quaternion.identity).Launch(new Vector2((x - at.x) / t, (player.position.y - at.y) / t + 0.5f * pull * t), pull, street);
            SoundManager.PlayFrom(SoundId.LampSpit, at);
            yield return new WaitForSeconds(Windup(0.3f));
        }
        yield return Afloat(floats);
    }

    private IEnumerator Skim() {
        bool left = player.position.x > Middle;
        yield return Swim(left ? Left + 3.6f : Right - 3.6f, 34f);
        Face(left ? 1 : -1);
        SoundManager.Play(SoundId.BruteTell);
        yield return Surface("back", Windup(backTime));
        yield return new WaitForSeconds(Mathf.Max(0.3f, Windup(backTime) - 0.3f));
        clips.Play("skim");
        SoundManager.Play(SoundId.LampEaterCry);
        breast.gameObject.SetActive(true);
        float x = transform.position.x, end = left ? Right - 8.6f : Left + 8.6f, foam = 0f;
        while (!Mathf.Approximately(x, end)) {
            x = Mathf.MoveTowards(x, end, skimSpeed * Time.deltaTime);
            X(x);
            Trail();
            if ((foam -= Time.deltaTime) < 0f) { foam = 0.09f; Splash.At(x - facing * 1.5f, Tide.Level, 0.8f); }
            yield return null;
        }
        breast.gameObject.SetActive(false);
        // Beak first into the gate.
        clips.Play("stagger", 0.4f);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.35f, 2.6f);
        float wall = left ? Right - 1.4f : Left + 1.4f;
        Splash.At(wall, Tide.Level, 1.6f);
        for (float t = 0f; t < dazed; t += Time.deltaTime) yield return null;
        clips.Play("swim");
        goal = Deepest;
        while (depth < Hidden) yield return null;
    }

    private IEnumerator Come(float near) {
        clips.Play("walk");
        for (float t = 0f; t < 1.5f && Gap > near && !Wet; t += Time.deltaTime) {
            Face();
            X(Inside(transform.position.x + facing * walk * Time.deltaTime));
            yield return null;
        }
    }

    private IEnumerator Peck() {
        yield return Come(7.4f);
        for (int i = 0; i < (phase == 3 ? 2 : 1); i++) {
            Face();
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            float tell = Windup(i == 0 ? aimTime : secondAim);
            clips.Play("aim", tell);
            yield return new WaitForSeconds(tell);
            clips.Play("peck", 0.12f);
            SoundManager.Play(SoundId.LampEaterSnap);
            beak.gameObject.SetActive(true);
            yield return new WaitForSeconds(0.16f);
            beak.gameObject.SetActive(false);
            Shake(0.2f, 1.8f);
        }
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        yield return new WaitForSeconds(after);
        clips.Play("stand");
    }

    private IEnumerator Leap() {
        Face();
        SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
        clips.Play("crouch", Windup(crouchTime));
        yield return new WaitForSeconds(Windup(crouchTime));
        Face();
        clips.Play("air", leapTime);
        SoundManager.PlayFrom(SoundId.BirdFeathers, transform.position);
        float from = transform.position.x, to = Inside(player.position.x);
        for (float t = 0f; t < 1f; t += Time.deltaTime / leapTime) {
            X(Mathf.Lerp(from, to, t));
            float k = t * 2f - 1f;
            air = leap * (1f - k * k);
            yield return null;
        }
        air = 0f;
        clips.Play("land", 0.4f);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.3f, 2.4f);
        if (Wet) Splash.At(to, Tide.Level, 1.6f);
        yield return Hit(feet, 0.14f);
        yield return new WaitForSeconds(0.5f);
    }

    protected override void Cleared() {
        foreach (BurningLamp l in FindObjectsByType<BurningLamp>(FindObjectsSortMode.None)) Destroy(l.gameObject);
        foreach (Swell w in FindObjectsByType<Swell>(FindObjectsSortMode.None)) Destroy(w.gameObject);
    }

    // The water leaves her, her beak falls open, and what she swallowed goes home.
    protected override IEnumerator Ending() {
        goal = 0f;
        dive = 22f;
        Tide.DryFor(0f);
        Tide.Hold(false);
        Tide.Ring(6f);
        clips.Play("stagger", 0.5f);
        yield return new WaitForSeconds(2f);
        clips.Play("dead", 3.6f);
        yield return new WaitForSeconds(0.9f);
        while (freed < Posts.Length) {
            StartCoroutine(Home(freed++));
            SoundManager.PlayFrom(SoundId.LampSpit, transform.position);
            yield return new WaitForSeconds(0.22f);
        }
        yield return new WaitForSeconds(3f);
        bell.Down();
    }

    private IEnumerator Home(int i) {
        SoundManager.PlayFrom(SoundId.LampSpit, transform.position);
        var lamp = new GameObject("A lamp goes home");
        var look = lamp.AddComponent<SpriteRenderer>();
        look.sprite = freeLamp;
        look.sharedMaterial = deep.sharedMaterial;
        look.sortingOrder = 44;
        Vector2 from = (Vector2)transform.position + new Vector2(5f * facing, 1.2f), to = Posts[i].position;
        for (float t = 0f; t < 1f; t += Time.deltaTime / 1.9f) {
            Vector2 p = Vector2.Lerp(from, to, 1f - (1f - t) * (1f - t)) + Vector2.right * (0.5f * Mathf.Sin(t * 9f + i));
            lamp.transform.position = new Vector3(Mathf.Round(p.x * 16f) / 16f, Mathf.Round(p.y * 16f) / 16f, 0f);
            look.color = new Color(1f, 1f, 1f, Mathf.Clamp01((1f - t) * 8f));
            yield return null;
        }
        Destroy(lamp);
        Freed?.Invoke(i);
    }
}

using System.Collections;
using UnityEngine;

// She swallowed the lamps of the square, and that is how he sees her: a light under the water. The water is hers and the street is his.
//   Burst    her light comes after him, stands still, and up she comes with her beak open. Do not be there.
//   Spit     she fills her pouch and spits lamps. They burn on the water. A blow sends one back.
//   Skim     from one end to the other along the water, beak low. Jump her. From the second phase on a wave comes back from the wall.
//   Peck     (dry) the beak goes into the paving and stays there for a moment.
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
    [Tooltip("So many attacks until the bell comes down, per phase")] [SerializeField] private int[] lasts = { 3, 3, 4 };
    [Tooltip("So long the street stays dry, per phase")] [SerializeField] private float[] dry = { 13f, 11.5f, 10f };
    [SerializeField] private float stranded = 6.4f;

    [Header("Burst")]
    [SerializeField] private float hunts = 1.7f;
    [SerializeField] private float huntSpeed = 11f, stillTime = 0.8f, againAfter = 0.9f, floats = 1.5f;

    [Header("Spit")]
    [SerializeField] private float fillTime = 0.95f;
    [SerializeField] private float flight = 1.05f, pull = 30f, apart = 4.6f;

    [Header("Skim")]
    [SerializeField] private float backTime = 1f;
    [SerializeField] private float skimSpeed = 28f, dazed = 1.7f;

    [Header("Dry")]
    [SerializeField] private float walk = 6.5f;
    [SerializeField] private float aimTime = 0.9f, secondAim = 0.55f, stuckTime = 1.7f;
    [SerializeField] private float crouchTime = 0.85f, leap = 7f, leapTime = 0.8f;

    private const float Deepest = 5f, Hidden = 3.2f, Legs = 1.45f;
    private float depth = Deepest, goal = Deepest, air, dive = 9f;
    private int lasted;
    private bool begun;

    public System.Action Freed;

    private static bool Wet => !Tide.Out && Tide.Level > Tide.Low + 9f;
    // On the water, or where the water was.
    protected override float Floor => Mathf.Max(street, Tide.Level);
    protected override float Margin => 3.5f;

    protected override string[] Moves(int phase) => Wet
        ? phase == 1 ? new[] { "Burst", "Spit", "Skim" } : new[] { "Burst", "Spit", "Skim", "Burst" }
        : new[] { "Peck", "Leap" };
    protected override string Opener(int phase) => "Skim";

    protected override void Awake() {
        base.Awake();
        Tide.Rung += Stranded;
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
        // Between two attacks she is under water, if there is any.
        goal = Fighting && !Wet ? 0f : Deepest;
    }

    private void Stranded() {
        if (!Fighting || health.IsDead) return;
        Tide.DryFor(dry[phase - 1]);
        lasted = 0;
        bell.Up();
        goal = 0f;
        Stagger(stranded);
    }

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
        // Only what comes at him hurts. Afloat, stuck or dazed she is his.
        contact.enabled = now == "skim" || now == "walk" || now == "air";
    }

    private void LateUpdate() {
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
            // Nobody comes up through a roof.
            bool roofed = Mathf.Abs(player.position.x - Middle) > Right - Middle - eaves && player.position.y > Tide.Level + 1.5f;
            if (move == "Peck" || roofed && move != "Spit") move = "Spit";
            if (move == "Leap") move = "Burst";
            if (move == "Burst") yield return Burst(phase);
            else if (move == "Spit") yield return Spit();
            else yield return Skim();
        } else if (move == "Leap" || move == "Burst") yield return Leap();
        else yield return Peck();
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
            float wait = Windup(i == 0 ? stillTime : stillTime * 0.85f);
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
            yield return new WaitForSeconds(0.3f);
            jaws.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.4f);
            dive = 9f;
        }
        Face();
        Splash.At(transform.position.x, Tide.Level, 1.4f);
        goal = 0f;
        yield return Afloat(floats);
    }

    private IEnumerator Spit() {
        yield return Swim(player.position.x > Middle ? Left + eaves + 2.4f : Right - eaves - 2.4f, 24f);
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
            Instantiate(lampPrefab, at, Quaternion.identity).Launch(new Vector2((x - at.x) / t, (player.position.y - at.y) / t + 0.5f * pull * t), pull, transform, street);
            SoundManager.PlayFrom(SoundId.LampSpit, at);
            yield return new WaitForSeconds(Windup(0.3f));
        }
        yield return Afloat(floats);
    }

    private IEnumerator Skim() {
        bool left = player.position.x > Middle;
        yield return Swim(left ? Left + 3.6f : Right - 3.6f, 24f);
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
        if (phase > 1) Instantiate(wavePrefab, new Vector3(wall, Tide.Level, 0f), Quaternion.identity).Run(left ? Left + 1f : Right - 1f);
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
        yield return Come(6.2f);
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
        clips.Play("stuck");
        for (float t = 0f; t < stuckTime && !Wet; t += Time.deltaTime) yield return null;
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
        yield return new WaitForSeconds(0.75f);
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
        for (int i = 0; i < 7; i++) {
            StartCoroutine(Home(i));
            SoundManager.PlayFrom(SoundId.LampSpit, transform.position);
            yield return new WaitForSeconds(0.22f);
        }
        yield return new WaitForSeconds(0.9f);
        Freed?.Invoke();
        yield return new WaitForSeconds(1.2f);
        bell.Down();
    }

    private IEnumerator Home(int i) {
        var lamp = new GameObject("A lamp goes home");
        var look = lamp.AddComponent<SpriteRenderer>();
        look.sprite = freeLamp;
        look.sharedMaterial = deep.sharedMaterial;
        look.sortingOrder = 44;
        Vector2 from = (Vector2)transform.position + new Vector2(5f * facing, 1.2f), to = new(Middle + (i - 3) * 5.5f, street + 13f + 2f * (i % 3));
        for (float t = 0f; t < 1f; t += Time.deltaTime / 1.9f) {
            Vector2 p = Vector2.Lerp(from, to, 1f - (1f - t) * (1f - t)) + Vector2.right * (0.5f * Mathf.Sin(t * 9f + i));
            lamp.transform.position = new Vector3(Mathf.Round(p.x * 16f) / 16f, Mathf.Round(p.y * 16f) / 16f, 0f);
            look.color = new Color(1f, 1f, 1f, Mathf.Clamp01((1f - t) * 3f));
            yield return null;
        }
        Destroy(lamp);
    }
}

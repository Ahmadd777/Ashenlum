using System.Collections;
using UnityEngine;

// Every morning he crows the machine awake. Nobody told him that nobody comes to work any more.
// Everything he does falls on a blow of the beat, and he is what drives it:
//   Peck    he leans back for two blows and hacks into the floor on the third. There he sticks.
//   Leap    down for one, up for one, and where he lands two fires run along the floor.
//   Coals   he brings up what he has in him and spits it, one coal on every blow. They can be struck back.
//   Crow    his chest opens and fills for three blows. Hurt him enough while it is open and he chokes on it. If not, he crows: the beat
//           gets faster, and another hammer over the loft wakes up. The hammers do not know who is under them. They hit him as well.
public class Waker : RegionBoss {
    [Header("His")]
    [SerializeField] private EnemyHitbox beak;
    [SerializeField] private EnemyHitbox feet;
    [SerializeField] private Ember emberPrefab;
    [SerializeField] private FloorFire firePrefab;
    [SerializeField] private Vector2 mouth = new(4.2f, 5.6f);

    [Header("The loft")]
    [SerializeField] private Hammer[] hammers;
    [Tooltip("Blows a minute: at first, and what every crow adds")] [SerializeField] private float[] pace = { 72f, 84f, 95f, 105f };
    [Tooltip("So many attacks between two crows, per phase")] [SerializeField] private int[] lasts = { 2, 3, 3 };

    [Header("Weak")]
    [SerializeField, Range(0f, 1f)] private float chokes = 0.11f;
    [SerializeField] private float chokedTime = 3f, struckTime = 2.8f;
    [SerializeField] private int struckDamage = 10;
    [Tooltip("So long after one hammer the next only bruises him")] [SerializeField] private float learns = 11f;
    [Tooltip("How high the hammer comes to rest on his back")] [SerializeField] private float back = 3f;

    [Header("Moves")]
    [SerializeField] private float walk = 6f;
    [SerializeField] private float peckReach = 4.6f, leap = 7f, pull = 30f, apart = 4.2f;

    private int crows, lasted;
    private float wary;

    protected override float Margin => 3f;
    protected override float Windup(float seconds) => seconds;
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Peck", "Leap", "Coals" } : new[] { "Peck", "Leap", "Coals", "Peck" };
    protected override string Opener(int phase) => "Crow";

    protected override void Awake() {
        base.Awake();
        foreach (Hammer h in hammers) {
            h.Under = High;
            h.Fell += Struck;
        }
    }

    protected override void OnDestroy() {
        foreach (Hammer h in hammers) if (h != null) { h.Under = null; h.Fell -= Struck; h.Wake(false); }
        Beat.Pace(0f);
        base.OnDestroy();
    }

    protected override void Quiet() {
        beak.gameObject.SetActive(false);
        feet.gameObject.SetActive(false);
        health.Staggered = false;
    }

    private bool Grounded => transform.position.y < Floor + 0.6f;
    private float High(Hammer h) => Fighting && !health.IsDead && Grounded && Mathf.Abs(transform.position.x - h.transform.position.x) < 2.6f ? back : 0f;

    private void Struck(Hammer h, bool onSomething) {
        if (!onSomething || !Fighting || health.IsDead) return;
        health.TakeDamage(struckDamage, h.transform.position);
        SoundManager.Play(SoundId.Clang);
        LightFlash.Ring((Vector2)transform.position + Vector2.up * back, 4f, 0.4f, new Color(1f, 0.8f, 0.45f));
        if (!health.IsDead && Time.time > wary && Stagger(struckTime)) wary = Time.time + struckTime + learns;
    }

    protected override void Update() {
        string now = clips.Now;
        // Only what comes at him hurts. Stuck, filling or down he is his.
        contact.enabled = now == "air" || now == "step";
        bool low = now == "stuck" || now == "peck", sits = now == "stagger";
        hurtbox.offset = low ? new Vector2(1.6f, 2f) : sits ? new Vector2(0.4f, 1.9f) : new Vector2(0.2f, 3f);
        hurtbox.size = low ? new Vector2(7f, 4f) : sits ? new Vector2(5f, 3.8f) : new Vector2(3.8f, 6f);
    }

    protected override IEnumerator Do(string move) {
        if (move != "Crow" && ++lasted > lasts[phase - 1] && crows < pace.Length - 1) move = "Crow";
        yield return move == "Crow" ? Crow() : move == "Peck" ? Peck() : move == "Leap" ? Leap() : Coals();
    }

    private void X(float x) => transform.position = new Vector3(Inside(x), transform.position.y, 0f);

    private IEnumerator Come(float near, float atMost) {
        if (Gap <= near) yield break;
        clips.Play("step");
        for (float t = 0f; t < atMost && Gap > near; t += Time.deltaTime) {
            Face();
            X(transform.position.x + facing * walk * Time.deltaTime);
            yield return null;
        }
        clips.Play("idle");
    }

    // Between two hammers. He does not crow with one of them over his head.
    private float Clear(float x) {
        float best = x, far = 999f;
        for (float at = Left + 3.5f; at <= Right - 3.5f; at += 0.5f) {
            bool under = false;
            foreach (Hammer h in hammers) under |= Mathf.Abs(h.transform.position.x - at) < 4.2f;
            if (under || Mathf.Abs(at - x) >= far) continue;
            far = Mathf.Abs(at - x);
            best = at;
        }
        return best;
    }

    private IEnumerator Step(float to) {
        if (Mathf.Abs(to - transform.position.x) < 0.3f) yield break;
        clips.Play("step");
        Face(to > transform.position.x ? 1 : -1);
        while (Mathf.Abs(to - transform.position.x) > 0.15f) { X(Mathf.MoveTowards(transform.position.x, to, walk * 1.5f * Time.deltaTime)); yield return null; }
        clips.Play("idle");
    }

    private IEnumerator Peck() {
        yield return Come(peckReach, 2f);
        for (int i = 0; i < (phase == 3 ? 2 : 1); i++) {
            yield return Beat.Wait(1);
            Face();
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            clips.Play("aim", Beat.Seconds * 1.6f);
            for (int to = Beat.Count + 2; Beat.Count < to;) {
                if (Beat.Count < to - 1) Face();
                yield return null;
            }
            clips.Play("peck", 0.12f);
            SoundManager.Play(SoundId.WardenSlam);
            Shake(0.2f, 1.8f);
            yield return Hit(beak, 0.16f);
            if (i == 0 && phase == 3) { clips.Play("land", 0.3f, true); continue; }
        }
        clips.Play("stuck");
        yield return Beat.Wait(3);
        clips.Play("idle");
    }

    private IEnumerator Leap() {
        yield return Beat.Wait(1);
        Face();
        SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
        clips.Play("crouch", Beat.Seconds * 0.7f);
        yield return Beat.Wait(1);
        Face();
        float time = Beat.Seconds * 0.98f, from = transform.position.x, to = Inside(player.position.x);
        clips.Play("air", time);
        SoundManager.Play(SoundId.WardenLeap);
        for (float t = 0f; t < 1f; t += Time.deltaTime / time) {
            float k = t * 2f - 1f;
            transform.position = new Vector3(Mathf.Lerp(from, to, t), Floor + leap * (1f - k * k), 0f);
            yield return null;
        }
        transform.position = new Vector3(to, Floor, 0f);
        clips.Play("land", 0.5f);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.3f, 2.6f);
        for (int s = -1; s <= 1; s += 2) Instantiate(firePrefab, new Vector3(to + s * 2f, Floor, 0f), Quaternion.identity).Run(s, s < 0 ? Left + 0.6f : Right - 0.6f);
        yield return Hit(feet, 0.14f);
        yield return Beat.Wait(2);
    }

    private void Spit(float x, float time) {
        Vector2 at = (Vector2)transform.position + new Vector2(mouth.x * facing, mouth.y);
        x = Mathf.Clamp(x, Left + 1f, Right - 1f);
        Instantiate(emberPrefab, at, Quaternion.identity).Launch(new Vector2((x - at.x) / time, (Floor + 0.4f - at.y) / time + 0.5f * pull * time), pull, transform, Floor);
        SoundManager.PlayFrom(SoundId.LampSpit, at);
    }

    private IEnumerator Coals() {
        // From as far as he can: room to see them come.
        if (Gap < 7f) {
            float away = player.position.x > Middle ? Left + 5f : Right - 5f;
            clips.Play("step");
            while (Mathf.Abs(transform.position.x - away) > 0.3f && Gap < 11f) {
                Face(away > transform.position.x ? 1 : -1);
                X(transform.position.x + facing * walk * 1.5f * Time.deltaTime);
                yield return null;
            }
        }
        yield return Beat.Wait(1);
        Face();
        clips.Play("gulp", Beat.Seconds * 0.8f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return Beat.Wait(1);
        for (int i = 0, n = phase + 2; i < n; i++) {
            Face();
            clips.Play("spit", Beat.Seconds * 0.7f);
            // The first at him, the next to both sides of him.
            Spit(player.position.x + (i + 1) / 2 * apart * (i % 2 == 0 ? 1f : -1f), Beat.Seconds * 1.4f);
            yield return Beat.Wait(1);
        }
        clips.Play("idle");
        yield return Beat.Wait(1);
    }

    private IEnumerator Crow() {
        lasted = 0;
        yield return Step(Clear(transform.position.x));
        yield return Beat.Till(0);
        Face();
        clips.Play("fill", Beat.Seconds * 2.6f);
        SoundManager.Play(SoundId.WardenHeat);
        health.Staggered = true;
        float had = health.Normalized;
        for (int to = Beat.Count + 3; Beat.Count < to;) {
            glow.intensity = light0 * Mathf.Lerp(glow.intensity / light0, 5f, Time.deltaTime * 2f);
            // What was meant to come out as a crow goes down the wrong way.
            if (had - health.Normalized >= chokes) { health.Staggered = false; Stagger(chokedTime); yield break; }
            yield return null;
        }
        health.Staggered = false;
        crows = Mathf.Min(crows + 1, pace.Length - 1);
        Beat.Pace(pace[crows]);
        Cry(Beat.Seconds * 1.4f);
        LightFlash.Ring((Vector2)transform.position + new Vector2(3f * facing, 6f), 16f, 0.7f, new Color(1f, 0.72f, 0.36f));
        // The outer two first, the one in the middle last.
        if (crows <= hammers.Length) hammers[crows - 1].Wake(true);
        for (int i = 0; i < phase + 1; i++) Spit(Mathf.Lerp(Left + 3f, Right - 3f, (i + Random.Range(0.2f, 0.8f)) / (phase + 1f)), 1.5f + 0.12f * i);
        yield return Beat.Wait(2);
        clips.Play("idle");
    }

    protected override void Cleared() {
        foreach (Ember e in FindObjectsByType<Ember>(FindObjectsSortMode.None)) Destroy(e.gameObject);
        foreach (FloorFire f in FindObjectsByType<FloorFire>(FindObjectsSortMode.None)) Destroy(f.gameObject);
        foreach (Hammer h in hammers) h.Wake(false);
    }

    // He tries once more. The key in his back stops, and the machine goes on without him, as it always did.
    protected override IEnumerator Ending() {
        Beat.Pace(44f);
        clips.Play("dead", 3.6f);
        for (float t = 0f; t < 4.4f; t += Time.deltaTime) {
            transform.position = new Vector3(transform.position.x, Mathf.MoveTowards(transform.position.y, Floor, 16f * Time.deltaTime), 0f);
            glow.intensity = light0 * Mathf.Lerp(2f, 0f, t / 3.6f);
            yield return null;
        }
    }
}

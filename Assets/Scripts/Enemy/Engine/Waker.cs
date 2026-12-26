using System.Collections;
using UnityEngine;

// Every morning he crows the machine awake. Nobody told him that nobody comes to work any more.
// He is IRON: a blade rings off him. What can hurt him hangs over the hall and falls on the beat, and he does not know it, because he goes to where the hero is and to
// nothing else. So he has to be led: stand under a hammer, be gone when he comes down, and it takes a layer of iron off him. For the one bar it needs to rise again he lies
// there and burns openly. Then he tears himself free, crows, the beat gets faster and one hammer more wakes up. After the third there is no iron left, only rods and fire.
//   Peck    he comes as near as his beak reaches, leans back for two blows and hacks on the third. Never stuck: he is up again on the next blow.
//   Leap    down for one, up for one, on to where the hero stood when he left the floor. From the second part on two fires run from where he lands.
//   Coals   one on every blow, and they burn where they fall. A blow puts one out.
// Whoever burns himself (below a third of his life) has a blade hot enough to bite iron, for half.
public class Waker : RegionBoss {
    [Header("His")]
    [SerializeField] private EnemyHitbox beak;
    [SerializeField] private EnemyHitbox feet;
    [SerializeField] private Ember emberPrefab;
    [SerializeField] private FloorFire firePrefab;
    [SerializeField] private Vector2 mouth = new(4.2f, 5.6f);
    [Tooltip("What flies off him")] [SerializeField] private Sprite[] plates;
    [Tooltip("The tin chick that goes under the first hammer, and what is left of it")] [SerializeField] private Sprite[] chick, broken;

    [Header("The loft")]
    [Tooltip("In the order they wake up")] [SerializeField] private Hammer[] hammers;
    [Tooltip("Blows a minute, by how much of his iron is gone")] [SerializeField] private float[] pace = { 72f, 80f, 88f, 98f };

    [Header("Iron")]
    [SerializeField] private int layers = 3;
    [SerializeField] private int struckDamage = 16;
    [Tooltip("So many blows he lies under it: the next time it falls he is gone")] [SerializeField] private float lies = 2.7f, liesBare = 1.8f;
    [Tooltip("How high the hammer comes to rest on his back, and how far beside it he can be and still be hit")] [SerializeField] private float back = 3f, wide = 3f;

    [Header("Moves")]
    [SerializeField] private float walk = 6f;
    [SerializeField] private float peckReach = 4.6f, leap = 7f, pull = 30f, apart = 4.2f;

    // On a second try the chick has already been under it.
    private static bool met;

    private int iron, crows;
    private bool open, leaves, firm;
    private TinChick tin;

    public int Iron => iron;

    protected override float Margin => 3f;
    protected override float Windup(float seconds) => seconds;
    protected override int Part => iron == layers ? 1 : iron > 0 ? 2 : 3;
    protected override float[] Marks => new float[0];
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Peck", "Leap" } : phase == 2 ? new[] { "Peck", "Leap", "Coals" } : new[] { "Peck", "Leap", "Coals", "Leap" };

    protected override void Awake() {
        base.Awake();
        iron = layers;
        health.Meets = Meets;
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

    // IRON

    private int Meets(int damage, Vector2 from) {
        if (iron == 0 || open || health.Staggered) return damage;
        Vector2 at = hurtbox.ClosestPoint(from + Vector2.up * 0.2f);
        IceBits.At(at, 7, 0.3f, 11f, IceBits.Hot);
        SoundManager.PlayFrom(SoundId.Clang, at);
        var him = player != null ? player.GetComponent<PlayerHealth>() : null;
        return him != null && him.CurrentStabilityState == PlayerHealth.StabilityState.Low ? Mathf.Max(1, damage / 2) : 0;
    }

    private bool Grounded => transform.position.y < Floor + 0.6f;
    private float High(Hammer h) => Fighting && !health.IsDead && !leaves && Grounded && Mathf.Abs(transform.position.x - h.transform.position.x) < wide ? back : 0f;

    private void Struck(Hammer h, bool onSomething) {
        if (tin != null) tin.Under(h.transform.position.x);
        if (!onSomething || leaves || !Fighting || health.IsDead) return;
        open = true;
        // Bare, a hammer hurts him as any blow does. It was the iron that had to come off.
        health.TakeDamage(iron > 0 ? struckDamage : struckDamage / 2, h.transform.position);
        open = false;
        SoundManager.Play(SoundId.Clang);
        Vector2 at = (Vector2)transform.position + Vector2.up * back;
        IceBits.At(at, 22, 2f, 17f, IceBits.Hot);
        LightFlash.Ring(at, 4f, 0.4f, new Color(1f, 0.8f, 0.45f));
        if (health.IsDead) return;
        bool wore = iron > 0;
        if (wore) {
            iron--;
            clips.Suit = (layers - iron).ToString();
            for (int i = 0; i < 4; i++) Scrap.Throw(plates, at + new Vector2(i - 1.5f, 0f), new Vector2((i - 1.5f) * 5f, Random.Range(9f, 15f)), Floor);
        }
        if (!wore && firm) return;
        firm = !wore;
        Stagger(Beat.Seconds * (wore ? lies : liesBare));
    }

    // He is out from under it before it comes down again.
    protected override IEnumerator Down(float seconds) {
        yield return base.Down(seconds);
        contact.gameObject.SetActive(true);
        leaves = true;
        bool angry = crows < layers - iron;
        yield return Jump(Clear(angry ? player.position.x > Middle ? Left : Right : transform.position.x), angry ? 0.55f : 0.4f, angry ? 4f : 2.6f);
        leaves = false;
    }

    protected override void Update() {
        string now = clips.Now;
        // Only what comes at him hurts.
        contact.enabled = now == "air" || now == "step";
        bool low = now == "peck" || now == "lift", sits = now == "stagger";
        hurtbox.offset = low ? new Vector2(1.6f, 2f) : sits ? new Vector2(0.4f, 1.9f) : new Vector2(0.2f, 3f);
        hurtbox.size = low ? new Vector2(7f, 4f) : sits ? new Vector2(5.6f, 3.8f) : new Vector2(3.8f, 6f);
    }

    // HOW IT BEGINS: he crows, the first hammer wakes, and a little thing of tin is under it. It was iron as well, and it had a fire in it as well.
    protected override IEnumerator Enter() {
        Hammer first = hammers[0];
        float under = first.transform.position.x;
        yield return new WaitForSeconds(0.3f);
        Face();
        if (!met) tin = TinChick.Walk(chick, broken, new Vector3(under - 7f, Floor, 0f), under);
        else TinChick.Lie(broken, new Vector3(under, Floor, 0f));
        if (!met) {
            clips.Play("fill", 1.1f);
            yield return new WaitForSeconds(1.1f);
        }
        Cry(0.9f);
        LightFlash.Ring((Vector2)transform.position + new Vector2(3f * facing, 6f), 16f, 0.7f, new Color(1f, 0.72f, 0.36f));
        Named();
        yield return new WaitForSeconds(0.9f);
        clips.Play("idle");
        // It wakes when the little one has arrived. Whoever looks at it sees what the hammers are for.
        for (float t = 0f; tin != null && !tin.There && t < 4f; t += Time.deltaTime) yield return null;
        first.Wake(true);
        for (float t = 0f; tin != null && !tin.Broken && t < 6f; t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(met ? 0.2f : 0.9f);
        met = true;
    }

    protected override IEnumerator Turns() { yield break; }
    // On the blow. Everything he does begins there.
    protected override IEnumerator Rest() { yield return Beat.Wait(1); }

    protected override IEnumerator Do(string move) {
        if (crows < layers - iron) move = "Crow";
        yield return move == "Crow" ? Crow() : move == "Peck" ? Peck() : move == "Leap" ? Leap() : Coals();
        // One hammer can't hold him down for good: he has had his turn first.
        firm = false;
    }

    private void X(float x) => transform.position = new Vector3(Inside(x), transform.position.y, 0f);

    private IEnumerator Come(float near, float atMost) {
        if (Gap <= near) yield break;
        clips.Play("step");
        for (float t = 0f; t < atMost && Gap > near; t += Time.deltaTime) {
            Face();
            X(transform.position.x + facing * walk * (phase == 3 ? 1.4f : 1f) * Time.deltaTime);
            yield return null;
        }
        clips.Play("idle");
    }

    // Between two hammers. The only time he thinks of them is when he crows.
    private float Clear(float x) {
        float best = x, far = 999f;
        for (float at = Left + 3.5f; at <= Right - 3.5f; at += 0.5f) {
            bool under = false;
            foreach (Hammer h in hammers) under |= Mathf.Abs(h.transform.position.x - at) < wide + 0.4f;
            if (under || Mathf.Abs(at - x) >= far) continue;
            far = Mathf.Abs(at - x);
            best = at;
        }
        return best;
    }

    private IEnumerator Jump(float to, float time, float high) {
        float from = transform.position.x;
        to = Inside(to);
        Face(to > from ? 1 : -1);
        clips.Play("air", time);
        SoundManager.Play(SoundId.WardenLeap);
        for (float t = 0f; t < 1f; t += Time.deltaTime / time) {
            float k = t * 2f - 1f;
            transform.position = new Vector3(Mathf.Lerp(from, to, t), Floor + high * (1f - k * k), 0f);
            yield return null;
        }
        transform.position = new Vector3(to, Floor, 0f);
        clips.Play("land", 0.4f);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.3f, 2.4f);
    }

    private IEnumerator Peck() {
        yield return Come(peckReach, 2f);
        yield return Beat.Wait(1);
        Face();
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        clips.Play("aim", Beat.Seconds * 1.6f);
        for (int to = Beat.Count + 2; Beat.Count < to;) {
            if (Beat.Count < to - 1) Face();
            yield return null;
        }
        // Without his iron he goes on hacking, one on every blow, and comes along with it.
        for (int i = 0, n = phase == 3 ? 3 : 1; i < n; i++) {
            if (i > 0) {
                clips.Play("lift", Beat.Seconds * 0.5f);
                float from = transform.position.x;
                for (int to = Beat.Count + 1; Beat.Count < to;) {
                    X(Mathf.MoveTowards(transform.position.x, from + facing * 3f, 7f * Time.deltaTime));
                    yield return null;
                }
            }
            clips.Play("peck", 0.12f);
            SoundManager.Play(SoundId.WardenSlam);
            Shake(0.2f, 1.8f);
            yield return Hit(beak, 0.16f);
        }
        yield return new WaitForSeconds(Beat.Until * 0.6f);
        clips.Play("lift", 0.3f);
        yield return Beat.Wait(phase == 3 ? 2 : 1);
        clips.Play("idle");
    }

    private IEnumerator Leap() {
        for (int i = 0, n = phase == 3 ? 2 : 1; i < n; i++) {
            yield return Beat.Wait(1);
            Face();
            SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
            clips.Play("crouch", Beat.Seconds * 0.7f);
            yield return Beat.Wait(1);
            yield return Jump(player.position.x, Beat.Seconds * 0.98f, leap);
            if (phase > 1)
                for (int s = -1; s <= 1; s += 2) Instantiate(firePrefab, new Vector3(transform.position.x + s * 2f, Floor, 0f), Quaternion.identity).Run(s, s < 0 ? Left + 0.6f : Right - 0.6f);
            yield return Hit(feet, 0.14f);
        }
        yield return Beat.Wait(2);
    }

    private void Spit(float x, float time) {
        Vector2 at = (Vector2)transform.position + new Vector2(mouth.x * facing, mouth.y);
        x = Mathf.Clamp(x, Left + 1f, Right - 1f);
        Instantiate(emberPrefab, at, Quaternion.identity).Launch(new Vector2((x - at.x) / time, (Floor + 0.4f - at.y) / time + 0.5f * pull * time), pull, Floor);
        SoundManager.PlayFrom(SoundId.LampSpit, at);
    }

    private IEnumerator Coals() {
        yield return Beat.Wait(1);
        Face();
        clips.Play("gulp", Beat.Seconds * 0.8f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return Beat.Wait(1);
        for (int i = 0, n = phase + 1; i < n; i++) {
            Face();
            clips.Play("spit", Beat.Seconds * 0.7f);
            // The first at him, the next to both sides of him.
            Spit(player.position.x + (i + 1) / 2 * apart * (i % 2 == 0 ? 1f : -1f), Beat.Seconds * 1.4f);
            yield return Beat.Wait(1);
        }
        clips.Play("idle");
    }

    private IEnumerator Crow() {
        float to = Clear(transform.position.x);
        if (Mathf.Abs(to - transform.position.x) > 0.4f) yield return Jump(to, 0.4f, 2.5f);
        Face();
        clips.Play("fill", Beat.Seconds * 1.8f);
        SoundManager.Play(SoundId.WardenHeat);
        for (int until = Beat.Count + 2; Beat.Count < until;) {
            glow.intensity = light0 * Mathf.Lerp(glow.intensity / light0, 5f, Time.deltaTime * 2f);
            yield return null;
        }
        crows = layers - iron;
        Beat.Pace(pace[Mathf.Min(crows, pace.Length - 1)]);
        Cry(Beat.Seconds * 1.4f);
        LightFlash.Ring((Vector2)transform.position + new Vector2(3f * facing, 6f), 16f, 0.7f, new Color(1f, 0.72f, 0.36f));
        if (crows < hammers.Length) hammers[crows].Wake(true);
        yield return Beat.Wait(2);
        clips.Play("idle");
    }

    protected override void Cleared() {
        foreach (Ember e in FindObjectsByType<Ember>(FindObjectsSortMode.None)) Destroy(e.gameObject);
        foreach (FloorFire f in FindObjectsByType<FloorFire>(FindObjectsSortMode.None)) Destroy(f.gameObject);
        foreach (Hammer h in hammers) h.Wake(false);
    }

    // He tries once more, and nothing answers. The beat stops: for the first time since the last morning somebody wound him it is quiet in here.
    // When he is gone the machine starts again by itself. It never needed him.
    protected override IEnumerator Ending() {
        MusicDirector.Fight("");
        Beat.Pace(0.01f);
        clips.Play("dead", 3.6f);
        for (float t = 0f; t < 4.4f; t += Time.deltaTime) {
            transform.position = new Vector3(transform.position.x, Mathf.MoveTowards(transform.position.y, Floor, 16f * Time.deltaTime), 0f);
            glow.intensity = light0 * Mathf.Lerp(2f, 0f, t / 3.6f);
            yield return null;
        }
    }
}

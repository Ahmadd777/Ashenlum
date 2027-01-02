using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The frame the later bosses share: the opening, the bag of moves, the phases, the stagger and the
// death. A boss itself is only its moves. The rules are the Forge Warden's, which play well.
public abstract class RegionBoss : MonoBehaviour {
    [Header("References")]
    [SerializeField] protected SpriteClips clips;
    [SerializeField] protected Transform visual;
    [SerializeField] protected SpriteRenderer sprite;
    [SerializeField] protected MireMotherHealth health;
    [SerializeField] protected BoxCollider2D hurtbox;
    [SerializeField] protected EnemyHitbox contact;
    [SerializeField] protected SpriteRenderer marker;
    [SerializeField] protected Light2D glow;
    [SerializeField] protected LumenDropper lumens;
    // The share of its health one stagger may cost it.
    [SerializeField, Range(0.05f, 1f)] private float staggerWorth = 0.17f;

    [Header("Arena")]
    [SerializeField] protected Transform leftEdge;
    [SerializeField] protected Transform rightEdge;
    [SerializeField] protected float ceiling = 14f;
    [SerializeField] protected LayerMask playerLayers = 1 << 7;

    [Header("Who")]
    [SerializeField] private string title;
    [SerializeField] protected Color tint = Color.white;
    [SerializeField] private SoundId cry;

    [Header("Phases (fraction of health)")]
    [SerializeField] private float phase2At = 0.68f;
    [SerializeField] private float phase3At = 0.34f;

    [Header("Rhythm, per phase")]
    [Tooltip("Between two moves. The real opening belongs to the end of a string of blows, not to every single one")] [SerializeField] private float[] pause = { 0.28f, 0.2f, 0.12f };
    [SerializeField] private float[] windupScale = { 1f, 0.9f, 0.82f };

    private readonly List<string> bag = new();
    private Coroutine fight, act;
    private string last = "";
    private float staggerFor;

    protected Transform player;
    protected int phase = 1, facing = -1;
    protected float light0;

    public System.Action OnDied;
    public bool Fighting => fight != null;
    public int Phase => phase;
    public string Doing { get; private set; } = "";
    public MireMotherHealth Health => health;

    // Two fixed ends, unless the ground of this boss moves.
    protected virtual float Floor => leftEdge.position.y;
    protected virtual float Left => leftEdge.position.x;
    protected virtual float Right => rightEdge.position.x;
    protected float Middle => (Left + Right) * 0.5f;
    protected virtual float Margin => 2.5f;
    protected float Inside(float x) => Mathf.Clamp(x, Left + Margin, Right - Margin);
    protected virtual float Windup(float seconds) => seconds * windupScale[phase - 1];
    protected float Gap => Mathf.Abs(player.position.x - transform.position.x);

    // What every fight may answer for itself (Docs/study/bosses.md, 4). Left alone they give the old answer, and two fights with the old answer feel the same:
    // which part of it this is, what stands on its bar, how it begins, what lies between two parts, and how long it rests before the next move.
    protected virtual int Part => health.Normalized <= phase3At ? 3 : health.Normalized <= phase2At ? 2 : 1;
    protected virtual float[] Marks => new[] { phase2At, phase3At };
    protected virtual IEnumerator Enter() {
        yield return new WaitForSeconds(0.5f);
        Face();
        Cry(0.8f);
        Named();
        yield return new WaitForSeconds(1.5f);
    }
    // Between two moves. Whoever turns round in a picture of its own does not flip here.
    protected virtual void Ready() {
        clips.Play("idle");
        Face();
    }
    protected virtual IEnumerator Turns() {
        Cry(0.8f);
        yield return new WaitForSeconds(1.2f);
    }
    protected virtual IEnumerator Rest() { yield return new WaitForSeconds(pause[phase - 1]); }
    protected void Named() => BossBar.Show(title, () => health == null || health.IsDead ? 0f : health.Normalized, Marks);

    // What it may do in this phase, and the one that opens it.
    protected abstract string[] Moves(int phase);
    protected virtual string Opener(int phase) => null;
    // Which of these comes next (Docs/Studio/Design/05_minds.md). By lot, unless this one looks at what he does. Asked between two strings only, never inside one.
    protected virtual string Choose(List<string> may) => may[Random.Range(0, may.Count)];
    // What it has noticed about him, gone with the fight.
    protected virtual void Forget() { }
    protected abstract IEnumerator Do(string move);
    // Whatever an interrupted attack left switched on.
    protected virtual void Quiet() { }
    protected virtual void Cleared() { }

    protected virtual void Awake() {
        light0 = glow.intensity;
        health.OnDied += Die;
        marker.enabled = false;
        contact.gameObject.SetActive(false);
        Flesh.Attach(health.gameObject, sprite);
        Quiet();
    }

    // The opening after a move is the player's. Its body must not hurt whoever comes in to use it.
    protected virtual void Update() => contact.enabled = clips.Now != "spent" && clips.Now != "tired" && clips.Now != "stagger";

    protected virtual void LateUpdate() {
        if (squash == Vector2.one) return;
        squash = Vector2.MoveTowards(squash, Vector2.one, 1.8f * Time.deltaTime);
        visual.localScale = new Vector3(facing * squash.x, squash.y, 1f);
    }

    protected virtual void OnDestroy() {
        if (health != null) health.OnDied -= Die;
        if (Fighting) BossBar.Hide();
    }

    public void Begin() {
        if (Fighting || health.IsDead) return;
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        player = p.transform;
        fight = StartCoroutine(Fight());
    }

    // Everything as before the fight.
    protected void Anew() {
        StopAllCoroutines();
        fight = act = null;
        staggerFor = 0f;
        phase = 1;
        last = null;
        bag.Clear();
        Forget();
        Doing = "";
        BossBar.Hide();
        health.Refill();
        Still();
        clips.Play("idle");
    }

    private IEnumerator Fight() {
        yield return Enter();
        contact.gameObject.SetActive(true);

        while (true) {
            Still();
            Ready();
            int now = Part;
            bool opens = now != phase;
            if (opens) {
                phase = now;
                bag.Clear();
                yield return Turns();
                Ready();
            }
            yield return Rest();

            act = StartCoroutine(Run(opens && Opener(phase) != null ? Opener(phase) : Next()));
            while (act != null && staggerFor <= 0f) yield return null;
            if (staggerFor <= 0f) continue;
            if (act != null) StopCoroutine(act);
            act = null;
            yield return Down(staggerFor);
            staggerFor = 0f;
        }
    }

    private IEnumerator Run(string move) {
        Doing = last = move;
        bag.Remove(move);
        yield return Do(move);
        Doing = "";
        act = null;
    }

    // Every move once before any repeats, and never the same one twice running.
    private string Next() {
        if (bag.Count == 0) bag.AddRange(Moves(phase));
        List<string> choices = bag.FindAll(m => m != last);
        if (choices.Count == 0) choices = new List<string>(System.Array.FindAll(Moves(phase), m => m != last));
        // Who has only one move left does it again, or he would stand there for good.
        return choices.Count == 0 ? last : Choose(choices);
    }

    // Knocks it off its feet for a while. Moves call this, or the world does.
    protected bool Stagger(float seconds) {
        if (!Fighting || health.IsDead || staggerFor > 0f) return false;
        staggerFor = seconds;
        return true;
    }

    protected virtual IEnumerator Down(float seconds) {
        Doing = "Staggered";
        Still();
        health.Staggered = true;
        contact.gameObject.SetActive(false);
        clips.Play("stagger", 0.4f);
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.12f);
        Shake(0.4f, 2.6f);
        SoundManager.Play(SoundId.Break);
        float left = health.Normalized;
        for (float t = 0f; t < seconds; t += Time.deltaTime) {
            // One opening is worth so much and no more, or quick weapons skip a whole phase.
            if (left - health.Normalized >= staggerWorth) break;
            // If it was in the air it comes down first.
            Vector3 p = transform.position;
            transform.position = new Vector3(Inside(p.x), Mathf.MoveTowards(p.y, Floor, 30f * Time.deltaTime), 0f);
            glow.intensity = light0 * Mathf.Lerp(3f, 0.3f, t / 0.8f);
            yield return null;
        }
        health.Staggered = false;
        contact.gameObject.SetActive(true);
        Doing = "";
    }

    private void Die() {
        StopAllCoroutines();
        act = null;
        StartCoroutine(Death());
    }

    private IEnumerator Death() {
        Doing = "Dead";
        BossBar.Hide();
        Still();
        contact.gameObject.SetActive(false);
        hurtbox.enabled = false;
        foreach (Shard s in FindObjectsByType<Shard>(FindObjectsSortMode.None)) Destroy(s.gameObject);
        foreach (Upthrust u in FindObjectsByType<Upthrust>(FindObjectsSortMode.None)) Destroy(u.gameObject);
        foreach (WardenShock w in FindObjectsByType<WardenShock>(FindObjectsSortMode.None)) Destroy(w.gameObject);
        Cleared();
        if (GameManager.Instance != null) GameManager.Instance.CountKill();
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.35f);
        SoundManager.Play(SoundId.BossDown);
        Shake(1.4f, 2.8f);
        yield return Ending();
        if (lumens != null) lumens.Drop();
        for (float t = 0f; t < 1.2f; t += Time.deltaTime) {
            sprite.color = new Color(1f, 1f, 1f, 1f - t / 1.2f);
            yield return null;
        }
        OnDied?.Invoke();
        Destroy(gameObject);
    }

    // The last picture of it, before the light it leaves.
    protected virtual IEnumerator Ending() {
        clips.Play("dead", 1.6f);
        for (float t = 0f; t < 2.2f; t += Time.deltaTime) {
            transform.position = new Vector3(transform.position.x, Mathf.MoveTowards(transform.position.y, Floor, 16f * Time.deltaTime), 0f);
            glow.intensity = light0 * Mathf.Lerp(4f, 0f, t / 2f);
            yield return null;
        }
    }

    // SMALL THINGS

    private void Still() {
        marker.enabled = false;
        glow.intensity = light0;
        sprite.color = Color.white;
        visual.localRotation = Quaternion.identity;
        Quiet();
    }

    protected void Cry(float time) {
        clips.Play("cry", time * 0.5f);
        Shake(time, 2.2f);
        SoundManager.Play(cry);
    }

    protected void Face() {
        if (player != null) Face(player.position.x >= transform.position.x ? 1 : -1);
    }

    protected void Face(int way) {
        facing = way;
        visual.localScale = new Vector3(way, 1f, 1f);
    }

    protected void Go(float x, float y) => transform.position = new Vector3(Inside(x), y, 0f);

    protected IEnumerator Glide(Vector2 to, float time) {
        Vector2 from = transform.position;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            Vector2 at = Vector2.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t / time));
            Go(at.x, at.y);
            yield return null;
        }
        Go(to.x, to.y);
    }

    // SPEED (asked for on 2026-12-28: every fight was stand, warn, one blow, rest). A boss runs at him, leaps at him and strings its blows together.
    // Only the first blow of a string is announced at length; those after it come in the same order every time, and that is what he learns.
    private Vector2 squash = Vector2.one;
    private float nextImage;

    protected void Squash(float wide, float high) => squash = new Vector2(wide, high);

    protected void Trail() {
        if (Time.time < nextImage) return;
        nextImage = Time.time + 0.035f;
        Afterimage.Of(sprite, new Color(1f, 1f, 1f, 0.45f));
    }

    // After him until he is within reach. It leans into the run and out of it, and turns when he has got past.
    protected IEnumerator Chase(string clip, float reach, float speed, float most) {
        clips.Play(clip);
        float v = 0f;
        for (float t = 0f; t < most && Gap > reach; t += Time.deltaTime) {
            Face();
            v = Mathf.MoveTowards(v, facing * speed, speed * 7f * Time.deltaTime);
            Go(transform.position.x + v * Time.deltaTime, Floor);
            yield return null;
        }
        Face();
    }

    // Along the floor in one go, with the box on that hurts.
    protected IEnumerator Rush(float to, float speed, EnemyHitbox box, System.Action<float> passes = null) {
        to = Inside(to);
        Squash(1.25f, 0.85f);
        if (box != null) box.gameObject.SetActive(true);
        float x = transform.position.x, v = speed * 0.4f;
        for (float t = 0f; t < 0.12f || !Mathf.Approximately(x, to); t += Time.deltaTime) {
            v = Mathf.MoveTowards(v, speed, speed * 9f * Time.deltaTime);
            x = Mathf.MoveTowards(x, to, v * Time.deltaTime);
            Go(x, Floor);
            Trail();
            passes?.Invoke(x);
            yield return null;
        }
        if (box != null) box.gameObject.SetActive(false);
    }

    protected IEnumerator Leap(float to, float high, float time) {
        float from = transform.position.x;
        to = Inside(to);
        Squash(0.82f, 1.2f);
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float k = t / time;
            Go(Mathf.Lerp(from, to, k), Floor + high * 4f * k * (1f - k));
            Trail();
            yield return null;
        }
        Go(to, Floor);
        Squash(1.28f, 0.76f);
    }

    protected IEnumerator Hit(EnemyHitbox box, float time) {
        box.gameObject.SetActive(true);
        yield return new WaitForSeconds(time);
        box.gameObject.SetActive(false);
    }

    protected void Mark(float x, float strength) {
        marker.enabled = true;
        marker.transform.position = new Vector3(x, Floor + 0.1f, 0f);
        marker.color = new Color(tint.r, tint.g, tint.b, strength);
    }

    protected static void Shake(float time, float amount) {
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(time, amount, 2f);
    }
}

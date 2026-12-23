using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Spark Bats hunt together but are polite about it: one dives at a time, and it lights up first. The
// player who watches the bright one is safe from all three. Every one that dies makes the rest
// quicker, so the last bat is the dangerous one: the closer to death, the stronger, like you.
public class SparkBatAI : MonoBehaviour, IRespawnReset {
    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private EnemyState state;
    [SerializeField] private Rigidbody2D body;
    [SerializeField] private Light2D glow;
    // Only a diving bat hurts. The promise is that the bright one is the only one to watch.
    [SerializeField] private EnemyHitbox contact;
    [SerializeField] private LayerMask groundLayers;

    [Header("Flight")]
    [SerializeField] private float speed = 6.5f;
    [SerializeField] private float sight = 13f;
    [SerializeField] private float leash = 18f;
    [SerializeField] private float ringWidth = 4.6f;
    [SerializeField] private float ringHeight = 4.2f;

    [Header("Dive")]
    [SerializeField] private float sparkTime = 0.6f;
    [SerializeField] private float diveSpeed = 21f;
    [SerializeField] private float diveLength = 10f;
    [SerializeField] private float tiredTime = 0.9f;
    // Seconds between two dives of the flock, with three alive and with one.
    [SerializeField] private float restFull = 1.1f;
    [SerializeField] private float restAlone = 0.45f;
    [SerializeField] private float flockRadius = 22f;

    private static readonly List<SparkBatAI> flying = new List<SparkBatAI>();

    private Transform player;
    private Vector2 home;
    private float nextDive;
    private bool busy;
    private float phase;

    // Play mode can start without reloading scripts, and then the list keeps last session's bats.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void Clear() => flying.Clear();

    private void Awake() {
        home = transform.position;
        phase = Random.value * 6f;
    }

    private void OnEnable() => flying.Add(this);
    private void OnDisable() => flying.Remove(this);

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        busy = false;
        transform.rotation = Quaternion.identity;
        glow.intensity = 0.8f;
        contact.gameObject.SetActive(false);
        nextDive = Time.time + 1f;
        clips.Play("fly");
    }

    private bool InFlock(SparkBatAI other) => Vector2.Distance(other.transform.position, transform.position) < flockRadius;

    private void FixedUpdate() {
        if (busy || state.IsKnocked || player == null) return;

        phase += Time.fixedDeltaTime;
        bool sees = Vector2.Distance(player.position, home) < leash
                    && Vector2.Distance(player.position, transform.position) < sight
                    && !Physics2D.Linecast(transform.position, player.position, groundLayers);

        // Each keeps its own place on a slow arc over the player's head.
        int place = 0, flock = 0;
        bool turnTaken = false;
        foreach (SparkBatAI b in flying) {
            if (!InFlock(b)) continue;
            if (b == this) place = flock;
            if (b.busy) turnTaken = true;
            flock++;
        }

        Vector2 goal = home;
        if (sees) {
            float a = Mathf.PI * (0.5f + (flock > 1 ? place / (flock - 1f) - 0.5f : 0f) * 0.6f) + Mathf.Sin(phase * 0.9f) * 0.35f;
            goal = (Vector2)player.position + new Vector2(Mathf.Cos(a) * ringWidth, Mathf.Sin(a) * ringHeight);
        }
        goal.y += Mathf.Sin(phase * 5f) * 0.3f;

        Vector2 want = Vector2.ClampMagnitude((goal - body.position) * 2.4f, sees ? speed : speed * 0.5f);
        body.linearVelocity = Vector2.Lerp(body.linearVelocity, want, 0.12f);

        if (sees && !turnTaken && Time.time >= nextDive && Vector2.Distance(goal, body.position) < 2.5f) StartCoroutine(Dive());
    }

    private IEnumerator Dive() {
        busy = true;
        clips.Play("spark", sparkTime * 0.5f);
        SoundManager.PlayFrom(SoundId.BatScreech, transform.position);
        for (float t = 0f; t < sparkTime; t += Time.deltaTime) {
            glow.intensity = Mathf.Lerp(0.8f, 5f, t / sparkTime);
            if (!state.IsKnocked) body.linearVelocity = Vector2.Lerp(body.linearVelocity, Vector2.up * 1.2f, 0.2f);
            yield return null;
        }

        // The line is drawn now. Moving after this moment is what saves the player.
        Vector2 way = ((Vector2)player.position - body.position).normalized;
        transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(way.y, way.x) * Mathf.Rad2Deg + 90f);
        clips.Play("dive");
        contact.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.EnemyDive, transform.position);
        for (float gone = 0f; gone < diveLength; gone += diveSpeed * Time.fixedDeltaTime) {
            // A blow in flight ends the dive.
            if (state.IsKnocked || Physics2D.Raycast(body.position, way, 0.9f, groundLayers)) break;
            body.linearVelocity = way * diveSpeed;
            yield return new WaitForFixedUpdate();
        }

        contact.gameObject.SetActive(false);
        transform.rotation = Quaternion.identity;
        clips.Play("tired");
        glow.intensity = 0.2f;
        for (float t = 0f; t < tiredTime; t += Time.fixedDeltaTime) {
            if (!state.IsKnocked) body.linearVelocity = Vector2.Lerp(body.linearVelocity, Vector2.up * 0.8f, 0.2f);
            yield return new WaitForFixedUpdate();
        }

        int alive = 0;
        foreach (SparkBatAI b in flying) if (InFlock(b)) alive++;
        float rest = Mathf.Lerp(restAlone, restFull, (alive - 1) / 2f);
        // The others wait too, and this one goes to the back of the line.
        foreach (SparkBatAI b in flying) if (InFlock(b)) b.nextDive = Mathf.Max(b.nextDive, Time.time + rest);
        nextDive = Time.time + rest + (alive > 1 ? 0.6f : 0f);

        glow.intensity = 0.8f;
        clips.Play("fly");
        busy = false;
    }
}

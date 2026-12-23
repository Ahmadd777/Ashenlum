using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The Gloommoth drifts closer than is comfortable, then opens its wings and stares. The ring that
// grows around it is exactly the size of the flash that follows: back off, or cut it down first.
// Afterwards it sinks, spent and in reach, which is when a patient player gets paid.
public class GloommothAI : MonoBehaviour, IRespawnReset {
    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private EnemyState state;
    [SerializeField] private Rigidbody2D body;
    [SerializeField] private Light2D glow;
    [SerializeField] private LineRenderer ring;
    [SerializeField] private LayerMask groundLayers;

    [Header("Flight")]
    [SerializeField] private float speed = 4.2f;
    [SerializeField] private float sight = 11f;
    [SerializeField] private float leash = 14f;
    [SerializeField] private float hoverHeight = 2.6f;
    [SerializeField] private float bob = 0.6f;

    [Header("Stare and flash")]
    [SerializeField] private float triggerRange = 4f;
    [SerializeField] private float stareTime = 0.95f;
    [SerializeField] private float flashRadius = 3.6f;
    [SerializeField] private int flashDamage = 20;
    [SerializeField] private float flashTime = 0.22f;
    [SerializeField] private float spentTime = 1.5f;
    [SerializeField] private float cooldown = 1.2f;
    [SerializeField] private float glowIntensity = 5f;

    private Transform player;
    private PlayerHealth playerHealth;
    private Vector2 home;
    private float nextStare;
    private bool busy;
    private float phase;

    private void Awake() {
        home = transform.position;
        phase = Random.value * 6f;
        ring.useWorldSpace = false;
        ring.loop = true;
        ring.positionCount = 40;
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) {
            player = p.transform;
            playerHealth = p.GetComponentInParent<PlayerHealth>();
        }
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        busy = false;
        nextStare = Time.time + 0.5f;
        glow.intensity = 0f;
        SetRing(0f, 0f);
        clips.Play("fly");
    }

    private void FixedUpdate() {
        if (busy || state.IsKnocked || player == null) return;

        phase += Time.fixedDeltaTime;
        bool sees = Vector2.Distance(player.position, home) < leash
                    && Vector2.Distance(player.position, transform.position) < sight
                    && !Physics2D.Linecast(transform.position, player.position, groundLayers);

        Vector2 goal = sees ? (Vector2)player.position + new Vector2(Mathf.Sin(phase * 0.8f) * 2.2f, hoverHeight) : home;
        goal.y += Mathf.Sin(phase * 2.6f) * bob;

        Vector2 want = Vector2.ClampMagnitude((goal - body.position) * 1.6f, sees ? speed : speed * 0.6f);
        body.linearVelocity = Vector2.Lerp(body.linearVelocity, want, 0.08f);

        if (sees && Time.time >= nextStare && Vector2.Distance(player.position, transform.position) < triggerRange)
            StartCoroutine(Stare());
    }

    private IEnumerator Stare() {
        busy = true;
        clips.Play("stare", stareTime * 0.6f);

        for (float t = 0f; t < stareTime; t += Time.deltaTime) {
            float k = t / stareTime;
            body.linearVelocity = Vector2.Lerp(body.linearVelocity, Vector2.zero, 0.15f);
            glow.intensity = glowIntensity * k;
            // Full size early, then it brightens: the size is the warning, so it must not lie.
            SetRing(flashRadius * Mathf.SmoothStep(0f, 1f, k * 2.5f), k);
            yield return null;
        }

        clips.Play("burst", flashTime * 2f);
        glow.intensity = glowIntensity * 2.5f;
        SoundManager.PlayFrom(SoundId.MothDrain, transform.position);
        if (playerHealth != null && Vector2.Distance(player.position, transform.position) <= flashRadius
            && !Physics2D.Linecast(transform.position, player.position, groundLayers))
            playerHealth.TakeDamage(flashDamage, transform.position);

        for (float t = 0f; t < flashTime; t += Time.deltaTime) {
            SetRing(flashRadius, 1f - t / flashTime);
            yield return null;
        }
        SetRing(0f, 0f);

        // Spent: it sinks until something holds it up, and does nothing about you.
        clips.Play("dive");
        for (float t = 0f; t < spentTime; t += Time.deltaTime) {
            glow.intensity = Mathf.Lerp(glowIntensity, 0f, t * 3f);
            bool floor = Physics2D.Raycast(transform.position, Vector2.down, 1.4f, groundLayers);
            if (!state.IsKnocked) body.linearVelocity = new Vector2(0f, floor ? 0f : -2.2f);
            yield return null;
        }

        clips.Play("fly");
        nextStare = Time.time + cooldown;
        busy = false;
    }

    private void SetRing(float radius, float strength) {
        ring.enabled = strength > 0.01f;
        if (!ring.enabled) return;

        for (int i = 0; i < ring.positionCount; i++) {
            float a = i * Mathf.PI * 2f / ring.positionCount;
            ring.SetPosition(i, new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f) * radius);
        }
        ring.widthMultiplier = Mathf.Lerp(0.05f, 0.16f, strength);
        ring.startColor = ring.endColor = new Color(0.85f, 0.96f, 0.42f, Mathf.Lerp(0.25f, 0.95f, strength));
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.yellow;
        Gizmos.DrawWireSphere(transform.position, flashRadius);
    }
}

using UnityEngine;

// The ceiling shooter's shot: small, slow off the mark, speeds up and steers toward the player.
// One hit from the player breaks it.
public class CeilingShot : MonoBehaviour, IDamageable {
    [Header("Flight")]
    [SerializeField] private float lifetime = 4f;

    [SerializeField] private AnimationCurve speedCurve = new AnimationCurve(
        new Keyframe(0f, 0.3f),
        new Keyframe(1f, 1.8f));

    [SerializeField] private float curveTime = 0.8f;

    // Degrees a second it turns toward the player.
    [SerializeField] private float homing = 90f;

    [SerializeField] private float startScale = 0.2f;
    [SerializeField] private float growTime = 0.25f;

    [Header("Hits")]
    [SerializeField] private float radius = 0.6f;
    [SerializeField] private LayerMask playerLayers;

    [Header("Walls")]
    [SerializeField] private LayerMask groundLayers;

    private Transform target;
    private Vector2 direction;
    private float baseSpeed;
    private float elapsed;
    private int damage;
    private float despawnAt;
    private bool spent;
    private Vector3 fullScale;
    private float size = 1f;

    private void Awake() {
        fullScale = transform.localScale;
    }

    public void Launch(Transform player, float speed, int dmg) {
        target = player;
        direction = ((Vector2)(player.position - transform.position)).normalized;
        baseSpeed = speed;
        damage = dmg;
        despawnAt = Time.time + lifetime;

        size = growTime <= 0f ? 1f : startScale;
        transform.localScale = fullScale * size;
    }

    private void Update() {
        elapsed += Time.deltaTime;

        size = growTime <= 0f ? 1f : Mathf.Lerp(startScale, 1f, elapsed / growTime);
        transform.localScale = fullScale * size;

        float k = curveTime <= 0f ? 1f : Mathf.Clamp01(elapsed / curveTime);
        float speed = baseSpeed * speedCurve.Evaluate(k);

        Vector2 from = transform.position;

        // Stops steering once it has hit, or it circles the player.
        if (!spent) {
            Vector2 toTarget = (Vector2)target.position - from;
            direction = Vector3.RotateTowards(direction, toTarget, homing * Mathf.Deg2Rad * Time.deltaTime, 0f);
        }

        Vector2 step = direction * speed * Time.deltaTime;

        if (!spent) {
            RaycastHit2D hit = Physics2D.CircleCast(from, radius * size, step.normalized, step.magnitude, playerLayers);
            PlayerHealth player = hit.collider != null ? hit.collider.GetComponentInParent<PlayerHealth>() : null;

            if (player != null) {
                spent = true;
                player.TakeDamage(damage, from);
            }
        }

        if (Physics2D.Raycast(from, step.normalized, step.magnitude, groundLayers)) {
            Destroy(gameObject);
            return;
        }

        transform.position = from + step;

        if (Time.time >= despawnAt) Destroy(gameObject);
    }

    public bool TakeDamage(int dmg, Vector2 attackerPos) {
        Destroy(gameObject);
        return true;
    }

    private void OnDrawGizmos() {
        Gizmos.color = Color.magenta;
        Gizmos.DrawWireSphere(transform.position, radius);
    }
}

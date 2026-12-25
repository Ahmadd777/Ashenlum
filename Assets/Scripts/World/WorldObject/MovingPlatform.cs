using UnityEngine;

// Moved by physics and not by its transform, so it has a velocity. PlayerMovement reads that
// and adds it to its own, which is what keeps somebody standing here standing here.
public class MovingPlatform : MonoBehaviour, ICarries {
    [Header("References")]
    [SerializeField] private Transform pointA;
    [SerializeField] private Transform pointB;

    [Header("Settings")]
    [SerializeField] private float speed = 2f;
    [SerializeField] private float waitTime = 0.5f;
    // Eases away from and into each end, so the ride never jerks.
    [SerializeField] private float easeDistance = 1.2f;

    private Rigidbody2D rb;
    private Transform target;
    private float waitTimer;

    // What it does during the coming physics step.
    public Vector2 Velocity { get; private set; }

    private void Awake() {
        // Added here so the prefab and the scenes stay as they are.
        if (!TryGetComponent(out rb)) rb = gameObject.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
    }

    private void Start() => target = pointB;

    private void FixedUpdate() {
        Velocity = Vector2.zero;
        if (waitTimer > 0f) {
            waitTimer -= Time.fixedDeltaTime;
            return;
        }

        Vector2 at = rb.position, to = target.position;
        Vector2 from = (target == pointA ? pointB : pointA).position;
        float near = Mathf.Min(Vector2.Distance(at, to), Vector2.Distance(at, from));
        float pace = easeDistance <= 0f ? speed : speed * Mathf.Lerp(0.25f, 1f, near / easeDistance);

        Vector2 next = Vector2.MoveTowards(at, to, pace * Time.fixedDeltaTime);
        Velocity = (next - at) / Time.fixedDeltaTime;
        rb.MovePosition(next);

        if (Vector2.Distance(next, to) < 0.02f) {
            target = target == pointA ? pointB : pointA;
            waitTimer = waitTime;
        }
    }
}

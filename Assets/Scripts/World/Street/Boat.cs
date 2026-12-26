using UnityEngine;

// Goes up and down with the water and lies on the ground when there is none.
[RequireComponent(typeof(Rigidbody2D))]
public class Boat : MonoBehaviour, ICarries {
    [Tooltip("Its deck over the water")] [SerializeField] private float over = 0.6f;
    [Tooltip("Its deck when it lies on the ground, and as high as its rope lets it go")] [SerializeField] private float lies = 8f, highest = 99f;
    [SerializeField] private float sinksUnderHim = 0.3f;

    public Vector2 Velocity { get; private set; }

    private Rigidbody2D rb;
    private float loadedUntil, dip;

    private void Awake() => rb = GetComponent<Rigidbody2D>();

    private void OnCollisionStay2D(Collision2D hit) {
        if (hit.transform.position.y > transform.position.y && hit.collider.GetComponentInParent<PlayerMovement>() != null) loadedUntil = Time.time + 0.12f;
    }

    private void FixedUpdate() {
        bool afloat = Tide.Level + over > lies + 0.1f;
        dip = Mathf.MoveTowards(dip, loadedUntil > Time.time && afloat ? sinksUnderHim : 0f, 1.6f * Time.fixedDeltaTime);
        float y = Mathf.Clamp(Tide.Level + over - dip + (afloat ? 0.08f * Mathf.Sin(Time.time * 1.4f + rb.position.x) : 0f), lies, highest);
        Velocity = new Vector2(0f, (y - rb.position.y) / Time.fixedDeltaTime);
        rb.MovePosition(new Vector2(rb.position.x, y));
    }
}

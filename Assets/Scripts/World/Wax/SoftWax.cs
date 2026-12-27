using UnityEngine;

// A floor of soft wax: whoever keeps moving walks over it, whoever stands still goes down in it. It hurts nobody; it only holds his feet.
[RequireComponent(typeof(Rigidbody2D))]
public class SoftWax : MonoBehaviour, ICarries {
    [SerializeField] private float wide = 14f, deep = 1.3f;
    [Tooltip("So long he can stand before it gives way, and how fast it goes from there")] [SerializeField] private float holds = 0.5f, sinks = 0.8f, rises = 3f;

    public Vector2 Velocity { get; private set; }
    public float Sunk { get; private set; }

    private Rigidbody2D rb, body;
    private PlayerMovement legs;
    private float level, still;

    private void Awake() { rb = GetComponent<Rigidbody2D>(); level = rb.position.y; }

    private void FixedUpdate() {
        if (body == null) {
            legs = FindFirstObjectByType<PlayerMovement>();
            if (legs == null) return;
            body = legs.GetComponent<Rigidbody2D>();
        }
        float feet = body.position.y - 0.83f;
        bool on = Mathf.Abs(body.position.x - rb.position.x) < wide * 0.5f && Mathf.Abs(feet - rb.position.y) < 0.35f && legs.LastOnGroundTime > 0f;
        still = on && Mathf.Abs(body.linearVelocity.x) < 1f ? still + Time.fixedDeltaTime : 0f;
        float to = Sunk;
        if (still > holds) to = Mathf.Min(deep, Sunk + sinks * Time.fixedDeltaTime);
        // Walking he works himself out again, slower than he went in would feel like a fault.
        else if (!on || still == 0f) to = Mathf.Max(0f, Sunk - rises * Time.fixedDeltaTime);
        Velocity = new Vector2(0f, (Sunk - to) / Time.fixedDeltaTime);
        Sunk = to;
        rb.MovePosition(new Vector2(rb.position.x, level - Sunk));
    }
}

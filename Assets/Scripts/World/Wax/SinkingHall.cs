using System.Collections;
using UnityEngine;

// The floor of the last hall. Candles carry it; when the King burns one down it sinks with both of them on it, and the hall becomes a well.
[RequireComponent(typeof(Rigidbody2D))]
public class SinkingHall : MonoBehaviour, ICarries {
    [SerializeField] private float[] levels = { 64f, 52f, 38f };
    [SerializeField] private float speed = 3.4f;

    public Vector2 Velocity { get; private set; }
    public float Top => rb.position.y;
    public bool Sinking => rb.position.y > to + 0.001f;

    private Rigidbody2D rb;
    private float to;

    private void Awake() { rb = GetComponent<Rigidbody2D>(); to = rb.position.y; }

    public void Sink(int part) => to = levels[Mathf.Clamp(part - 1, 0, levels.Length - 1)];

    private void FixedUpdate() {
        float next = Mathf.MoveTowards(rb.position.y, to, speed * Time.fixedDeltaTime);
        Velocity = new Vector2(0f, (next - rb.position.y) / Time.fixedDeltaTime);
        rb.MovePosition(new Vector2(rb.position.x, next));
    }
}

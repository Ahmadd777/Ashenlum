using UnityEngine;

// One of the two baskets of a BasketLift. It knows who stands in it, and how fast it goes.
[RequireComponent(typeof(Rigidbody2D))]
public class LiftBasket : MonoBehaviour, ICarries {
    public Vector2 Velocity { get; private set; }
    public bool Loaded => loadedUntil > Time.time;
    // He stood in it a moment ago: who jumps to strike the knot still means this basket.
    public bool JustLoaded => loadedUntil + 1f > Time.time;

    private Rigidbody2D rb;
    private float loadedUntil = -9f;

    private void Awake() => rb = GetComponent<Rigidbody2D>();

    private void OnCollisionStay2D(Collision2D hit) {
        // From above only: a head against the underside is no weight.
        if (hit.transform.position.y > transform.position.y && hit.collider.GetComponentInParent<PlayerMovement>() != null) loadedUntil = Time.time + 0.12f;
    }

    public void Go(float y) {
        Velocity = new Vector2(0f, (y - rb.position.y) / Time.fixedDeltaTime);
        rb.MovePosition(new Vector2(rb.position.x, y));
    }
}

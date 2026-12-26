using UnityEngine;

// One of the steps that ride round on the great wheel. It never leans.
[RequireComponent(typeof(Rigidbody2D))]
public class WheelStep : MonoBehaviour, ICarries {
    public Vector2 Velocity { get; private set; }

    private Rigidbody2D rb;

    private void Awake() => rb = GetComponent<Rigidbody2D>();

    public void Go(Vector2 to) {
        Velocity = (to - rb.position) / Time.fixedDeltaTime;
        rb.MovePosition(to);
    }
}

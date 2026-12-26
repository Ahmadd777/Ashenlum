using UnityEngine;

// The low ways out of the drowned street. They stand open while the water is down and shut before it is back, so the walls stay dry inside.
[RequireComponent(typeof(Rigidbody2D))]
public class SluiceGate : MonoBehaviour {
    [SerializeField] private float opens = 7.5f;
    [Tooltip("Shut when the water stands over this")] [SerializeField] private float shutAbove = 7.4f;
    [SerializeField] private Vector2 size = new(1f, 7f);
    [SerializeField] private LayerMask playerLayers;

    private Rigidbody2D rb;
    private Vector2 shut;
    private float open;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        shut = rb.position;
    }

    private void FixedUpdate() {
        bool may = Tide.Level < shutAbove || Tide.Dry;
        // It never comes down on him: it waits until he is through.
        if (!may && open > 0f && Physics2D.OverlapBox(shut, size + new Vector2(0.6f, 0f), 0f, playerLayers)) may = true;
        open = Mathf.MoveTowards(open, may ? 1f : 0f, Time.fixedDeltaTime / (may ? 0.7f : 0.35f));
        rb.MovePosition(shut + Vector2.up * (opens * open));
    }
}

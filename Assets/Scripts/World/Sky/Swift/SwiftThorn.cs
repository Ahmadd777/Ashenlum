using UnityEngine;

// Whatever ends a try on the Swift's Road. A blade that moves can be struck from above: it throws him up (PogoTarget does that), but its edge is as sharp as the rest.
public class SwiftThorn : MonoBehaviour {
    [SerializeField] private Vector2 a, b;
    [Tooltip("Seconds there and back. Nothing: it stands still")] [SerializeField] private float round;
    [SerializeField] private float ahead;
    [SerializeField] private float spin;
    [SerializeField] private Transform picture;

    private void Update() {
        if (picture != null && spin != 0f) picture.Rotate(0f, 0f, spin * Time.deltaTime);
        if (round <= 0f) return;
        float k = 0.5f - 0.5f * Mathf.Cos((Time.time / round + ahead) * Mathf.PI * 2f);
        transform.position = Vector2.Lerp(a, b, k);
    }

    private void OnTriggerEnter2D(Collider2D c) => Cut(c);
    private void OnTriggerStay2D(Collider2D c) => Cut(c);

    private static void Cut(Collider2D c) {
        if (c.CompareTag("Player") && SwiftRoad.Here != null) SwiftRoad.Here.Fall();
    }
}

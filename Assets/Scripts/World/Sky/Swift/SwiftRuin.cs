using UnityEngine;

// The last stretch of the Swift's Road: the tower falls behind him. What has broken comes up from below, always at the same pace, and it waits for nobody.
// It starts when he leaves the perch, not before: whoever stands there may breathe. A fall puts it back.
public class SwiftRuin : MonoBehaviour {
    [Tooltip("It wakes above the first height and stops at the second")] [SerializeField] private float from, to;
    [SerializeField] private float pace = 3.6f, behind = 7f, hurry = 0.04f;
    [Tooltip("What has broken. Its upper edge is the edge that ends a try")] [SerializeField] private SpriteRenderer heap;
    [SerializeField] private SpriteRenderer[] bricks;

    private PlayerMovement legs;
    private bool woken;
    private float edge, since, rumble;
    private int falls;

    private void Start() {
        Lie();
        for (int i = 0; i < bricks.Length; i++) bricks[i].enabled = false;
    }

    private void Lie() {
        woken = false;
        since = 0f;
        edge = from - behind;
        heap.enabled = false;
        foreach (SpriteRenderer b in bricks) b.enabled = false;
    }

    private void Update() {
        SwiftRoad road = SwiftRoad.Here;
        if (road == null) return;
        if (legs == null) { legs = FindFirstObjectByType<PlayerMovement>(); falls = road.Falls; return; }
        float y = legs.rb.position.y;
        if (road.Falls != falls || y < from - 3f) { falls = road.Falls; if (woken) Lie(); }
        if (!woken) {
            if (y < from + 2.5f || y > to) return;
            woken = heap.enabled = true;
            SoundManager.Play(SoundId.WardenFloor);
        }
        since += Time.deltaTime;
        bool still = edge >= to - 2f;
        // A little quicker with every second, so that it is close when the end is close.
        if (!still) edge = Mathf.Min(to - 2f, edge + pace * (1f + hurry * since) * Time.deltaTime);
        // It comes in jerks, the way stone gives way. The jerk only ever lags behind the true edge.
        float jerk = still ? 0f : Mathf.Repeat(since * 2.2f, 1f) * 0.5f;
        heap.transform.position = new Vector3(heap.transform.position.x, edge - 0.5f + jerk, 0f);
        if (!still && (rumble -= Time.deltaTime) < 0f) {
            rumble = 0.45f;
            if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.4f, 0.12f, 2f);
            if (Mathf.Abs(y - edge) < 12f) SoundManager.PlayFrom(SoundId.Break, new Vector2(legs.rb.position.x, edge));
        }
        Rain(y, still);
        if (y - 0.6f < edge - 0.5f + jerk && y > from - 3f) road.Fall();
    }

    // Stones that come down behind him. They hurt nobody: they only say that it is all coming down.
    private void Rain(float y, bool still) {
        foreach (SpriteRenderer b in bricks) {
            Transform t = b.transform;
            if (!b.enabled) {
                if (still || Random.value > Time.deltaTime * 0.8f) continue;
                b.enabled = true;
                t.position = new Vector3(heap.transform.position.x + Random.Range(-5f, 5f), y + 13f, Random.Range(0f, 1f));
            }
            t.position += Vector3.down * (13f + 9f * t.position.z) * Time.deltaTime;
            t.Rotate(0f, 0f, (t.position.z - 0.5f) * 400f * Time.deltaTime);
            if (t.position.y < edge - 1f) b.enabled = false;
        }
    }
}

using TMPro;
using UnityEngine;

// A place to stand on the Swift's Road. The last one also says how long it took and how often he fell, big enough for a picture.
public class SwiftPerch : MonoBehaviour {
    [SerializeField] private bool first, top;
    [SerializeField] private TextMeshPro says;

    private void Start() { if (says != null) says.text = ""; }

    private void OnTriggerEnter2D(Collider2D c) {
        SwiftRoad road = SwiftRoad.Here;
        if (road == null || !c.CompareTag("Player")) return;
        float took = road.Clock;
        road.Rest((Vector2)transform.position + Vector2.up * 0.86f, first, top);
        if (says == null || !top || took <= 0f) return;
        says.text = $"{Said(took)}\n{road.Falls} {(road.Falls == 1 ? "FALL" : "FALLS")}\nBEST {Said(road.Best)}";
    }

    private static string Said(float s) => $"{(int)(s / 60f)}:{s % 60f:00.00}".Replace(',', '.');
}

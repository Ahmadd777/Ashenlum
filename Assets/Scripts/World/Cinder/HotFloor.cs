using UnityEngine;
using UnityEngine.Rendering.Universal;

// A floor that burns only while it glows, and only those who are still whole. Below a third of his
// health the player burns hotter than the iron, so the worst state to be in opens roads.
public class HotFloor : MonoBehaviour {
    [SerializeField] private Vector2 size = new Vector2(8f, 0.6f);
    [SerializeField] private int damage = 12;
    [SerializeField] private LayerMask playerLayers;

    [Header("Breath. No cool time means it never cools")]
    [SerializeField] private float coolTime = 2.2f;
    [SerializeField] private float warnTime = 0.9f;
    [SerializeField] private float hotTime = 1.6f;
    [SerializeField] private float offset;

    [Header("Look")]
    [SerializeField] private SpriteRenderer glowing;
    [SerializeField] private Light2D[] lights;
    [SerializeField] private float brightness = 1.1f;

    private const string SeenEvent = "ember_walk";

    private float heat;

    private void Update() {
        float want = Want(out _);
        heat = Mathf.MoveTowards(heat, want, Time.deltaTime * 6f);
        Color c = glowing.color;
        c.a = heat;
        glowing.color = c;
        foreach (Light2D l in lights) l.intensity = brightness * heat;
    }

    // How bright it should be. The warning flickers and stays well under the real thing.
    private float Want(out bool burns) {
        burns = true;
        if (coolTime <= 0f) return 1f;
        float t = Mathf.Repeat(Time.time + offset, coolTime + warnTime + hotTime);
        burns = t >= coolTime + warnTime;
        if (burns) return 1f;
        return t < coolTime ? 0f : 0.28f + Mathf.PingPong((t - coolTime) * 5f, 1f) * 0.2f;
    }

    private void FixedUpdate() {
        Want(out bool burns);
        if (!burns) return;
        Collider2D c = Physics2D.OverlapBox((Vector2)transform.position + Vector2.up * size.y * 0.5f, size, 0f, playerLayers);
        if (c == null) return;
        PlayerHealth health = c.GetComponentInParent<PlayerHealth>();
        if (health == null || health.CurrentHP <= 0) return;

        if (health.CurrentStabilityState == PlayerHealth.StabilityState.Low) {
            if (GameManager.Instance == null || GameManager.Instance.HasSeenEvent(SeenEvent)) return;
            GameManager.Instance.RegisterEvent(SeenEvent);
            Toast.Show("You burn hotter than the iron", 3f, new Color(1f, 0.7f, 0.28f));
            return;
        }
        health.TakeDamage(damage, new Vector2(c.bounds.center.x, transform.position.y - 1f));
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = new Color(1f, 0.5f, 0.1f);
        Gizmos.DrawWireCube(transform.position + Vector3.up * size.y * 0.5f, size);
    }
}

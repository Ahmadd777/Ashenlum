using UnityEngine;

// Fire running along the floor from the hammer. Low enough to jump, and it never turns.
public class WardenShock : MonoBehaviour {
    [SerializeField] private float speed = 14f;
    [SerializeField] private Vector2 hitSize = new Vector2(1.1f, 1.4f);
    [SerializeField] private int damage = 18;
    [SerializeField] private float growTime = 0.12f;
    [SerializeField] private LayerMask playerLayers;

    private int dir;
    private float left, right, age;

    public void Run(int direction, float leftEdge, float rightEdge) {
        dir = direction;
        left = leftEdge;
        right = rightEdge;
        transform.localScale = new Vector3(0f, 0f, 1f);
    }

    private void Update() {
        if (dir == 0) return;
        age += Time.deltaTime;
        transform.position += Vector3.right * (dir * speed * Time.deltaTime);
        if (transform.position.x < left || transform.position.x > right) { Destroy(gameObject); return; }

        float k = Mathf.Clamp01(age / growTime);
        transform.localScale = new Vector3(dir * k, k * (1f + 0.15f * Mathf.Sin(age * 30f)), 1f);
        Collider2D hit = Physics2D.OverlapBox((Vector2)transform.position + Vector2.up * hitSize.y * 0.5f, hitSize, 0f, playerLayers);
        PlayerHealth player = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
        if (player != null) player.TakeDamage(damage, transform.position);
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.red;
        Gizmos.DrawWireCube((Vector2)transform.position + Vector2.up * hitSize.y * 0.5f, hitSize);
    }
}

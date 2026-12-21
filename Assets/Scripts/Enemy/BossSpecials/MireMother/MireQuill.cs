using UnityEngine;

// One feather from her wing. It hangs for a moment so the fan can be read, then goes.
public class MireQuill : MonoBehaviour {
    [SerializeField] private float hangTime = 0.3f;
    [SerializeField] private float hangSpeed = 3f;
    [SerializeField] private float speed = 21f;
    [SerializeField] private float radius = 0.28f;
    [SerializeField] private int damage = 15;
    [SerializeField] private float lifetime = 4f;
    [SerializeField] private LayerMask playerLayers;
    [SerializeField] private LayerMask groundLayers;

    private Vector2 direction = Vector2.right;
    private float age;

    public void Launch(Vector2 dir) {
        direction = dir.normalized;
        transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(direction.y, direction.x) * Mathf.Rad2Deg);
    }

    private void Update() {
        age += Time.deltaTime;
        float v = age < hangTime ? hangSpeed : speed;
        Vector2 from = transform.position, step = direction * (v * Time.deltaTime);

        RaycastHit2D hit = Physics2D.CircleCast(from, radius, direction, step.magnitude, playerLayers);
        PlayerHealth player = hit.collider != null ? hit.collider.GetComponentInParent<PlayerHealth>() : null;
        if (player != null) player.TakeDamage(damage, from);

        if (player != null || age > lifetime || Physics2D.Raycast(from, direction, step.magnitude + 0.4f, groundLayers)) {
            Destroy(gameObject);
            return;
        }
        transform.position = from + step;
    }
}

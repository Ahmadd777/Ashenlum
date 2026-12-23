using UnityEngine;

// Anything small that is thrown: feathers, quills, books, glass. It may wait in the air first, so a
// volley can be read before it comes, and it may stay stuck in the floor for a moment.
public class Shard : MonoBehaviour {
    [SerializeField] private int damage = 15;
    [SerializeField] private float radius = 0.35f;
    [SerializeField] private float gravity = 0f;
    [SerializeField] private float life = 5f;
    [SerializeField] private float spin = 0f;
    [SerializeField] private bool pointsAhead = true;
    [SerializeField] private float sticks = 0f;
    [SerializeField] private float safeFor = 0f;
    [SerializeField] private SoundId breaks = SoundId.None;
    [SerializeField] private LayerMask playerLayers;
    [SerializeField] private LayerMask groundLayers;

    private Vector2 velocity;
    private System.Func<Vector2> aim;
    private float wait, age, stuck;

    public void Launch(Vector2 v) {
        velocity = v;
        Point();
    }

    // Hangs where it is, then asks where to go at the last moment.
    public void LaunchAfter(float seconds, System.Func<Vector2> where) {
        wait = seconds;
        aim = where;
    }

    private void Point() {
        if (pointsAhead && velocity.sqrMagnitude > 0.01f) transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(velocity.y, velocity.x) * Mathf.Rad2Deg);
    }

    private void Update() {
        age += Time.deltaTime;
        if (stuck > 0f) {
            stuck -= Time.deltaTime;
            transform.localScale = Vector3.one * Mathf.Clamp01(stuck / 0.25f);
            if (stuck <= 0f) Destroy(gameObject);
            return;
        }
        if (age > life) { Destroy(gameObject); return; }

        if (aim != null) {
            transform.localScale = Vector3.one * Mathf.Clamp01(age / 0.2f);
            velocity = aim() * 0.001f;
            Point();
            if (age < wait) { transform.position += Vector3.up * (Mathf.Sin(age * 9f) * 0.4f * Time.deltaTime); return; }
            velocity *= 1000f;
            aim = null;
        }

        velocity += Vector2.down * (gravity * Time.deltaTime);
        Vector2 at = transform.position, step = velocity * Time.deltaTime;
        if (spin != 0f) transform.Rotate(0f, 0f, spin * Time.deltaTime);
        else Point();

        if (age > safeFor) {
            Collider2D hit = Physics2D.OverlapCircle(at, radius, playerLayers);
            PlayerHealth him = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
            if (him != null) { him.TakeDamage(damage, at); Break(); return; }
        }
        RaycastHit2D wall = Physics2D.Raycast(at, step.normalized, step.magnitude + 0.1f, groundLayers);
        if (wall && age > 0.08f) {
            if (sticks <= 0f) { Break(); return; }
            transform.position = wall.point;
            stuck = sticks;
            return;
        }
        transform.position = at + step;
    }

    private void Break() {
        if (breaks != SoundId.None) SoundManager.PlayFrom(breaks, transform.position);
        Destroy(gameObject);
    }
}

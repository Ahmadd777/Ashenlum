using UnityEngine;

// A light let out of her lantern. It wants the player; struck, it goes home instead, and home is
// her. That is the fight's one secret, and the first lesson in the Light Bolt it ends with.
public class MireWisp : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float driftSpeed = 4.6f;
    [SerializeField] private float turn = 1.6f;
    [SerializeField] private float returnSpeed = 24f;
    [SerializeField] private float radius = 0.5f;
    [SerializeField] private int damage = 15;
    [SerializeField] private float lifetime = 11f;
    [SerializeField] private LayerMask playerLayers;

    private MireMother mother;
    private Transform player;
    private Vector2 velocity;
    private bool returning;
    private float age;

    public static int Alive { get; private set; }

    private void OnEnable() => Alive++;
    private void OnDisable() => Alive--;

    public void Begin(MireMother owner, Transform target, Vector2 push) {
        mother = owner;
        player = target;
        velocity = push;
    }

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (returning) return false;
        returning = true;
        age = 0f;
        velocity = ((Vector2)transform.position - attackerPos).normalized * returnSpeed;
        return false;
    }

    private void Update() {
        age += Time.deltaTime;
        sprite.sprite = frames[Mathf.FloorToInt(age / 0.13f) % frames.Length];

        if (mother == null || player == null || age > lifetime) {
            GoOut();
            return;
        }

        if (returning ? GoHome() : Hunt()) {
            Destroy(gameObject);
            return;
        }
        transform.position += (Vector3)(velocity * Time.deltaTime) + Vector3.up * (Mathf.Sin(age * 5f) * 0.5f * Time.deltaTime);
    }

    private bool Hunt() {
        Vector2 at = transform.position;
        velocity = Vector2.Lerp(velocity, ((Vector2)player.position - at).normalized * driftSpeed, turn * Time.deltaTime);

        Collider2D hit = Physics2D.OverlapCircle(at, radius, playerLayers);
        PlayerHealth health = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
        if (health == null) return false;
        health.TakeDamage(damage, at);
        return true;
    }

    // Steers hard, so a blow in any direction still finds her. While she is under the bog it
    // circles above her until she comes up.
    private bool GoHome() {
        Vector2 to = mother.LanternPosition - (Vector2)transform.position;
        velocity = Vector2.Lerp(velocity, to.normalized * returnSpeed, Mathf.Clamp01(Time.deltaTime * (3f + age * 9f)));
        return to.magnitude < 1.4f && mother.LightComesHome();
    }

    // With nobody left to serve it rises and goes out.
    private void GoOut() {
        transform.position += Vector3.up * (3f * Time.deltaTime);
        transform.localScale -= Vector3.one * Time.deltaTime;
        if (transform.localScale.x <= 0.05f) Destroy(gameObject);
    }
}

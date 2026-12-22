using UnityEngine;

// A coal thrown in an arc. It lands exactly where it was sent and burns there for a while.
public class WardenEmber : MonoBehaviour {
    [SerializeField] private SpriteRenderer coal;
    [SerializeField] private SpriteRenderer fire;
    [SerializeField] private SpriteRenderer mark;
    [SerializeField] private float arc = 7f;
    [SerializeField] private float burnTime = 1.4f;
    [SerializeField] private float radius = 0.45f;
    [SerializeField] private int damage = 14;
    [SerializeField] private LayerMask playerLayers;

    private Vector2 from, to;
    private float flight, age;

    public void Launch(Vector2 target, float time) {
        from = transform.position;
        to = target;
        flight = time;
        fire.enabled = false;
        mark.transform.SetParent(null, true);
        mark.transform.position = to + Vector2.up * 0.08f;
    }

    private void OnDestroy() {
        if (mark != null) Destroy(mark.gameObject);
    }

    private void Update() {
        if (flight <= 0f) return;
        age += Time.deltaTime;
        float k = age / flight;
        Vector2 centre;
        if (k < 1f) {
            centre = Vector2.Lerp(from, to, k) + Vector2.up * (4f * arc * k * (1f - k));
            coal.transform.Rotate(0f, 0f, 400f * Time.deltaTime);
            Color c = mark.color;
            c.a = k * 0.7f;
            mark.color = c;
        }
        else {
            if (coal.enabled) {
                coal.enabled = mark.enabled = false;
                fire.enabled = true;
            }
            float burnt = (age - flight) / burnTime;
            if (burnt >= 1f) { Destroy(gameObject); return; }
            // Dies down before it goes, so its end can be read as well.
            fire.transform.localScale = new Vector3(0.75f, (1f - burnt * burnt) * (0.8f + 0.12f * Mathf.Sin(age * 26f)), 1f);
            centre = to + Vector2.up * radius;
            if (burnt > 0.85f) { transform.position = to; return; }
        }
        transform.position = k < 1f ? centre : to;
        Collider2D hit = Physics2D.OverlapCircle(centre, radius, playerLayers);
        PlayerHealth player = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
        if (player != null) player.TakeDamage(damage, centre);
    }
}

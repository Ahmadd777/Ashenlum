using System.Collections;
using UnityEngine;

// What the spitter spits. Where it falls thorns stand up for a moment. A blow sends it home.
public class SpatSeed : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private EnemyHitbox thorns;
    [SerializeField] private Sprite[] grows;
    [SerializeField] private int damage = 10, homeDamage = 9;
    [SerializeField] private float radius = 0.35f, stands = 1.7f, homeSpeed = 24f;
    [SerializeField] private LayerMask playerLayers, enemyLayers, groundLayers;

    private Vector2 velocity;
    private float pull, age;
    private Transform from;
    private bool back, down;

    public void Launch(Vector2 v, float gravity, Transform who) {
        velocity = v;
        pull = gravity;
        from = who;
        thorns.gameObject.SetActive(false);
    }

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (down || back) return false;
        back = true;
        pull = 0f;
        age = 0f;
        Vector2 way = from != null ? (Vector2)(from.position + Vector3.up * 0.8f - transform.position) : (Vector2)transform.position - attackerPos;
        velocity = way.normalized * homeSpeed;
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        return true;
    }

    public bool TakeBurn(int amount, Vector2 attackerPos) => TakeDamage(amount, attackerPos);

    private void Update() {
        if (down) return;
        age += Time.deltaTime;
        if (age > 4f) { Destroy(gameObject); return; }
        velocity += Vector2.down * (pull * Time.deltaTime);
        Vector2 at = transform.position, step = velocity * Time.deltaTime;
        Collider2D hit = Physics2D.OverlapCircle(at, radius, back ? enemyLayers : playerLayers);
        if (hit != null && back && hit.transform.root != transform.root) {
            EnemyHealth foe = hit.GetComponentInParent<EnemyHealth>();
            if (foe != null) { foe.TakeDamage(homeDamage, at); Destroy(gameObject); return; }
        }
        if (hit != null && !back) {
            PlayerHealth him = hit.GetComponentInParent<PlayerHealth>();
            if (him != null) { him.TakeDamage(damage, at); Destroy(gameObject); return; }
        }
        // Going up it passes through whatever it could be stood on.
        RaycastHit2D floor = velocity.y < 0f ? Physics2D.Raycast(at, step.normalized, step.magnitude + 0.1f, groundLayers) : default;
        if (floor && !back) { transform.position = floor.point; StartCoroutine(Stand()); return; }
        transform.position = at + step;
    }

    private IEnumerator Stand() {
        down = true;
        look.sortingOrder = 0;
        float still = transform.position.y - Sleeper.RiseAt(transform.position.x);
        for (float t = 0f; t < stands; t += Time.deltaTime) {
            float k = Mathf.Min(t / 0.3f, (stands - t) / 0.25f);
            look.sprite = grows[Mathf.Clamp((int)(k * grows.Length), 0, grows.Length - 1)];
            thorns.gameObject.SetActive(k > 0.9f);
            Vector3 p = transform.position;
            p.y = still + Mathf.Round(Sleeper.RiseAt(p.x) * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;
            transform.position = p;
            yield return null;
        }
        Destroy(gameObject);
    }
}

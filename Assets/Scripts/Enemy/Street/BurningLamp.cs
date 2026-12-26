using System.Collections;
using UnityEngine;

// What she spits. It breaks on the water or on a roof and burns there for a while, and it goes up and down with the water. A blow sends it back.
public class BurningLamp : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private EnemyHitbox fire;
    [SerializeField] private Sprite[] burns;
    [SerializeField] private int damage = 12, homeDamage = 8;
    [SerializeField] private float radius = 0.5f, burnsFor = 2.4f, homeSpeed = 26f;
    [SerializeField] private LayerMask playerLayers, enemyLayers, groundLayers;

    private Vector2 velocity;
    private float pull, age, street;
    private Transform from;
    private bool back, down;

    public void Launch(Vector2 v, float gravity, Transform who, float floor) {
        velocity = v;
        pull = gravity;
        from = who;
        street = floor;
        fire.gameObject.SetActive(false);
    }

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (down || back) return false;
        back = true;
        pull = age = 0f;
        Vector2 way = from != null ? (Vector2)(from.position + Vector3.up * 1.6f - transform.position) : (Vector2)transform.position - attackerPos;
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
        // Quarter turns: a dot stays a dot.
        look.transform.localRotation = Quaternion.Euler(0f, 0f, -90f * Mathf.Sign(velocity.x) * (int)(age / 0.09f));
        Vector2 at = transform.position, step = velocity * Time.deltaTime;
        Collider2D hit = Physics2D.OverlapCircle(at, radius, back ? enemyLayers : playerLayers);
        if (hit != null && back && !hit.transform.IsChildOf(transform)) {
            var she = hit.GetComponentInParent<MireMotherHealth>();
            if (she != null) { she.TakeDamage(homeDamage, at); Splash.At(at.x, at.y, 0.6f); Destroy(gameObject); return; }
        }
        if (hit != null && !back) {
            PlayerHealth him = hit.GetComponentInParent<PlayerHealth>();
            if (him != null && him.TakeDamage(damage, at)) { Destroy(gameObject); return; }
        }
        if (!back && velocity.y < 0f) {
            if (at.y + step.y <= Mathf.Max(Tide.Level, street)) { StartCoroutine(Burn(true)); return; }
            // Going up it passes through whatever it could be stood on.
            RaycastHit2D roof = Physics2D.Raycast(at, step.normalized, step.magnitude + 0.1f, groundLayers);
            if (roof) { transform.position = roof.point; StartCoroutine(Burn(false)); return; }
        }
        transform.position = at + step;
    }

    private IEnumerator Burn(bool floats) {
        down = true;
        look.transform.localRotation = Quaternion.identity;
        look.sortingOrder = 43;
        SoundManager.PlayFrom(SoundId.GlassBreak, transform.position);
        for (float t = 0f; t < burnsFor; t += Time.deltaTime) {
            int size = t < 0.12f || t > burnsFor - 0.35f ? 0 : 1 + (int)(t / 0.1f) % 2;
            look.sprite = burns[size];
            fire.gameObject.SetActive(size > 0 && t < burnsFor - 0.4f);
            if (floats) transform.position = new Vector3(transform.position.x, Mathf.Max(Tide.Level - 0.1f, street), 0f);
            yield return null;
        }
        Destroy(gameObject);
    }
}

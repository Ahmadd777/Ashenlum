using System.Collections;
using UnityEngine;

// A coal out of the rooster's chest. It lies where it falls and burns for a bar. A blow puts it out, in the air or on the floor.
public class Ember : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private EnemyHitbox fire;
    [SerializeField] private Sprite[] burns;
    [SerializeField] private int damage = 12, burnsFor = 4;
    [SerializeField] private float radius = 0.45f;
    [SerializeField] private LayerMask playerLayers;

    private Vector2 velocity;
    private float pull, age, floor;
    private bool down;

    public void Launch(Vector2 v, float gravity, float ground) {
        velocity = v;
        pull = gravity;
        floor = ground;
        fire.gameObject.SetActive(false);
    }

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        IceBits.At(transform.position, 9, 0.4f, 9f, IceBits.Hot);
        SoundManager.PlayFrom(SoundId.Ignite, transform.position);
        Destroy(gameObject);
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
        Vector2 at = transform.position;
        Collider2D hit = Physics2D.OverlapCircle(at, radius, playerLayers);
        if (hit != null) {
            var him = hit.GetComponentInParent<PlayerHealth>();
            if (him != null && him.TakeDamage(damage, at)) { Destroy(gameObject); return; }
        }
        at += velocity * Time.deltaTime;
        if (velocity.y < 0f && at.y <= floor + 0.4f) { transform.position = new Vector3(at.x, floor, 0f); StartCoroutine(Burn()); return; }
        transform.position = at;
    }

    private IEnumerator Burn() {
        down = true;
        look.transform.localRotation = Quaternion.identity;
        SoundManager.PlayFrom(SoundId.Ignite, transform.position);
        fire.gameObject.SetActive(true);
        for (float t = 0f, whole = burnsFor * Beat.Seconds; t < whole; t += Time.deltaTime) {
            look.sprite = burns[(int)(t / 0.1f) % burns.Length];
            // It hurts as long as it burns, and it dies down before it is gone.
            bool dying = t > whole - 0.35f;
            look.enabled = !dying || (int)(t / 0.06f) % 2 == 0;
            fire.gameObject.SetActive(!dying);
            yield return null;
        }
        Destroy(gameObject);
    }
}

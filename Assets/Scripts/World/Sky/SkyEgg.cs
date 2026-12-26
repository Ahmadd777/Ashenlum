using System.Collections;
using UnityEngine;

// An egg with nothing good in it. A mark shows where it comes down.
public class SkyEgg : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer look, mark;
    [SerializeField] private EnemyHitbox splash;
    [SerializeField] private Sprite[] breaks;
    [SerializeField] private int damage = 11, homeDamage = 7;
    [SerializeField] private float radius = 0.4f, homeSpeed = 25f;
    [SerializeField] private LayerMask playerLayers;

    private Vector2 velocity;
    private float pull, age, floor;
    private EnemyHealth from;
    private bool back, down;

    public void Launch(Vector2 v, float gravity, EnemyHealth who, float ground, bool marks, float lands) {
        velocity = v;
        pull = gravity;
        from = who;
        floor = ground;
        splash.gameObject.SetActive(false);
        mark.enabled = marks;
        mark.transform.SetParent(null);
        mark.transform.position = new Vector3(lands, ground, 0f);
    }

    private void OnDestroy() { if (mark != null) Destroy(mark.gameObject); }

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (down || back || from == null) return false;
        back = true;
        age = 0f;
        mark.enabled = false;
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        PixelSpark.Show(transform.position, attackerPos.x < transform.position.x, false);
        return true;
    }

    public bool TakeBurn(int amount, Vector2 attackerPos) => TakeDamage(amount, attackerPos);

    private void Update() {
        if (down) return;
        age += Time.deltaTime;
        if (age > 4f) { Destroy(gameObject); return; }
        Vector2 at = transform.position;
        if (back) {
            if (from == null || !from.isActiveAndEnabled) { Destroy(gameObject); return; }
            Vector2 to = (Vector2)from.transform.position + Vector2.up * 1.4f - at;
            if (to.magnitude < 0.9f) { from.TakeDamage(homeDamage, at); StartCoroutine(Break()); return; }
            velocity = to.normalized * homeSpeed;
        } else {
            velocity += Vector2.down * (pull * Time.deltaTime);
            Collider2D hit = Physics2D.OverlapCircle(at, radius, playerLayers);
            PlayerHealth him = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
            if (him != null && him.TakeDamage(damage, at)) { StartCoroutine(Break()); return; }
            // It blinks faster the nearer it is.
            if (mark.enabled) mark.color = new Color(1f, 1f, 1f, Mathf.Repeat(age * (3f + age * 5f), 1f) < 0.6f ? 1f : 0.25f);
        }
        // Quarter turns: a dot stays a dot.
        look.transform.localRotation = Quaternion.Euler(0f, 0f, -90f * Mathf.Sign(velocity.x) * (int)(age / 0.11f));
        at += velocity * Time.deltaTime;
        transform.position = at;
        if (!back && velocity.y < 0f && at.y <= floor + 0.3f) { transform.position = new Vector3(at.x, floor, 0f); splash.gameObject.SetActive(true); StartCoroutine(Break()); }
    }

    private IEnumerator Break() {
        down = true;
        mark.enabled = false;
        look.transform.localRotation = Quaternion.identity;
        SoundManager.PlayFrom(SoundId.GlassBreak, transform.position);
        for (int i = 0; i < breaks.Length; i++) {
            look.sprite = breaks[i];
            yield return new WaitForSeconds(0.08f);
            splash.gameObject.SetActive(false);
        }
        Destroy(gameObject);
    }
}

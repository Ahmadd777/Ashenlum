using System.Collections;
using UnityEngine;

// A piece of a tower in the wind, or falling past the nest. One blow and it is dust.
public class GaleStone : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer look, mark;
    [SerializeField] private Sprite[] shapes;
    [SerializeField] private EnemyHitbox hit;

    private Vector2 speed;
    private float age, floor = -9999f, waits;
    private int turns;

    private void Awake() {
        look.sprite = shapes[Random.Range(0, shapes.Length)];
        turns = Random.value < 0.5f ? 1 : -1;
        mark.enabled = false;
    }

    public void Fly(Vector2 v) => speed = v;

    public void Drop(float ground, float warns) {
        floor = ground;
        waits = warns;
        mark.enabled = true;
        mark.transform.SetParent(null);
        mark.transform.position = new Vector3(transform.position.x, ground, 0f);
        hit.gameObject.SetActive(false);
    }

    private void Update() {
        age += Time.deltaTime;
        if (age > 6f) { Destroy(gameObject); return; }
        look.transform.localRotation = Quaternion.Euler(0f, 0f, 90f * turns * (int)(age / 0.14f));
        if (floor > -9000f) {
            mark.enabled = Mathf.Repeat(age * (3f + age * 5f), 1f) < 0.65f;
            if (age < waits) return;
            hit.gameObject.SetActive(true);
            speed += Vector2.down * (55f * Time.deltaTime);
        }
        transform.position += (Vector3)speed * Time.deltaTime;
        if (transform.position.y < floor + 0.5f) Gone();
    }

    private void Gone() {
        PixelSpark.Show(transform.position, true, true);
        SoundManager.PlayFrom(SoundId.Break, transform.position);
        Destroy(gameObject);
    }

    public bool TakeDamage(int amount, Vector2 attackerPos) { Gone(); return true; }
    public bool TakeBurn(int amount, Vector2 attackerPos) => TakeDamage(amount, attackerPos);

    private void OnDestroy() { if (mark != null) Destroy(mark.gameObject); }
}

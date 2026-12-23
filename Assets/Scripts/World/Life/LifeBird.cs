using UnityEngine;

// A small bird on the ground. It pecks, hops, and is gone the moment somebody comes near.
[RequireComponent(typeof(SpriteRenderer))]
public class LifeBird : MonoBehaviour {
    [SerializeField] private Sprite[] frames; // sitting, wings up, wings down
    [SerializeField] private float fright = 4.5f;

    private SpriteRenderer sprite;
    private Vector2 velocity;
    private float nextHop, hopAt = -1f, leaveAt = -1f, flown, ground;
    private bool flying;

    private void Awake() {
        sprite = GetComponent<SpriteRenderer>();
        ground = transform.position.y;
        nextHop = Time.time + Random.Range(0.5f, 3f);
    }

    private void Update() {
        if (flying) { Fly(); return; }
        if (!sprite.isVisible) return;

        Vector2 away = (Vector2)transform.position - LifeSense.Position;
        // Not all in the same frame: a flock is startled one by one.
        if (leaveAt < 0f && (away.magnitude < fright || LifeSense.CutHere(transform.position))) leaveAt = Time.time + Random.Range(0f, 0.22f);
        if (leaveAt >= 0f && Time.time >= leaveAt) {
            flying = true;
            float side = away.x >= 0f ? 1f : -1f;
            velocity = new Vector2(side * Random.Range(4f, 8f), Random.Range(6f, 9f));
            sprite.flipX = side < 0f;
            SoundManager.PlayFrom(SoundId.Paper, transform.position);
            return;
        }

        if (Time.time > nextHop) {
            hopAt = Time.time;
            nextHop = Time.time + Random.Range(0.8f, 3.5f);
            if (Random.value < 0.4f) sprite.flipX = !sprite.flipX;
        }
        float t = (Time.time - hopAt) / 0.22f;
        float up = hopAt > 0f && t < 1f ? Mathf.Sin(t * Mathf.PI) * 0.22f : 0f;
        transform.position = new Vector3(transform.position.x, ground + up, transform.position.z);
    }

    private void Fly() {
        flown += Time.deltaTime;
        velocity += new Vector2(Mathf.Sign(velocity.x) * 7f, 2.5f) * Time.deltaTime;
        transform.position += (Vector3)(velocity * Time.deltaTime);
        sprite.sprite = frames[1 + (int)(flown * 14f) % 2];
        sprite.color = new Color(sprite.color.r, sprite.color.g, sprite.color.b, Mathf.Clamp01(2.6f - flown));
        if (flown > 2.6f) Destroy(gameObject);
    }
}

using UnityEngine;

// One of her weights. It flies in an arc onto a pan and makes it heavier. A blow knocks it off, and if it flies at her it hurts her.
public class IronWeight : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private float arc = 6f;
    [SerializeField] private float radius = 0.6f;
    [SerializeField] private int damage = 12;
    [SerializeField] private float stays = 9f;
    [SerializeField] private Vector2 knocked = new(22f, 10f);
    [SerializeField] private float gravity = 40f;
    [SerializeField] private LayerMask playerLayers = 1 << 7;

    private enum State { Flies, Lies, Knocked }
    private State state;
    private Scales scales;
    private Weigher boss;
    private Vector2 from, speed;
    private float along, flight, age, loudness = 1f;
    private bool given;

    // The pan it makes heavier, or none.
    public int Side { get; private set; } = -1;
    private int aim;

    // along: how far from the middle of that pan it comes down.
    public void Launch(Scales on, Weigher by, int side, float along, float time) {
        scales = on;
        boss = by;
        aim = side;
        this.along = along;
        flight = time;
        from = transform.position;
    }

    // One she takes off herself at the end. It hurts nobody, nobody knocks it away, and it stays.
    public void Give(Scales on, int side, float along, float time, float loud) {
        Launch(on, null, side, along, time);
        given = true;
        loudness = loud;
        foreach (Collider2D c in GetComponentsInChildren<Collider2D>()) c.enabled = false;
    }

    private Vector2 Place => new(scales.Centre(aim) + along, scales.Top(aim));

    private void Update() {
        if (scales == null) return;
        age += Time.deltaTime;
        switch (state) {
            case State.Flies:
                float k = age / flight;
                if (k >= 1f) { Settle(); return; }
                transform.position = Vector2.Lerp(from, Place, k) + Vector2.up * (4f * arc * k * (1f - k));
                transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Floor(k * 8f) * 45f);
                if (!given) Hurt();
                break;
            case State.Lies:
                transform.position = Place;
                if (!given && age > stays) Go(new Vector2(Mathf.Sign(along) * 7f, 6f));
                break;
            default:
                speed.y -= gravity * Time.deltaTime;
                transform.position += (Vector3)(speed * Time.deltaTime);
                transform.Rotate(0f, 0f, -Mathf.Sign(speed.x) * 500f * Time.deltaTime);
                if (boss != null && boss.StruckBy(transform.position)) { Destroy(gameObject); return; }
                if (age > 2.5f) Destroy(gameObject);
                break;
        }
    }

    private void Settle() {
        state = State.Lies;
        age = 0f;
        Side = aim;
        scales.Add(this);
        transform.rotation = Quaternion.identity;
        transform.position = Place;
        SoundManager.PlayFrom(given ? SoundId.IronLand : SoundId.Clang, transform.position, loudness);
    }

    private void Hurt() {
        Collider2D hit = Physics2D.OverlapCircle((Vector2)transform.position + Vector2.up * 0.4f, radius, playerLayers);
        PlayerHealth player = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
        if (player != null) player.TakeDamage(damage, transform.position);
    }

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (given || state == State.Knocked) return false;
        Go(new Vector2(transform.position.x >= attackerPos.x ? knocked.x : -knocked.x, knocked.y));
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        return true;
    }

    private void Go(Vector2 with) {
        if (Side >= 0) scales.Remove(this);
        Side = -1;
        state = State.Knocked;
        age = 0f;
        speed = with;
    }

    private void OnDestroy() { if (scales != null) scales.Remove(this); }
}

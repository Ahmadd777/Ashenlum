using System;
using UnityEngine;

// Lifts slowly and falls on four. Under it is no place to be; on top of it is a lift.
[RequireComponent(typeof(Rigidbody2D))]
public class Hammer : MonoBehaviour, ICarries {
    [SerializeField] private float lift = 9f;
    [Tooltip("The blow it falls on: 0 is one, 3 is four")] [SerializeField] private int falls = 3;
    [SerializeField] private float drop = 0.14f;
    [SerializeField] private Vector2 size = new(4.6f, 3f);
    [SerializeField] private int damage = 20;
    [SerializeField] private LayerMask playerLayers;
    [Tooltip("Glows under it before it falls")] [SerializeField] private SpriteRenderer plate;
    [SerializeField] private SpriteRenderer picture;
    [Tooltip("Hangs under the roof until somebody wakes it")] [SerializeField] private bool sleeps;

    public Vector2 Velocity { get; private set; }
    // How high whatever lies under it is, asked when it begins to fall; and told when it has fallen, on the floor or on that.
    public Func<Hammer, float> Under;
    public event Action<Hammer, bool> Fell;
    public void Wake(bool on) => sleeps = !on;
    public bool Sleeps => sleeps;
    // The plate under it is lit.
    public bool Warns => plate != null && plate.enabled;

    private Rigidbody2D rb;
    private float low, rests;
    private bool down = true, runs;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        low = rb.position.y;
        if (sleeps) transform.position = rb.position = new Vector2(rb.position.x, low + lift);
    }

    // Since its own blow, in blows: 0 it falls, then it lies for one, then it goes up for two and waits.
    private float Round => Mathf.Repeat(Beat.Now - falls, 4f);

    private void FixedUpdate() {
        float r = Round, f;
        // It falls asleep and wakes up only while it hangs there.
        if (r > 2.85f) runs = !sleeps;
        bool drops = runs && r * Beat.Seconds < drop;
        if (drops && down) rests = Under != null ? Under(this) : 0f;
        if (!runs) f = 1f;
        else if (drops) f = 1f - Mathf.Pow(r * Beat.Seconds / drop, 2f);
        else f = Mathf.SmoothStep(0f, 1f, (r - 1f) / 1.8f);
        Vector2 to = new(rb.position.x, Mathf.Lerp(low + rests, low + lift, f));
        Velocity = (to - rb.position) / Time.fixedDeltaTime;
        if (drops) Crush(to);
        else if (!down && runs) {
            down = true;
            Fell?.Invoke(this, rests > 0f);
            SoundManager.PlayFrom(SoundId.HammerFalls, transform.position);
            if (CameraShakeManager.Instance != null && picture.isVisible) CameraShakeManager.Instance.Shake(0.8f, 0.12f, 2.4f);
        }
        if (drops) down = false;
        rb.MovePosition(to);
        // A person needs most of a second to see it.
        if (plate != null) plate.enabled = runs && r > 2.9f;
    }

    private void Crush(Vector2 to) {
        float from = rb.position.y, high = from - to.y + 0.3f;
        Collider2D hit = Physics2D.OverlapBox(new Vector2(to.x, to.y - size.y / 2f + high / 2f - 0.2f), new Vector2(size.x - 0.3f, high), 0f, playerLayers);
        if (hit == null || hit.bounds.center.y > from) return;
        var health = hit.GetComponentInParent<PlayerHealth>();
        var hero = hit.GetComponentInParent<Rigidbody2D>();
        if (health == null || hero == null) return;
        // Out to the nearer side, or he would be inside it.
        float side = hero.position.x < to.x ? -1f : 1f;
        hero.position = new Vector2(to.x + side * (size.x / 2f + 0.6f), hero.position.y);
        health.TakeDamage(damage, to);
    }
}

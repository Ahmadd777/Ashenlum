using UnityEngine;

// Wind across a room, in breaths. It pushes; it never throws. A player near death is lighter in the
// hand of everything else here, but the wind finds less of him to hold.
public class GustZone : MonoBehaviour {
    [SerializeField] private Vector2 size = new Vector2(20f, 8f);
    [SerializeField] private float push = 160f;
    [SerializeField] private float blowTime = 1.6f;
    [SerializeField] private float restTime = 2.2f;
    [SerializeField] private float offset;
    [SerializeField, Range(0f, 1f)] private float nearDeath = 0.4f;
    [SerializeField] private ParticleSystem wind;

    private Rigidbody2D body;
    private PlayerHealth health;
    private PlayerState state;
    private bool blowing;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        body = p.GetComponentInParent<Rigidbody2D>();
        health = p.GetComponentInParent<PlayerHealth>();
        state = p.GetComponentInParent<PlayerState>();
    }

    private void FixedUpdate() {
        float clock = (Time.time + offset) % (blowTime + restTime);
        bool now = clock < blowTime;
        // The streaks come half a second before the push: that is the warning.
        ParticleSystem.EmissionModule e = wind.emission;
        e.enabled = now || clock > blowTime + restTime - 0.5f;
        if (body == null) return;
        Vector2 d = body.position - (Vector2)transform.position;
        bool inside = Mathf.Abs(d.x) < size.x * 0.5f && Mathf.Abs(d.y) < size.y * 0.5f;
        if (now && !blowing && inside) SoundManager.Play(SoundId.Gust);
        blowing = now;
        if (!now || !inside || state.IsDashing) return;
        float rise = Mathf.Clamp01(clock / 0.3f) * Mathf.Clamp01((blowTime - clock) / 0.3f);
        body.AddForce(new Vector2(push * rise * Mathf.Lerp(nearDeath, 1f, (float)health.CurrentHP / health.MaxHP), 0f));
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.cyan;
        Gizmos.DrawWireCube(transform.position, size);
    }
}

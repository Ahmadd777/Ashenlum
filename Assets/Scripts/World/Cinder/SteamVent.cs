using UnityEngine;

// Steam under pressure. It carries the player up its column and lets go at the top with speed to spare.
public class SteamVent : MonoBehaviour {
    [Header("Wakes when these burn")]
    [SerializeField] private string igniters;

    [Header("Column, up from here")]
    [SerializeField] private Vector2 size = new Vector2(3f, 14f);
    [SerializeField] private float speed = 26f;
    [SerializeField] private float gather = 160f;
    [SerializeField] private LayerMask playerLayers;

    [Header("Breath. No rest means it never stops")]
    [SerializeField] private float blowTime = 2f;
    [SerializeField] private float restTime;

    [SerializeField] private ParticleSystem steam;

    private bool awake, blowing;

    private void OnEnable() => Igniter.Lit += Check;
    private void OnDisable() => Igniter.Lit -= Check;

    private void Start() {
        Blow(false);
        Check();
    }

    private void Check() => awake = Igniter.AllLit(igniters);

    private void FixedUpdate() {
        bool now = awake && (restTime <= 0f || Time.time % (blowTime + restTime) < blowTime);
        if (now != blowing) Blow(now);
        if (!blowing) return;

        Collider2D c = Physics2D.OverlapBox((Vector2)transform.position + Vector2.up * size.y * 0.5f, size, 0f, playerLayers);
        if (c == null || c.attachedRigidbody == null) return;
        // Only ever adds: somebody already going faster is not slowed down.
        Vector2 v = c.attachedRigidbody.linearVelocity;
        if (v.y < speed) c.attachedRigidbody.linearVelocity = new Vector2(v.x, Mathf.MoveTowards(v.y, speed, gather * Time.fixedDeltaTime));
    }

    private void Blow(bool on) {
        blowing = on;
        if (on) SoundManager.PlayFrom(SoundId.Steam, transform.position);
        ParticleSystem.EmissionModule e = steam.emission;
        e.enabled = on;
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.white;
        Gizmos.DrawWireCube(transform.position + Vector3.up * size.y * 0.5f, size);
    }
}

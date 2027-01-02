using System.Collections.Generic;
using UnityEngine;
using static PlayerHealth;

// Ember Form: the first piece of "the closer you are to death, the stronger you get" that
// changes what the player can DO, not only how hard he hits.
//
// Below 33% light the dash turns into a Flare Dash: it burns every enemy it passes through,
// once each, and bursts around him at the end if it touched anything. The dash itself
// (speed, length, charges) is still PlayerMovement's; this only listens to it.
//
// PlayerMovement adds this component at runtime if the prefab does not have it, so it
// works without a prefab change. Add it in the Inspector to tune the numbers.
[DisallowMultipleComponent]
public class EmberForm : MonoBehaviour {
    [Header("Flare Dash (low light only)")]
    [SerializeField] private int flareDamage = 4;
    // Added around the player's collider while he flares, so a near miss still burns.
    [SerializeField] private Vector2 flarePadding = new Vector2(0.4f, 0.2f);

    [Header("End burst (only if the dash hit something)")]
    [SerializeField] private int burstDamage = 3;
    [SerializeField] private float burstRadius = 1.6f;

    [Header("Kindled and below: faster dash refill")]
    // Refill speed multiplier at 66% light and below. 1.5 = a charge comes back in two thirds the time.
    [SerializeField] private float kindledDashRefillRate = 1.5f;

    [Header("Ember: burning ground (low light only)")]
    [SerializeField] private int burnDamage = 1;
    [SerializeField] private float burnTickInterval = 0.35f;
    [SerializeField] private float burnLifetime = 1.5f;
    [SerializeField] private Vector2 burnSize = new Vector2(2f, 0.8f);
    // How far below the swing the floor may be and still catch fire.
    [SerializeField] private float burnReach = 2.5f;
    // Swinging fast must not carpet the room: oldest fire goes out first.
    [SerializeField] private int maxBurningPatches = 3;
    [SerializeField] private float burnGlowIntensity = 2.5f;

    [Header("Look")]
    [SerializeField] private Color flareTint = new Color(1f, 0.55f, 0.2f);
    [SerializeField] private float flareGlowIntensity = 8f;

    private readonly Queue<BurningGround> patches = new();

    private PlayerMovement movement;
    private PlayerHealth health;
    private PlayerCombat combat;
    private PlayerState state;
    private Collider2D body;

    // One burn per enemy per dash, however many frames it overlaps him.
    private readonly HashSet<IDamageable> burned = new();
    private readonly HashSet<IDamageable> burstHit = new();
    private readonly List<Collider2D> hits = new();

    private bool flaring;

    public bool IsFlaring => flaring;

    // Read by PlayerMovement every frame, so it follows healing and damage with no events.
    public float DashRefillRate =>
        health != null && health.CurrentStabilityState != StabilityState.High ? kindledDashRefillRate : 1f;
    public Color FlareTint => flareTint;
    public float FlareGlowIntensity => flareGlowIntensity;

    private void Awake() {
        movement = GetComponent<PlayerMovement>();
        health = GetComponentInParent<PlayerHealth>();
        combat = GetComponentInParent<PlayerCombat>();
        state = GetComponentInParent<PlayerState>();
        body = GetComponent<Collider2D>();
        if (body == null) body = GetComponentInChildren<Collider2D>();
    }

    private void OnEnable() {
        if (combat != null) combat.Swung += OnSwung;
        if (movement == null) return;
        movement.DashStarted += OnDashStarted;
        movement.DashEnded += OnDashEnded;
    }

    // A disabled player (death, scene change) must not keep the flare on.
    private void OnDisable() {
        if (combat != null) combat.Swung -= OnSwung;
        if (movement != null) {
            movement.DashStarted -= OnDashStarted;
            movement.DashEnded -= OnDashEnded;
        }
        flaring = false;
    }

    // Ember tier: every swing sets the floor under it alight, hit or miss.
    private void OnSwung(Vector2 swingCentre) {
        if (health == null || health.CurrentStabilityState != StabilityState.Low) return;

        RaycastHit2D floor = Physics2D.Raycast(swingCentre, Vector2.down, burnReach, combat.GroundLayer);
        // Inside something means a wall or a gate, and fire does not lie in the air before it.
        if (floor.collider == null || floor.distance < 0.05f) return;

        while (patches.Count > 0 && (patches.Peek() == null || patches.Count >= maxBurningPatches)) {
            BurningGround old = patches.Dequeue();
            if (old != null) Destroy(old.gameObject);
        }

        patches.Enqueue(BurningGround.Spawn(floor.point, burnSize, burnDamage, burnTickInterval,
                                            burnLifetime, combat.HitFilter, flareTint, burnGlowIntensity));
    }

    private void OnDashStarted(Vector2 direction) {
        if (health == null || combat == null || body == null) return;
        if (health.CurrentStabilityState != StabilityState.Low) return;

        flaring = true;
        SoundManager.Play(SoundId.FlareDash);
        burned.Clear();
    }

    private void Update() {
        if (!flaring) return;

        // A dash cut short (hit, respawn, cutscene) never sends DashEnded; end the flare anyway.
        if (state != null && !state.IsDashing) {
            OnDashEnded();
            return;
        }

        Sweep();
    }

    private void OnDashEnded() {
        if (!flaring) return;

        Sweep();
        if (burned.Count > 0) Burst();

        flaring = false;
    }

    private void Sweep() {
        Bounds b = body.bounds;
        Vector2 size = (Vector2)b.size + flarePadding * 2f;

        hits.Clear();
        Physics2D.OverlapBox(b.center, size, 0f, combat.HitFilter, hits);

        foreach (Collider2D c in hits) {
            if (c.transform.root == transform.root) continue;

            IDamageable target = c.GetComponentInParent<IDamageable>();
            if (target == null || !burned.Add(target)) continue;

            bool destroyed = target.TakeBurn(flareDamage, transform.position);
            SoundManager.Play(destroyed ? SoundId.Kill : SoundId.HitDealt);
        }
    }

    private void Burst() {
        burstHit.Clear();
        hits.Clear();
        Physics2D.OverlapCircle(transform.position, burstRadius, combat.HitFilter, hits);

        foreach (Collider2D c in hits) {
            if (c.transform.root == transform.root) continue;

            IDamageable target = c.GetComponentInParent<IDamageable>();
            if (target == null || !burstHit.Add(target)) continue;

            target.TakeBurn(burstDamage, transform.position);
        }
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = flareTint;
        Gizmos.DrawWireSphere(transform.position, burstRadius);
    }
}

using UnityEngine;
using static PlayerHealth;

// Down and dash in the air: he falls like a star. The floor answers with a ring of light, wider and
// harder the closer he is to death, and a cracked floor does not stop him at all.
// PlayerMovement adds this at runtime, like EmberForm; put it on the prefab to tune the numbers.
[DisallowMultipleComponent]
public class LightDive : MonoBehaviour {
    [SerializeField] private float speed = 48f;
    [SerializeField] private float cooldown = 0.35f;
    // Lower than this and there is no room for it to be anything but a stumble.
    [SerializeField] private float leastHeight = 1.2f;
    [SerializeField] private float longest = 2.5f;

    [Header("Landing, by stability: steady, kindled, ember")]
    [SerializeField] private Vector3 radius = new Vector3(2.5f, 3.5f, 5f);
    [SerializeField] private Vector3 damage = new Vector3(3f, 5f, 9f);
    // Striking an enemy throws him back up, ready to dive again.
    [SerializeField] private float bounce = 26f;
    [SerializeField] private Color light = new Color(0.86f, 0.72f, 1f);

    private PlayerMovement movement;
    private PlayerCombat combat;
    private PlayerHealth health;
    private PlayerState state;
    private Rigidbody2D rb;
    private Collider2D body;
    private readonly System.Collections.Generic.HashSet<IDamageable> hit = new();
    private readonly Collider2D[] below = new Collider2D[8];
    private float startedAt, readyAt;
    private Vector2 from;

    public bool Diving { get; private set; }

    private void Awake() {
        movement = GetComponent<PlayerMovement>();
        combat = GetComponentInParent<PlayerCombat>();
        health = GetComponentInParent<PlayerHealth>();
        state = GetComponentInParent<PlayerState>();
        rb = GetComponentInParent<Rigidbody2D>();
        body = GetComponent<Collider2D>();
        if (body == null) body = GetComponentInChildren<Collider2D>();
    }

    private void OnDisable() => Diving = false;

    // True when the press was a dive, so PlayerMovement does not also dash with it.
    public bool TryStart() {
        if (Diving || Time.time < readyAt || state.IsBusy || movement.MoveInput.y > -0.5f) return false;
        if (GameManager.Instance == null || !GameManager.Instance.activeRun.isDiveUnlocked) return false;
        // Distance to the floor, not the coyote timer: a dive straight off a ledge must be a dive.
        if (Physics2D.Raycast(Feet, Vector2.down, leastHeight, combat.GroundLayer)) return false;

        Diving = true;
        startedAt = Time.time;
        from = rb.position;
        SoundManager.Play(SoundId.Dash);
        movement.BeginRide();
        return true;
    }

    private Vector2 Feet => new Vector2(body.bounds.center.x, body.bounds.min.y);

    private void FixedUpdate() {
        if (!Diving) return;
        // Something else ended it: death, a hazard sending him back, a cutscene.
        if (!movement.IsRiding || state.CurrentState == PlayerState.PlayerStateType.Dead) { Diving = false; return; }
        if (Time.time > startedAt + longest) { Stop(Vector2.zero); return; }

        rb.linearVelocity = Vector2.down * speed;

        float step = speed * Time.fixedDeltaTime + 0.1f;
        var size = new Vector2(body.bounds.size.x * 0.9f, 0.1f);
        RaycastHit2D floor = Physics2D.BoxCast(Feet + Vector2.up * 0.1f, size, 0f, Vector2.down, step + 0.1f, combat.GroundLayer);
        if (floor.collider != null) {
            var cracked = floor.collider.GetComponentInParent<CrackedFloor>();
            if (cracked == null) { Land(false); return; }
            cracked.Break();
            Ring(Feet);
        }

        int n = Physics2D.OverlapBox(Feet, new Vector2(size.x + 0.6f, 0.8f), 0f, combat.HitFilter, below);
        for (int i = 0; i < n; i++)
            if (below[i].transform.root != transform.root && below[i].GetComponentInParent<IDamageable>() != null) { Land(true); return; }
    }

    private void Land(bool onEnemy) {
        Vector2 at = Feet;
        Stop(onEnemy ? Vector2.up * bounce : Vector2.zero);
        if (!onEnemy) SoundManager.Play(SoundId.Land);
        LightFlash.Streak(at, from, 0.7f, light);
        Ring(at);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.12f, 3f, 2.5f);

        int blow = Mathf.RoundToInt(Tier(damage)) + combat.StrengthBonus;
        hit.Clear();
        foreach (Collider2D c in Physics2D.OverlapCircleAll(at, Tier(radius), combat.HitFilter.layerMask)) {
            if (c.transform.root == transform.root) continue;
            IDamageable target = c.GetComponentInParent<IDamageable>();
            if (target != null && hit.Add(target)) SoundManager.Play(target.TakeDamage(blow, at) ? SoundId.Kill : SoundId.HitDealt);
        }
    }

    private void Ring(Vector2 at) {
        LightFlash.Ring(at, Tier(radius), 0.45f, light);
        LightFlash.Ring(at, Tier(radius) * 0.55f, 0.25f, light);
    }

    private void Stop(Vector2 velocity) {
        Diving = false;
        readyAt = Time.time + cooldown;
        movement.EndRide(velocity, false);
    }

    private float Tier(Vector3 v) =>
        health.CurrentStabilityState == StabilityState.High ? v.x : health.CurrentStabilityState == StabilityState.Mid ? v.y : v.z;
}

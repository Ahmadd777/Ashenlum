using UnityEngine;
using static PlayerHealth;
using static PlayerState;

// Rides Light Rails (World/LightRail.cs). At Ember light, a dash that starts on a rail becomes
// a ride: the player is carried along the line at the rail's speed, still flaring, until the
// rail ends, he jumps off, or his light rises above Ember. Then he leaves with the speed.
//
// PlayerMovement adds this at runtime if the prefab lacks it, like EmberForm and MovementFlow.
[DisallowMultipleComponent]
public class RailRider : MonoBehaviour {
    // Fraction of the rail speed kept when the rail runs out.
    [SerializeField] private float exitCarry = 0.8f;
    // Fraction kept when jumping off, before the jump adds its own lift.
    [SerializeField] private float jumpCarry = 0.65f;
    // How hard the body is pulled back onto the line each step, so it never drifts off.
    [SerializeField] private float snapStrength = 20f;

    private PlayerMovement movement;
    private PlayerHealth health;
    private PlayerState state;
    private MovementFlow flow;
    private Rigidbody2D rb;

    private LightRail rail;
    private float along;
    private float sign;

    public bool Riding => rail != null;

    private void Awake() {
        movement = GetComponent<PlayerMovement>();
        health = GetComponentInParent<PlayerHealth>();
        state = GetComponentInParent<PlayerState>();
        flow = GetComponent<MovementFlow>();
        rb = GetComponent<Rigidbody2D>();
    }

    private void OnEnable() {
        if (movement != null) movement.DashStarted += OnDashStarted;
    }

    private void OnDisable() {
        if (movement != null) movement.DashStarted -= OnDashStarted;
        rail = null;
        LightRail.PlayerAtEmber = false;
    }

    private bool AtEmber => health != null && health.CurrentStabilityState == StabilityState.Low;

    private void OnDashStarted(Vector2 dir) {
        if (!AtEmber || Riding) return;

        Vector2 p = rb.position;
        LightRail best = null;
        float bestDistance = float.MaxValue;
        foreach (LightRail r in LightRail.All) {
            r.Project(p, out float d);
            if (d < bestDistance && r.Catches(p)) {
                best = r;
                bestDistance = d;
            }
        }
        if (best == null) return;

        // Ride the way the dash points; a dash straight across the rail goes the way you face.
        float dot = Vector2.Dot(dir, best.Direction);
        if (Mathf.Abs(dot) < 0.1f) dot = Vector2.Dot(state.IsFacingRight ? Vector2.right : Vector2.left, best.Direction);
        if (Mathf.Abs(dot) < 0.1f) dot = 1f;

        rail = best;
        sign = Mathf.Sign(dot);
        along = rail.Project(p, out _);

        movement.BeginRide();
        if (flow != null) flow.AddStack();
        SoundManager.Play(SoundId.RailRide);
    }

    private void Update() {
        LightRail.PlayerAtEmber = AtEmber;
        if (!Riding) return;

        if (state.CurrentState == PlayerStateType.Dead) {
            Leave(Vector2.zero, false);
            return;
        }

        // Healing above Ember drops you off: the rails belong to the brave.
        if (!AtEmber) {
            Leave(Velocity() * exitCarry, false);
            return;
        }

        if (movement.LastPressedJumpTime > 0) {
            Leave(Velocity() * jumpCarry, true);
        }
    }

    private void FixedUpdate() {
        if (!Riding) return;

        along += sign * rail.RideSpeed * Time.fixedDeltaTime;
        if (along <= 0f || along >= rail.Length) {
            along = Mathf.Clamp(along, 0f, rail.Length);
            Leave(Velocity() * exitCarry, false);
            return;
        }

        // Velocity along the line plus a pull back onto it, so collisions cannot knock him off course.
        Vector2 target = rail.PointAt(along);
        rb.linearVelocity = Velocity() + (target - rb.position) * snapStrength;
    }

    private Vector2 Velocity() => rail.Direction * (sign * rail.RideSpeed);

    private void Leave(Vector2 velocity, bool jump) {
        rail = null;
        movement.EndRide(velocity, jump);
    }
}

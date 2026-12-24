using UnityEngine;
using UnityEngine.Rendering.Universal;

public class PlayerAnimation : MonoBehaviour {
    [Header("References")]
    [SerializeField] private Animator animator;
    [SerializeField] private PlayerState state;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private PlayerAbility burst;
    [SerializeField] private PlayerActiveAbility activeAbility;

    // Builds while the heal or an ability charges, flashes on release.
    [Header("Charge Glow")]
    [SerializeField] private Light2D glow;
    [SerializeField] private float chargeIntensity = 3f;
    [SerializeField] private float flashIntensity = 12f;
    [SerializeField] private float flashTime = 0.35f;

    // The heal swallows him in his own light for a moment.
    [SerializeField, Range(0f, 1f)] private float burstAlpha = 0.25f;

    // A shadow trail behind him, with feathers where he leaves and where he lands.
    [Header("Dash")]
    [SerializeField] private GameObject dashFeathers;
    [SerializeField] private AfterImage dashTrail;

    private Color baseColor;
    private Color baseGlowColor;
    private EmberForm ember;
    private MovementFlow flow;
    private bool trailOn;
    private float flashTimer;
    private float flashAlpha = 1f;
    private bool dimOnFlash;
    private bool wasDashing;

    private void Awake() {
        baseColor = sprite.color;
        if (glow != null) baseGlowColor = glow.color;

        burst.OnReleased += FlashBurst;
        activeAbility.OnReleased += FlashAbility;
    }

    private void Update() {
        animator.SetInteger("State", (int)state.CurrentState);

        UpdateGlow();
        UpdateDash();
        ApplyColor();
    }

    private void FlashBurst() {
        flashTimer = flashTime;
        dimOnFlash = true;
    }

    private void FlashAbility() {
        flashTimer = flashTime;
        dimOnFlash = false;
    }

    private void UpdateGlow() {
        float charge = Mathf.Max(
            burst.IsCharging ? burst.ChargePercent : 0f,
            activeAbility.IsCharging ? activeAbility.ChargePercent : 0f);

        float intensity = chargeIntensity * charge;
        flashAlpha = 1f;

        if (flashTimer > 0f) {
            flashTimer -= Time.deltaTime;
            float k = Mathf.Clamp01(flashTimer / flashTime);

            intensity = Mathf.Max(intensity, flashIntensity * k);
            if (dimOnFlash) flashAlpha = Mathf.Lerp(1f, burstAlpha, k);
        }

        // Flare Dash: he burns orange for as long as it lasts.
        if (Flaring) {
            intensity = Mathf.Max(intensity, ember.FlareGlowIntensity);
            glow.color = ember.FlareTint;
        }
        else {
            glow.color = baseGlowColor;
        }

        glow.intensity = intensity;
    }

    // EmberForm is added by PlayerMovement at runtime, so look it up lazily.
    private bool Flaring {
        get {
            if (ember == null) ember = GetComponentInParent<EmberForm>();
            return ember != null && ember.IsFlaring;
        }
    }

    private void UpdateDash() {
        if (state.IsDashing != wasDashing) {
            wasDashing = state.IsDashing;
            Instantiate(dashFeathers, transform.position, Quaternion.identity);
        }

        // The dash trail also follows him at full flow, so the player can see the speed he earned.
        bool trail = state.IsDashing || AtFullFlow;
        if (trail == trailOn) return;
        trailOn = trail;

        if (trailOn) dashTrail.Play();
        else dashTrail.Stop();
    }

    // MovementFlow is added by PlayerMovement at runtime, so look it up lazily, like EmberForm.
    private bool AtFullFlow {
        get {
            if (flow == null) flow = GetComponentInParent<MovementFlow>();
            return flow != null && flow.Stacks >= flow.MaxStacks && flow.MaxStacks > 0;
        }
    }

    private PlayerHealth health;

    private void ApplyColor() {
        // Death tints the sprite itself; leave it alone from then on.
        if (state.CurrentState == PlayerState.PlayerStateType.Dead) return;

        Color c = Flaring ? ember.FlareTint : baseColor;
        c.a = baseColor.a * flashAlpha;
        // Nothing used to show that a blow leaves him safe for a moment, so the end of it felt random.
        if (health == null) health = GetComponentInParent<PlayerHealth>();
        if (health != null && health.IsSafe && Mathf.Repeat(Time.time, 0.16f) < 0.08f) c.a *= 0.3f;
        sprite.color = c;
    }
}

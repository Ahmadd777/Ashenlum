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
    private float flashTimer;
    private float flashAlpha = 1f;
    private bool dimOnFlash;
    private bool wasDashing;

    private void Awake() {
        baseColor = sprite.color;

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

        glow.intensity = intensity;
    }

    private void UpdateDash() {
        if (state.IsDashing == wasDashing) return;
        wasDashing = state.IsDashing;

        Instantiate(dashFeathers, transform.position, Quaternion.identity);

        if (wasDashing) dashTrail.Play();
        else dashTrail.Stop();
    }

    private void ApplyColor() {
        // Death tints the sprite itself; leave it alone from then on.
        if (state.CurrentState == PlayerState.PlayerStateType.Dead) return;

        Color c = baseColor;
        c.a *= flashAlpha;
        sprite.color = c;
    }
}

using UnityEngine;
using System.Collections;
using UnityEngine.SceneManagement;
using static PlayerState;

public class PlayerHealth : MonoBehaviour {
    [Header("Main Settings")]
    [SerializeField] private int hp = 100;
    [SerializeField] private int baseMaxHp = 100;
    private int maxHp = 100;
    [SerializeField] private float iFrameTime = 0.3f;
    [SerializeField] private float respawnDelay = 1.5f;

    [Header("Getting Hit")]
    [SerializeField] private float hitRecoilX = 8f;
    [SerializeField] private float hitRecoilY = 4f;
    [SerializeField] private float damagedPauseTime = 0.05f;
    [SerializeField] private float hitShakeDuration = 0.1f;
    [SerializeField] private float hitShakeAmplitude = 3f;
    [SerializeField] private float hitShakeFrequency = 3f;

    [Header("Regen Settings")]
    [SerializeField] private bool regenerate = false;
    [SerializeField] private float regenDelay = 5f;
    [SerializeField] private float regenRate = 3f;

    [Header("Death")]
    [SerializeField] private GameObject deathEffect;
    // Needs _FlashAmount; the player's own material has none.
    [SerializeField] private Material flashMaterial;
    [SerializeField] private Color deathFlashTint = new Color(0.85f, 0.7f, 1f);
    [SerializeField, Range(0f, 1f)] private float deathFlashAmount = 0.85f;
    [SerializeField] private float deathFlashTime = 0.3f;

    private float regenBuffer;
    private PlayerState state;
    private Rigidbody2D rb;
    private float lastHitTime;
    private float iFrameTimer;
    private bool isInvincible;

    public int CurrentHP => hp;
    public int MaxHP => maxHp;
    public float LastHitTime => lastHitTime;

    public enum StabilityState {
        High,
        Mid,
        Low
    }

    public StabilityState CurrentStabilityState {
        get {
            float percent = (float)hp / maxHp;

            if (percent > 0.66f)
                return StabilityState.High;

            if (percent > 0.33f)
                return StabilityState.Mid;

            return StabilityState.Low;
        }
    }

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        state = GetComponent<PlayerState>();
    }

    private void Start() {

        var run = GameManager.Instance?.activeRun;

        if (run != null) {
            maxHp = baseMaxHp + run.bonusMaxHp;

            if (run.currentHp < 0) run.currentHp = maxHp;
            hp = Mathf.Clamp(run.currentHp, 0, maxHp);

            // Through SyncProfile: writing the fields by hand left the save holding an old maxHp.
            SyncProfile();
        }
    }

    // Anything that moves hp writes it back here, so no caller has to remember.
    private void SyncProfile() {
        var run = GameManager.Instance?.activeRun;
        if (run == null) return;

        run.currentHp = hp;
        run.maxHp = maxHp;

        GameManager.Instance.MarkDirty();
    }

    public void Update() {
        if (isInvincible) {
            iFrameTimer -= Time.deltaTime;
            if (iFrameTimer <= 0)
                isInvincible = false;
        }

        if (Time.time >= lastHitTime + regenDelay && regenerate) {
            Regenerate();
        }
    }

    public void TakeDamage(int dmg, Vector2 attackerPos) {
        if (hp <= 0 || isInvincible) return;

        lastHitTime = Time.time;
        regenBuffer = 0f;
        hp -= dmg;

        SoundManager.Play(SoundId.HitTaken);
        PlayerLightGutter.Gutter();

        isInvincible = true;
        iFrameTimer = iFrameTime;

        SyncProfile();

        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(damagedPauseTime);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(hitShakeDuration, hitShakeAmplitude, hitShakeFrequency);

        ApplyHitRecoil(attackerPos);

        if (hp <= 0) Die();
    }

    // Health that leaks away instead of being struck off: no flash, no recoil, no safe frames after.
    // Stops at one, so a slow leak never kills. It does hold back regeneration.
    public void Drain(int amount) {
        if (hp <= 1) return;

        hp = Mathf.Max(1, hp - amount);
        lastHitTime = Time.time;
        regenBuffer = 0f;
        SyncProfile();
    }

    private void Regenerate() {
        if (hp >= maxHp) return;

        regenBuffer += regenRate * Time.deltaTime;

        if (regenBuffer >= 1f) {
            int amount = Mathf.FloorToInt(regenBuffer);
            Heal(amount);
            regenBuffer -= amount;
        }
    }

    // Called by the shop so a purchase is felt immediately, not next scene.
    public void RefreshMaxHealth() {
        var run = GameManager.Instance?.activeRun;
        if (run == null) return;

        int gained = (baseMaxHp + run.bonusMaxHp) - maxHp;
        maxHp = baseMaxHp + run.bonusMaxHp;

        if (gained > 0) {
            Heal(gained);
            return;
        }

        // Only what was above the new cap is lost: 40/125 stays 40/100.
        if (hp > maxHp) hp = maxHp;

        SyncProfile();
    }

    public void Heal(int amount) {
        hp += amount;
        if (hp > maxHp) hp = maxHp;

        SyncProfile();
    }

    private void Die() {
        if (state != null && state.CurrentState == PlayerStateType.Dead) return;
        if (state != null) state.CurrentState = PlayerStateType.Dead;

        SoundManager.Play(SoundId.Death);

        if (rb != null) {
            rb.linearVelocity = Vector2.zero;
            rb.simulated = false;
        }

        StartCoroutine(DeathRoutine());
    }

    // The scene reloads on respawn, so the swapped material and hidden sprites never need undoing.
    private IEnumerator DeathRoutine() {
        SpriteRenderer[] renderers = GetComponentsInChildren<SpriteRenderer>();

        if (flashMaterial != null) {
            Material mat = new Material(flashMaterial);
            foreach (SpriteRenderer sr in renderers) { sr.sharedMaterial = mat; sr.color = deathFlashTint; }

            for (float t = 0f; t < deathFlashTime; t += Time.unscaledDeltaTime) {
                mat.SetFloat("_FlashAmount", deathFlashAmount * t / deathFlashTime);
                yield return null;
            }
        }

        if (deathEffect != null) {
            Instantiate(deathEffect, transform.position, Quaternion.identity);
            // A short-lived child, like a slash, can be gone by now.
            foreach (SpriteRenderer sr in renderers) if (sr != null) sr.enabled = false;
        }

        GameManager.Instance.PlayerDied(respawnDelay);
    }

    private void ApplyHitRecoil(Vector2 attackerPos) {
        Vector2 dir = (transform.position - (Vector3)attackerPos).normalized;

        if (rb != null) {
            rb.linearVelocity = Vector2.zero;
            rb.AddForce(new Vector2(dir.x * hitRecoilX, hitRecoilY), ForceMode2D.Impulse);
        }
    }
}
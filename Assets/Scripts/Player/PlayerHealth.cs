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

    [Header("Talismans")]
    [SerializeField] private float emberHeartHurt = 1.25f;
    [SerializeField] private float lastLightSafeTime = 1.2f;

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
    public bool IsSafe => isInvincible;

    public enum StabilityState {
        High,
        Mid,
        Low
    }

    public StabilityState CurrentStabilityState {
        get {
            float percent = (float)hp / maxHp;

            if (percent > 0.66f + Worn(TalismanType.EmberHeart))
                return StabilityState.High;

            if (percent > LowAt)
                return StabilityState.Mid;

            return StabilityState.Low;
        }
    }

    private float LowAt => 0.33f + Worn(TalismanType.EmberHeart);

    private static float Worn(TalismanType type) =>
        GameManager.Instance != null && GameManager.Instance.activeRun != null ? GameManager.Instance.activeRun.Worn(type) : 0f;

    private void OnEnable() => GameManager.EnemyKilled += OnEnemyKilled;
    private void OnDisable() => GameManager.EnemyKilled -= OnEnemyKilled;

    // Kindling feeds him, but never far enough to put the ember out.
    private void OnEnemyKilled() {
        int give = Mathf.RoundToInt(Worn(TalismanType.Kindling));
        if (give <= 0 || hp <= 0 || CurrentStabilityState != StabilityState.Low) return;

        give = Mathf.Min(give, Mathf.FloorToInt(maxHp * LowAt) - hp);
        if (give > 0) Heal(give);
    }

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        state = GetComponent<PlayerState>();
    }

    private void Start() {

        var run = GameManager.Instance?.activeRun;

        if (run != null) {
            maxHp = baseMaxHp + run.bonusMaxHp;

            if (run.currentHp <= 0) run.currentHp = maxHp;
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

    // False when it did nothing, so whoever struck knows the blow was not spent.
    public bool TakeDamage(int dmg, Vector2 attackerPos) {
        // Nobody is struck while he listens, nor in the moment after: he can neither see it coming nor move.
        if (DialogueManager.IsDialogueActive || Time.time < DialogueManager.LastTalk + 0.8f) return false;
        if (hp <= 0 || isInvincible) return false;

        lastHitTime = Time.time;
        regenBuffer = 0f;
        if (Worn(TalismanType.EmberHeart) > 0f) dmg = Mathf.CeilToInt(dmg * emberHeartHurt);
        // For whoever wants the world more than the fight. Everything else stays as it is.
        if (GameSettings.GentleMode) dmg = Mathf.CeilToInt(dmg * 0.5f);
        hp -= dmg;

        GameRunProfile run = GameManager.Instance?.activeRun;
        bool saved = hp <= 0 && run != null && !run.lastLightSpent && Worn(TalismanType.LastLight) > 0f;
        if (saved) {
            hp = 1;
            run.lastLightSpent = true;
            Toast.Show("Last Light", 2f, new Color(0.86f, 0.72f, 1f));
        }

        SoundManager.Play(SoundId.HitTaken);
        PlayerLightGutter.Gutter();
        // He and whoever struck him, in the same moment: two dark shapes, and nothing else of that kind on the screen.
        if (GetComponentInChildren<PixelHero>() is PixelHero dots) BlowMark.On(dots.GetComponent<SpriteRenderer>());

        isInvincible = true;
        iFrameTimer = saved ? lastLightSafeTime : iFrameTime;

        SyncProfile();

        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(damagedPauseTime);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(hitShakeDuration, hitShakeAmplitude, hitShakeFrequency);

        ApplyHitRecoil(attackerPos);

        if (hp <= 0) Die();
        return true;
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
        // In dots he falls and burns down to ash himself, so there is nothing to hide.
        if (PixelWorld.Here) {
            yield return new WaitForSecondsRealtime(0.75f);
            GameManager.Instance.PlayerDied(respawnDelay);
            yield break;
        }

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

    // Thrown, and the keys do nothing: long enough to be felt as a blow, too short to be a second one.
    [SerializeField] private float staggerTime = 0.17f;

    // A body that is only in the way. Not a blow: no life, no flash, no safe moment.
    public bool Shove(Vector2 from) {
        if (hp <= 0 || isInvincible) return false;
        SoundManager.PlayFrom(SoundId.Land, transform.position);
        ApplyHitRecoil(from);
        return true;
    }

    private void ApplyHitRecoil(Vector2 attackerPos) {
        Vector2 dir = (transform.position - (Vector3)attackerPos).normalized;

        if (rb != null) {
            rb.linearVelocity = Vector2.zero;
            // Creatures are not walls, so he can stand inside one: always thrown clear to a side, never only hopped on the spot.
            float side = (dir.x >= 0f ? 1f : -1f) * Mathf.Max(Mathf.Abs(dir.x), 0.75f);
            rb.AddForce(new Vector2(side * hitRecoilX, hitRecoilY), ForceMode2D.Impulse);
            GetComponent<PlayerMovement>()?.Stagger(staggerTime);
        }
    }
}
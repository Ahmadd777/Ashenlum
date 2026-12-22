using System.Collections;
using UnityEngine;

public class SecretaryBirdHealth : MonoBehaviour, IDamageable {
    [Header("Health")]
    [SerializeField] private int maxHp = 30;

    [Header("Flash")]
    [SerializeField] private float hitFlashTime = 0.15f;

    [Header("Invincibility")]
    [SerializeField] private float iFrameTime = 0.1f;

    [Header("Death")]
    [SerializeField] private float deathDelay = 1.2f;
    [SerializeField] private GameObject deathEffect;

    [Header("References")]
    [SerializeField] private SecretaryBirdState state;
    [SerializeField] private SecretaryBirdBrain brain;
    [SerializeField] private SpriteRenderer sprite;

    private int hp;
    private float iFrameTimer;
    private bool isInvincible;
    private Material mat;
    private Coroutine flashCoroutine;

    public int CurrentHP => hp;
    public int MaxHP => maxHp;
    public float Normalized => maxHp <= 0 ? 0f : Mathf.Clamp01((float)hp / maxHp);

    public System.Action<float> OnHealthChanged;
    public System.Action OnDied;

    private void Awake() {
        hp = maxHp;

        if (state == null)  state  = GetComponent<SecretaryBirdState>();
        if (brain == null)  brain  = GetComponent<SecretaryBirdBrain>();
        if (sprite == null) sprite = GetComponentInChildren<SpriteRenderer>();

        if (sprite != null)
            mat = sprite.material = new Material(sprite.material);

        // SetFloat on a missing property does nothing and says nothing, so the flash would
        // just never appear.
        if (mat != null && !mat.HasProperty("_FlashAmount"))
            Debug.LogError($"[SecretaryBirdHealth] '{sprite.name}' uses material " +
                           $"'{mat.shader.name}', which has no _FlashAmount. He will not " +
                           "flash white when hit.", sprite);
    }

    private void Update() {
        if (state.IsDead || !isInvincible) return;

        iFrameTimer -= Time.deltaTime;
        if (iFrameTimer <= 0f) isInvincible = false;
    }

    // The safe moment belongs to blows; a burn hands it straight back.
    public bool TakeBurn(int damage, Vector2 attackerPos) {
        if (isInvincible) return false;
        bool dead = TakeDamage(damage, attackerPos);
        isInvincible = false;
        return dead;
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (state.IsDead || isInvincible) return false;

        hp -= damage;
        isInvincible = true;
        iFrameTimer = iFrameTime;

        if (flashCoroutine != null) StopCoroutine(flashCoroutine);
        flashCoroutine = StartCoroutine(HitFlash());

        OnHealthChanged?.Invoke(Normalized);

        if (hp <= 0) {
            hp = 0;
            StartCoroutine(Die());
            return true;
        }

        return false;
    }

    private IEnumerator Die() {
        state.IsDead = true;

        if (brain != null) brain.Deactivate();

        state.CurrentState = SecretaryBirdState.BossStateType.Dead;

        GameManager.Instance?.CountKill();

        if (deathEffect != null)
            Instantiate(deathEffect, transform.position, Quaternion.identity);

        OnDied?.Invoke();

        // The corpse lingers for the delay, so it must stop hurting and being hit.
        foreach (EnemyHitbox hitbox in GetComponentsInChildren<EnemyHitbox>()) hitbox.enabled = false;
        foreach (Collider2D col in GetComponentsInChildren<Collider2D>()) col.enabled = false;
        Rigidbody2D rb = GetComponent<Rigidbody2D>();
        if (rb != null) rb.simulated = false;

        for (float t = 0f; t < deathDelay; t += Time.deltaTime) {
            if (sprite != null) sprite.color = new Color(1f, 1f, 1f, 1f - t / deathDelay);
            yield return null;
        }

        Destroy(gameObject);
    }

    private IEnumerator HitFlash() {
        if (mat == null) yield break;

        float half = hitFlashTime * 0.5f;

        for (int phase = 0; phase < 2; phase++) {
            float t = 0f;
            while (t < half) {
                t += Time.deltaTime;
                float k = t / half;
                mat.SetFloat("_FlashAmount", phase == 0 ? k : 1f - k);
                yield return null;
            }
        }

        mat.SetFloat("_FlashAmount", 0f);
    }
}

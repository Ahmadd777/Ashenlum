using System.Collections;
using UnityEngine;

// Sits on the hurtbox, not the root: hit effects appear at the damageable, and her root is her feet.
public class MireMotherHealth : MonoBehaviour, IDamageable {
    [SerializeField] private int maxHp = 190;
    [SerializeField] private float hitFlashTime = 0.12f;
    // A body as big as this would be one white shape.
    [SerializeField, Range(0f, 1f)] private float flash0 = 0.55f;
    [SerializeField] private float iFrameTime = 0.1f;

    // With the lantern out, every blow counts for more: the reward for sending her own light back.
    [SerializeField] private float staggeredMultiplier = 1.5f;
    [SerializeField] private SpriteRenderer sprite;

    private int hp;
    private float safeUntil;
    private Material mat;
    private Coroutine flash;

    public bool Staggered { get; set; }
    // Half there: a blow counts for half (the Hollow Librarian, away from lamplight).
    public bool Veiled { get; set; }
    // It cannot fall below this share yet: something of the fight is still to come.
    public float Holds { get; set; }
    // What is left of a blow once it has met whatever this one wears. Nothing left: it rang off.
    public System.Func<int, Vector2, int> Meets;
    public bool IsDead => hp <= 0;
    public int CurrentHP => hp;
    public float Normalized => Mathf.Clamp01((float)hp / maxHp);
    public System.Action OnDied;
    // A blow landed, also the last one.
    public System.Action OnStruck;
    // Something is to be seen on it now that a white flash would hide.
    public bool NoFlash { get; set; }

    // For a fight that starts over without the place being loaded again.
    public void Refill() { hp = maxHp; safeUntil = 0f; }

    private void Awake() {
        hp = maxHp;
        if (sprite != null) mat = sprite.material;
    }

    // The safe moment belongs to blows; a burn hands it straight back.
    public bool TakeBurn(int damage, Vector2 attackerPos) {
        if (Time.time < safeUntil) return false;
        bool dead = TakeDamage(damage, attackerPos);
        safeUntil = 0f;
        return dead;
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (IsDead || Time.time < safeUntil) return false;
        if (Meets != null && (damage = Meets(damage, attackerPos)) <= 0) {
            safeUntil = Time.time + iFrameTime;
            return false;
        }

        hp -= Staggered ? Mathf.RoundToInt(damage * staggeredMultiplier) : Veiled ? Mathf.Max(1, damage / 2) : damage;
        if (Holds > 0f) hp = Mathf.Max(hp, Mathf.CeilToInt(maxHp * Holds));
        safeUntil = Time.time + iFrameTime;

        OnStruck?.Invoke();
        if (!NoFlash) {
            if (flash != null) StopCoroutine(flash);
            flash = StartCoroutine(Flash());
        }

        if (!IsDead) return false;
        OnDied?.Invoke();
        return true;
    }

    // White at once: the blow stops the clock in this very frame.
    private IEnumerator Flash() {
        if (mat == null) yield break;
        for (float t = 0f; t < hitFlashTime; t += Time.deltaTime) {
            mat.SetFloat("_FlashAmount", flash0 * (1f - t / hitFlashTime));
            yield return null;
        }
        mat.SetFloat("_FlashAmount", 0f);
    }
}

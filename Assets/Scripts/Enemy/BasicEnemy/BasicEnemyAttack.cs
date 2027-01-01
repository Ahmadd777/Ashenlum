using UnityEngine;
using System.Collections;

public class BasicEnemyAttack : MonoBehaviour, IRespawnReset {
    [Header("References")]
    [SerializeField] private Collider2D attackColliderRight;
    [SerializeField] private Collider2D attackColliderLeft;
    [SerializeField] private EnemyAnimation enemyAnimation;

    [Header("Settings")]
    [SerializeField] private float attackCooldown = 1f;
    [SerializeField] private float attackWindup = 0.2f;
    [SerializeField] private float attackDuration = 0.1f;
    [SerializeField] private float lungeForce = 3f;
    [SerializeField] private float pictureLead = 0.06f;

    private float lastAttackTime, freeAt;
    private StuckBeak beak;

    private EnemyState state;
    private SpriteRenderer sprite;
    private Rigidbody2D rb;



    private void Awake() {
        state = GetComponent<EnemyState>();
        rb = GetComponent<Rigidbody2D>();
        sprite = GetComponent<SpriteRenderer>();
        beak = GetComponent<StuckBeak>();

        ResetForRespawn();
    }

    // Coroutines die with the object, so the hitbox never gets switched back off.
    public void ResetForRespawn() {
        attackColliderRight.enabled = false;
        attackColliderLeft.enabled = false;
        lastAttackTime = freeAt = 0f;
        if (beak != null) beak.Free();
    }

    private void Update() {
        if (state.CurrentState != EnemyState.EnemyStateType.Attack)
            return;

        if (state.IsAttacking)
            return;

        if (Time.time >= (beak != null ? freeAt : lastAttackTime + attackCooldown)) {
            lastAttackTime = Time.time;
            StartCoroutine(DoAttack());
        }

    }
    private IEnumerator DoAttack() {

        state.IsAttacking = true;

        // wait before hit
        enemyAnimation.TriggerPrepare();
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(attackWindup);
        enemyAnimation.TriggerAttack();
        SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);

        Collider2D active = GetActiveCollider();

        // Add Lunge force
        float dir = state.IsFacingRight ? 1f : -1f;

        rb.AddForce(new Vector2(dir * lungeForce, 0f), ForceMode2D.Impulse);

        // Never before the picture of the lunge is on the screen.
        yield return new WaitForSeconds(pictureLead);
        active.enabled = true;
        float from = Time.time;

        yield return new WaitForSeconds(attackDuration);

        active.enabled = false;

        if (beak != null) {
            bool hit = active.TryGetComponent(out EnemyHitbox box) && box.LastHitTime >= from;
            // Still attacking while it is stuck: no step, no turn.
            if (!hit) yield return beak.Stick();
            freeAt = Time.time + beak.Rest(hit);
        }

        state.IsAttacking = false;
    }

    private Collider2D GetActiveCollider() {
        return state.IsFacingRight ? attackColliderRight : attackColliderLeft;
    }
}
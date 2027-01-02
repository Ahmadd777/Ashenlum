using UnityEngine;
using System.Collections;

// Damage, knockback, hit flash and death for every regular enemy. Bosses keep their own
// because they have phases and this does not.
public class EnemyHealth : MonoBehaviour, IDamageable {
    private PersistentObject persistentObject;

    [SerializeField] private GameObject corpsePrefab;
    [Tooltip("How it lies when dead. Empty: the last picture falls over instead.")]
    [SerializeField] private Sprite deadPicture;
    [Space(5)]

    [Header("Health")]
    [SerializeField] private int hp = 6;

    [Header("Knockback")]
    [SerializeField] private bool knockbackable = true;
    [SerializeField] private float knockbackStrength = 5f;
    [SerializeField] private float knockbackTime = 0.2f;
    private float knockbackTimer;

    [Header("Flash")]
    [SerializeField] private float hitFlashTime = 0.15f;

    [Header("Invincibility")]
    [SerializeField] private float iFrameTime = 0.1f;
    private float iFrameTimer;
    private bool isInvincible;

    private Material mat;
    private Rigidbody2D rb;
    private SpriteRenderer sprite;
    private EnemyState state;
    private IArmoured armour;

    private Coroutine flashCoroutine;


    private Vector2 lastHitDirection;

    private Vector3 spawnPosition;
    private int startHp;
    private const int Strong = 40;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        state = GetComponent<EnemyState>();
        armour = GetComponent<IArmoured>();
        sprite = GetComponent<SpriteRenderer>();
        mat = sprite.material = new Material(sprite.material);
        persistentObject = GetComponent<PersistentObject>();
        Flesh.Attach(gameObject, sprite);
        // A creature hurts, it is not a wall: he used to land on their backs and be shoved by them. The hit boxes only ask, so they still find him.
        int hero = LayerMask.GetMask("Player"), ground = LayerMask.NameToLayer("Ground");
        foreach (Collider2D c in GetComponentsInChildren<Collider2D>(true))
            if (!c.isTrigger && c.gameObject.layer != ground) c.excludeLayers |= hero;
        // Nameless ones would all share one grave: the first to die would take the rest with it.
        if (persistentObject != null && string.IsNullOrEmpty(persistentObject.Id)) persistentObject = null;

        spawnPosition = transform.position;
        startHp = hp;

        WorldReset.Register(this);
    }

    private void OnDestroy() => WorldReset.Unregister(this);

    // A wary King (KingWatch) wards every enemy that wakes: on load, and again after each rest.
    private bool warded;
    private UnityEngine.Rendering.Universal.Light2D wardGlow;

    private void OnEnable() => SetWard(KingWatch.Wary);

    private void SetWard(bool on) {
        warded = on;

        if (on && wardGlow == null) {
            wardGlow = gameObject.AddComponent<UnityEngine.Rendering.Universal.Light2D>();
            wardGlow.lightType = UnityEngine.Rendering.Universal.Light2D.LightType.Point;
            wardGlow.color = new Color(0.7f, 0.85f, 1f);
            wardGlow.intensity = 1.5f;
            wardGlow.pointLightInnerRadius = 0f;
            wardGlow.pointLightOuterRadius = 1.8f;
        }
        if (wardGlow != null) wardGlow.enabled = on;
    }

    private void Start() {
        if (persistentObject == null)
            return;

        GameRunProfile run = GameManager.Instance.activeRun;

        // Permanent is gone for good. Temporary only sleeps - a rest brings it back.
        if (run.permanentRemoved.Contains(persistentObject.Id))
            Destroy(gameObject);
        else if (run.temporaryRemoved.Contains(persistentObject.Id))
            gameObject.SetActive(false);
    }

    public void ResetToSpawn() {
        if (gameObject.activeSelf && hp >= startHp) return;

        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;

        // Permanent stays dead. WorldReset empties the temporary set, not this.
        if (persistentObject != null && run != null &&
            run.permanentRemoved.Contains(persistentObject.Id)) return;

        hp = startHp;
        isInvincible = false;
        iFrameTimer = 0f;
        knockbackTimer = 0f;

        transform.position = spawnPosition;
        if (rb != null) rb.linearVelocity = Vector2.zero;

        if (state != null) {
            state.IsDead = false;
            state.IsKnocked = false;
            state.IsAttacking = false;
            state.CurrentState = EnemyState.EnemyStateType.Patrol;
        }

        flashCoroutine = null;
        if (mat != null) { mat.SetFloat("_FlashAmount", 0f); mat.SetFloat("_Lean", 0f); }

        // Active first: implementors may restart coroutines, which throws on an inactive object.
        gameObject.SetActive(true);

        // Whatever a killed coroutine never got to undo.
        foreach (IRespawnReset part in GetComponentsInChildren<IRespawnReset>(true))
            part.ResetForRespawn();
    }

    public void Update() {
        if (state.IsDead)
            return;

        if (isInvincible) {
            iFrameTimer -= Time.deltaTime;
            if (iFrameTimer <= 0)
                isInvincible = false;
        }

        if (state.IsKnocked) {
            knockbackTimer -= Time.deltaTime;

            if (knockbackTimer <= 0) {
                state.IsKnocked = false;
                state.CurrentState = state.IsAttacking ? EnemyState.EnemyStateType.Attack : EnemyState.EnemyStateType.Patrol;
                rb.linearVelocity = new Vector2(0f, 0f);
            }
        }
    } 

    // The safe moment belongs to blows; a burn hands it straight back.
    public bool TakeBurn(int damage, Vector2 attackerPos) {
        if (isInvincible) return false;
        bool dead = TakeDamage(damage, attackerPos);
        isInvincible = false;
        return dead;
    }

    public bool TakeDamage(int dmg, Vector2 attackerPos) {
        if (isInvincible)
            return false;

        // Iron comes first: a blow that rings off it does not spend the ward either.
        if (armour != null) {
            dmg = armour.Soak(dmg, attackerPos);
            if (dmg <= 0) return false;
        }

        // A Light Ward (KingWatch) swallows the first hit whole.
        if (warded) {
            SetWard(false);
            isInvincible = true;
            iFrameTimer = iFrameTime;
            if (flashCoroutine != null) StopCoroutine(flashCoroutine);
            flashCoroutine = StartCoroutine(HitFlash());
            return false;
        }

        hp -= dmg;

        isInvincible = true;
        iFrameTimer = iFrameTime;

        lastHitDirection = (transform.position - (Vector3)attackerPos).normalized;

        // Knockback
        if (knockbackable) {
            rb.AddForce(lastHitDirection * knockbackStrength, ForceMode2D.Impulse);

            knockbackTimer = knockbackTime;
            state.CurrentState = EnemyState.EnemyStateType.Hit;
            state.IsKnocked = true;
        }
        
        // Flash
        if (flashCoroutine != null)
            StopCoroutine(flashCoroutine);

        flashCoroutine = StartCoroutine(HitFlash());


        // call death if hp <= 0
        if (hp <= 0) {
            Die();
            return true;
        }
        return false;
    }


    // Same hook the two bosses expose, for enemies that owe something on death.
    public System.Action OnDied;

    // death
    private void Die() {
        GameManager.Instance?.CountKill();
        OnDied?.Invoke();

        GetComponentInChildren<LumenDropper>()?.Drop();

        // Killed by fire he is cinders. What is as strong as a boss keeps its own end.
        Collider2D flesh = TryGetComponent(out Flesh drawn) ? drawn.Shape : GetComponent<Collider2D>();
        bool burned = Burning.Blow && startHp <= Strong && Cinders.Leave(sprite, flesh != null ? flesh.bounds : sprite.bounds, lastHitDirection.x);

        if (corpsePrefab != null && !burned) {
            GameObject corpse = Instantiate(corpsePrefab, transform.position, transform.rotation);

            corpse.GetComponent<Corpse>()?.Pop(lastHitDirection);
            corpse.GetComponent<Corpse>()?.Leave(sprite, lastHitDirection, deadPicture);
            if (armour is StuckBeak beak) beak.LieDown(corpse.GetComponent<Corpse>());
        }

        if (persistentObject != null) {
            switch (persistentObject.PersistenceType) {
                case PersistenceType.Temporary:
                    GameManager.Instance.activeRun.temporaryRemoved.Add(persistentObject.Id);
                    break;

                case PersistenceType.Permanent:
                    GameManager.Instance.activeRun.permanentRemoved.Add(persistentObject.Id);
                    GameManager.Instance.MarkDirty();
                    break;
            }
        }

        // Switched off, not destroyed - a rest has to be able to put it back.
        gameObject.SetActive(false);
    }



    // Struck: white at once and thrown back out of his shape, then both fade. At once, because the blow stops the clock
    // in this very frame, and that frozen picture is the one the player sees.
    private IEnumerator HitFlash() {
        float lean = lastHitDirection.x >= 0f ? 0.35f : -0.35f;
        for (float left = 1f; left > 0f; left -= Time.deltaTime / hitFlashTime) {
            mat.SetFloat("_FlashAmount", left);
            mat.SetFloat("_Lean", lean * left);
            yield return null;
        }

        mat.SetFloat("_FlashAmount", 0f);
        mat.SetFloat("_Lean", 0f);
    }
}

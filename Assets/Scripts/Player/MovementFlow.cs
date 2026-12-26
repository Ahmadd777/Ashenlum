using UnityEngine;

// Movement must feel better the further you get: quicker, smoother, more fun to chain.
// Two layers, both read by PlayerMovement.Run every physics step:
//
//   1. Growth: every movement ability owned raises run speed and acceleration a little,
//      so the same corridor feels quicker after each boss.
//   2. Flow: chaining moves in the air (air dash, double jump, wall jump, pogo) builds
//      stacks that raise top speed. Keep moving and it holds; stand still or get hit and it drains.
//
// PlayerMovement adds this at runtime if the prefab does not have it, like EmberForm.
[DisallowMultipleComponent]
public class MovementFlow : MonoBehaviour {
    [Header("Growth (per movement ability owned)")]
    [SerializeField] private float speedPerAbility = 0.06f;
    [SerializeField] private float accelPerAbility = 0.08f;

    // Jumping out of a dash keeps this share of the dash's speed (PlayerMovement.TryDashJump).
    // Grows with abilities too, so the dash-jump gets longer as the game goes on.
    [Header("Momentum carry (dash into jump)")]
    [SerializeField] private float dashCarryBase = 0.55f;
    [SerializeField] private float dashCarryPerAbility = 0.1f;

    [Header("Flow")]
    [SerializeField] private int maxStacks = 5;
    [SerializeField] private float speedPerStack = 0.05f;
    // Slower than this on the ground counts as standing still.
    [SerializeField] private float stillSpeed = 1f;
    // A short stop to line up a jump keeps the flow; a real pause drains it, one stack at a time.
    [SerializeField] private float stillGrace = 0.4f;
    [SerializeField] private float drainInterval = 0.25f;
    // How fast the speed follows a change in stacks, so a new stack eases in instead of snapping.
    [SerializeField] private float blendPerSecond = 1.5f;

    private PlayerState state;
    private PlayerHealth health;
    private PlayerCombat combat;
    private Rigidbody2D rb;

    private int stacks;
    private float stillTime;
    private float nextDrain;
    private float flowMultiplier = 1f;
    private int lastHp = -1;

    public int Stacks => stacks;
    public int MaxStacks => maxStacks;
    public float FlowPercent => maxStacks > 0 ? (float)stacks / maxStacks : 0f;

    public float SpeedMultiplier => (1f + speedPerAbility * AbilitiesOwned) * flowMultiplier;
    public float AccelMultiplier => 1f + accelPerAbility * AbilitiesOwned;
    public float DashCarry => Mathf.Clamp01(dashCarryBase + dashCarryPerAbility * AbilitiesOwned);

    // Counted live from the run, so unlocking, loading and the cheat menu all apply at once.
    private static int AbilitiesOwned {
        get {
            GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
            if (run == null) return 0;

            int n = 0;
            if (run.isDashUnlocked) n++;
            if (run.isDoubleJumpUnlocked) n++;
            if (run.isWallJumpUnlocked) n++;
            return n;
        }
    }

    private void Awake() {
        rb =GetComponent<Rigidbody2D>();
        state = GetComponentInParent<PlayerState>();
        health = GetComponentInParent<PlayerHealth>();
        combat = GetComponentInParent<PlayerCombat>();
    }

    private void OnEnable() {
        if (combat != null) combat.Pogoed += AddStack;
    }

    // Death and respawn start from nothing.
    private void OnDisable() {
        if (combat != null) combat.Pogoed -= AddStack;
        stacks = 0;
        flowMultiplier = 1f;
        lastHp = -1;
    }

    // Into the next scene through a Throat: what he built up is still his on the other side.
    public (int stacks, float pace) Kept => (stacks, flowMultiplier);
    public void Keep((int stacks, float pace) from) {
        stacks = from.stacks;
        flowMultiplier = from.pace;
        stillTime = 0f;
    }

    // Called by PlayerMovement for air dashes, double jumps and wall jumps.
    public void AddStack() {
        if (stacks < maxStacks) stacks++;
        stillTime = 0f;
    }

    private void Update() {
        // A hit breaks the flow: speed is the reward for playing clean.
        if (health != null) {
            int hp = health.CurrentHP;
            if (lastHp >= 0 && hp < lastHp) stacks = 0;
            lastHp = hp;
        }

        TickDrain();

        float target = 1f + speedPerStack * stacks;
        flowMultiplier = Mathf.MoveTowards(flowMultiplier, target, blendPerSecond * Time.deltaTime);
    }

    private void TickDrain() {
        bool still = state != null && state.IsGrounded && rb != null && Mathf.Abs(rb.linearVelocity.x) < stillSpeed;

        if (!still || stacks == 0) {
            stillTime = 0f;
            return;
        }

        stillTime += Time.deltaTime;
        if (stillTime < stillGrace) return;

        if (Time.time >= nextDrain) {
            stacks--;
            nextDrain = Time.time + drainInterval;
        }
    }
}

using System.Collections;
using UnityEngine;
using static PlayerState;

// Movement is what a platformer is judged on, so it gets its own class and its own tuning
// asset. Update reads the world and decides; FixedUpdate applies the forces.
public class PlayerMovement : MonoBehaviour {
    [SerializeField] private PlayerPhysicsData physicsData;

    #region VARIABLES 

    //Components
    public Rigidbody2D rb { get; private set; }
    private SpriteRenderer Sprite;
    public SpriteRenderer Body => Sprite;

    //States
    [SerializeField] private PlayerState state;
    private int facingDir;

    //Player Input
    private PlayerInput input;

    //Timers
    public float LastOnGroundTime { get; private set; }
    public float LastOnWallTime { get; private set; }
    public float LastOnWallRightTime { get; private set; }
    public float LastOnWallLeftTime { get; private set; }
    public float LastPressedJumpTime { get; private set; }
    public float LastPressedDashTime { get; private set; }

    //Ground
    private bool wasGroundedLastFrame;

    // Spaced by distance, not time - a timer ticks the same whether creeping or sprinting.
    [Header("Footsteps")]
    [SerializeField] private float stepDistance = 2.2f;
    private float stepTravelled;

    // What we stand on may be moving. Its speed is added to ours and taken off again before
    // the next step, so running, stopping and turning feel the same on it as on rock.
    private ICarries ride;
    private Collider2D box;
    private bool standing;
    // His speed up or down along ground that leans, and what is more than that: a jump, a blow.
    private float climb;
    // Where he stopped on ground that leans and moves.
    private float stoodAt = float.NaN;
    private const float Thrown = 2.5f;
    // How far his feet hang over ground that leans. His picture is set down by this much.
    public float FootGap { get; private set; }
    private Vector2 carried;
    // How fast the ground under him went up a moment ago.
    private float rode;

    //Jump
    private int jumpNumber;
    // For a moment after the feet leave, the ground box still touches the floor. That is not a landing: it gave a second full jump and let go of the key too late.
    private const float LeavesGround = 0.1f;
    private float airborneUntil;
    public int JumpNumber => jumpNumber;

    //Wall Jump
    private int lastWallJumpDir;
    private float wallJumpTimer;
    private float wallJumpReturnTimer;
    private bool usedWallReturnAssist;
    private float wallJumpRegrabTimer;
    private int wallDir; // -1 = wall on left, 1 = wall on right

    //Dash
    private int dashesLeft;
    private float lastDashTime = -999f;

    // A fast tap releases before the jump applies, so the release is remembered.
    private bool jumpCutQueued;

    // physicsData is shared; a purchase must not write to it.
    private int MaxDashes => physicsData.dashAmount +
        (GameManager.Instance != null ? GameManager.Instance.activeRun.bonusDashes : 0);
    private float dashRefillTimer;
    private Vector2 lastDashDir;
    private EmberForm ember;
    private LightDive dive;
    private Glide glide;
    [Tooltip("How fast a stream of wind takes him along once his wings are open")] [SerializeField] private float windGrip = 75f;
    private PlayerCombat combat;
    // Speed that grows with abilities owned and moves chained (see MovementFlow).
    private MovementFlow flow;
    // Kept so a jump can end the dash early.
    private Coroutine dashRoutine;
    private bool dashFromGround;
    private const float minDashBeforeJump = 0.04f;
    // How long a dash jump holds its speed without the stick (see Run).
    private const float dashJumpCarryTime = 0.3f;
    private float dashJumpCarryTimer;
    // A jump this soon after a dash ends is still a dash jump, carrying the speed it ended with.
    private const float lateDashJumpWindow = 0.12f;
    private float dashEndedAt = -999f;
    private float dashEndSpeed;
    // For tuning and the cheat menu: how many dash jumps this life.
    public int DashJumpCount { get; private set; }

    // Shorter at Kindled light and below (EmberForm), so the HUD and the refill agree.
    private float DashRefillTime =>
        physicsData.dashRefillTime / (ember != null ? Mathf.Max(0.01f, ember.DashRefillRate) : 1f);

    // For the HUD pips.
    public int DashCharges => dashesLeft;
    public int DashChargesMax => MaxDashes;

    public float DashRefillPercent =>
        dashesLeft >= MaxDashes || DashRefillTime <= 0f
            ? 0f
            : Mathf.Clamp01(dashRefillTimer / DashRefillTime);

        
    //Input
    private Vector2 moveInput;
    public Vector2 MoveInput => moveInput; // for External Use


    

    //Checks & Tags
    [Header("Checks")]
    [SerializeField] private Transform _groundCheckPoint;
    [SerializeField] private Vector2 _groundCheckSize = new Vector2(0.49f, 0.03f);
    [Space(5)]
    [SerializeField] private Transform _frontWallCheckPoint;
    [SerializeField] private Transform _backWallCheckPoint;
    [SerializeField] private Vector2 _wallCheckSize = new Vector2(0.5f, 1f);
    
    [Header("Layers & Tags")]
    [SerializeField] private LayerMask _groundLayer;
    #endregion

    // Grounded only, so the shade never lands on a spike.
    public Vector2 LastSafeGround { get; private set; }

    // Other systems react to the dash without reaching into it (EmberForm turns it into a Flare Dash).
    public System.Action<Vector2> DashStarted;
    public System.Action DashEnded;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        Sprite = GetComponent<SpriteRenderer>();
        input = GetComponent<PlayerInput>();

        // Added here so the player prefab does not have to change; add it in the Inspector to tune it.
        if (!TryGetComponent(out ember)) ember = gameObject.AddComponent<EmberForm>();
        if (!TryGetComponent(out flow)) flow = gameObject.AddComponent<MovementFlow>();
        if (!TryGetComponent(out dive)) dive = gameObject.AddComponent<LightDive>();
        if (!TryGetComponent(out RailRider _)) gameObject.AddComponent<RailRider>();
        if (!TryGetComponent(out glide)) glide = gameObject.AddComponent<Glide>();
        if (!TryGetComponent(out PlayerLantern _)) gameObject.AddComponent<PlayerLantern>();
    }
    private void Start() {
        SetGravityScale(physicsData.gravityScale);
        state.IsFacingRight = true;
        LastSafeGround = transform.position;
    }

    // Neither in a jump nor in a dash: what he is doing now goes on by itself in another scene.
    public bool Walks => standing && !state.IsDashing;
    // Up to his chest in water he is slower. The water says so.
    public float Wade { get; set; } = 1f;
    // A gale that pushes him along the floor, in units a second. Whoever makes it takes it back.
    public float Gust { get; set; }
    public (int, float) Pace => flow != null ? flow.Kept : (0, 1f);
    public bool FacesRight => facingDir != -1;

    // Out of a Throat, in the middle of a step or a fall.
    public void Arrive(Vector2 at, Vector2 velocity, Vector2 held, bool right, (int, float) pace) {
        moveInput = held;
        input.Keep(held);
        if (flow != null) flow.Keep(pace);
        rb.position = at;
        rb.linearVelocity = velocity;
        facingDir = right ? 1 : -1;
        state.IsFacingRight = right;
        Sprite.flipX = !right;
        LastSafeGround = at;
    }

    // As if he had just landed: whatever he was in the middle of is over, and he has everything again.
    public void Fresh() {
        if (state.IsDashing) EndDashEarly();
        dashesLeft = MaxDashes;
        jumpNumber = 0;
    }

    // dashesLeft defaults to 0, so without this you spawn with none. Also covers respawn.
    private void OnEnable() {
        dashesLeft = MaxDashes;
        dashRefillTimer = 0f;
        if (combat == null) combat = GetComponentInParent<PlayerCombat>();
        box = GetComponent<Collider2D>();
        if (combat != null) combat.Pogoed += OnPogo;
    }

    // Bouncing off an enemy is a risk taken, so it pays back one dash charge in the air.
    private void OnPogo() {
        if (dashesLeft < MaxDashes) dashesLeft++;
    }

    private void Update() {
        TickTimers();
        ReadInput();

        // On a Light Rail the RailRider moves the body; everything else waits.
        if (IsRiding) {
            SetGravityScale(0);
            UpdateState();
            return;
        }

        CheckCollisions();
        HandleJump();
        HandleDash();
        HandleSlide();
        ApplyGravity();

        TryCutJump();
        TickDashRefill();
        TickFootsteps();
        UpdateState();
    }

    // Every forgiveness window is a countdown, so one place ticks them all down.
    private void TickTimers() {
        LastOnGroundTime -= Time.deltaTime;
        LastOnWallTime -= Time.deltaTime;
        LastOnWallRightTime -= Time.deltaTime;
        LastOnWallLeftTime -= Time.deltaTime;

        LastPressedJumpTime -= Time.deltaTime;
        LastPressedDashTime -= Time.deltaTime;

        wallJumpTimer -= Time.deltaTime;
        wallJumpReturnTimer -= Time.deltaTime;
        wallJumpRegrabTimer -= Time.deltaTime;
        dashJumpCarryTimer -= Time.deltaTime;
    }

    // Read the pad once, turn presses into buffered timers, and face the way we are going.
    private void ReadInput() {
        moveInput = input.Movement;

        // Check If player should be facing left or right
        if (moveInput.x != 0 && !state.IsBusy) {
            facingDir = moveInput.x > 0 ? 1 : -1;
            state.IsFacingRight = facingDir == 1;
        }

        Sprite.flipX = facingDir == -1;


        if (input.JumpPressed) {
            LastPressedJumpTime = physicsData.jumpInputBufferTime;
            jumpCutQueued = false;
        }

        if (input.JumpReleased) {
            jumpCutQueued = true;
        }

        if (input.DashPressed && !dive.TryStart()) {
            LastPressedDashTime = physicsData.dashInputBufferTime;
        }

        state.IsGrounded = LastOnGroundTime > 0f;
    }

    // A wall holds him when he falls. On his way up it may not cost him the jump: a step as high as he can jump must stay one.
    private bool Rises => rb.linearVelocity.y > 0.5f;

    // What are we touching this frame - ground, wall, and are we sliding down it.
    private void CheckCollisions() {
        if (state.CurrentState != PlayerStateType.Dash) {
            //Ground Check
            Collider2D under = Physics2D.OverlapBox(_groundCheckPoint.position, _groundCheckSize, 0, _groundLayer);
            // On his way up through a rope bridge he is not standing on it.
            ride = under != null ? under.GetComponentInParent<ICarries>() : null;
            if (under != null && under.usedByEffector && rb.linearVelocity.y > Mathf.Max(0f, climb, ride != null ? ride.Velocity.y : 0f, rode) + Thrown) { under = null; ride = null; }
            if (Time.time < airborneUntil) { under = null; ride = null; }
            standing = under != null;
            if (under != null) {
                LastOnGroundTime = physicsData.coyoteTime;
                // What moves is gone when he is put back.
                if (ride == null) LastSafeGround = transform.position;
            }


            //Wall Check
            if (wallJumpRegrabTimer <= 0f) {
                bool frontWall = Physics2D.OverlapBox(_frontWallCheckPoint.position, _wallCheckSize, 0, _groundLayer);
                bool backWall = Physics2D.OverlapBox(_backWallCheckPoint.position, _wallCheckSize, 0, _groundLayer);

                RegisterWallCheck(frontWall, _frontWallCheckPoint);
                RegisterWallCheck(backWall, _backWallCheckPoint);

                LastOnWallTime = Mathf.Max(LastOnWallLeftTime, LastOnWallRightTime);
            }

            //Slide Check
            bool pressingIntoWall = (LastOnWallRightTime > 0 && moveInput.x > 0) || (LastOnWallLeftTime > 0 && moveInput.x < 0);

            state.IsSliding = GameManager.Instance.activeRun.isWallJumpUnlocked && LastOnGroundTime <= 0 && LastOnWallTime > 0 && pressingIntoWall && !Rises;
        }
    }

    // Coyote time and the jump buffer both land here: a jump fires if either window is open.
    private void HandleJump() {
        // Detect leaving ground
        if (!state.IsGrounded && wasGroundedLastFrame) {
            jumpNumber = 1; // consume jump
        }

        // Reset jumps when grounded
        if (LastOnGroundTime > 0) {
            jumpNumber = 0;
        }

        // IsGrounded is coyote time, not contact, so it goes true again a frame or two into a
        // jump while still inside the ground box. Rising upward is never a landing.
        if (state.IsGrounded && !wasGroundedLastFrame && rb.linearVelocity.y <= 0.01f)
            SoundManager.Play(SoundId.Land);

        wasGroundedLastFrame = state.IsGrounded;

        // Jump
        if (TryDashJump()) {
            LastPressedJumpTime = 0;
        }
        // Jump and dash pressed together: dash first and keep the jump buffered, so it
        // becomes a dash jump a moment later instead of a jump the dash then flattens.
        else if (LastPressedJumpTime > 0 && CanDash() && GameManager.Instance.activeRun.isDoubleJumpUnlocked) {
        }
        else if (CanWallJump() && LastPressedJumpTime > 0) {
            lastWallJumpDir = -wallDir;
            WallJump(lastWallJumpDir);
            LastPressedJumpTime = 0;
        }
        else if (CanJump() && LastPressedJumpTime > 0) {
            jumpNumber++;
            SoundManager.Play(jumpNumber > 1 ? SoundId.DoubleJump : SoundId.Jump);
            Jump();
            LastPressedJumpTime = 0;
        }
    }

    // Jump out of a dash: the dash ends early and part of its speed carries into the jump
    // (MovementFlow.DashCarry). A jump just after the dash ends still counts, the way coyote
    // time forgives a late jump off a ledge: the dash is too short to hit inside it every time.
    private bool TryDashJump() {
        if (LastPressedJumpTime <= 0) return false;
        if (state.IsAttacking || state.IsUsingAbility) return false;

        // A later move: it comes with the Double Jump, so the opening keeps a plain dash.
        if (!GameManager.Instance.activeRun.isDoubleJumpUnlocked) return false;

        bool inDash = state.IsDashing;
        bool justAfter = !inDash && Time.time - dashEndedAt <= lateDashJumpWindow;
        if (!inDash && !justAfter) return false;

        // Jump and dash pressed together is a dash then a jump, not a dash of zero length.
        if (inDash && Time.time < lastDashTime + minDashBeforeJump) return false;

        // The ground check pauses during a dash, so a dash that left the floor still owns its ground jump.
        bool groundJump = LastOnGroundTime > 0 || dashFromGround;
        int allowedJumps = GameManager.Instance.activeRun.isDoubleJumpUnlocked ? physicsData.jumpAmount : 1;
        if (!groundJump && jumpNumber >= allowedJumps) return false;

        float dashSpeed = inDash ? Mathf.Abs(rb.linearVelocity.x) : dashEndSpeed;
        if (inDash) EndDashEarly();
        dashEndedAt = -999f;

        float carry = flow != null ? flow.DashCarry : 0.5f;
        float runSpeed = physicsData.runMaxSpeed * (flow != null ? flow.SpeedMultiplier : 1f);
        float dir = Mathf.Sign(lastDashDir.x);
        // Never slower than a plain run, whatever the carry is tuned to.
        float vx = dir * Mathf.Max(runSpeed, dashSpeed * carry);
        rb.linearVelocity = new Vector2(vx, rb.linearVelocity.y);

        jumpNumber = groundJump ? 1 : jumpNumber + 1;
        dashFromGround = false;
        dashJumpCarryTimer = dashJumpCarryTime;
        DashJumpCount++;
        SoundManager.Play(jumpNumber > 1 ? SoundId.DoubleJump : SoundId.Jump);
        Jump();
        return true;
    }

    private void EndDashEarly() {
        if (dashRoutine != null) StopCoroutine(dashRoutine);
        dashRoutine = null;

        state.IsDashing = false;
        state.CurrentState = PlayerStateType.Jump;
        DashEnded?.Invoke();
    }

    // Dash the way you are holding, or the way you are facing if you are holding nothing.
    private void HandleDash() {
        if (CanDash()) {
            LastPressedDashTime = 0;

            // If there is horizontal input, dash that way
            if (Mathf.Abs(moveInput.x) > 0.1f) {
                lastDashDir = new Vector2(Mathf.Sign(moveInput.x), 0);
            }
            // Otherwise, dash based on facing direction
            else {
                lastDashDir = state.IsFacingRight ? Vector2.right : Vector2.left;
            }

            state.CurrentState = PlayerStateType.Dash;

            dashRoutine = StartCoroutine(StartDash(lastDashDir));
        }
    }

    // Pressing into a wall in the air is a slide, not a fall.
    private void HandleSlide() {
        if (CanSlide() && ((LastOnWallLeftTime > 0 && moveInput.x < 0) || (LastOnWallRightTime > 0 && moveInput.x > 0)))
            state.CurrentState = PlayerStateType.WallSlide;
    }

    // Falling, hanging at the top of a jump and sliding each want a different gravity.
    private void ApplyGravity() {
        if (state.CurrentState == PlayerStateType.WallSlide) {
            SetGravityScale(0);
        }
        else if (state.CurrentState == PlayerStateType.Dash) {
            SetGravityScale(0);
        }
        else if (glide.Holds(input.JumpHeld)) {
            // In the wind he weighs nothing: Run turns him into it.
            SetGravityScale(glide.InWind ? 0f : physicsData.gravityScale * 0.5f);
            rb.linearVelocity = new Vector2(rb.linearVelocity.x, Mathf.Max(rb.linearVelocity.y, -glide.FallSpeed));
        }
        else if (rb.linearVelocity.y < 0 && moveInput.y < 0) {
            // Holding down asks to be on the ground sooner. The top speed stays the same, so no drop becomes a surprise.
            SetGravityScale(physicsData.gravityScale * Mathf.Max(physicsData.fallGravityMult, 1.8f));
            rb.linearVelocity = new Vector2(rb.linearVelocity.x, Mathf.Max(rb.linearVelocity.y, -physicsData.maxFallSpeed));
        }
        else if ((state.CurrentState == PlayerStateType.Jump || state.CurrentState == PlayerStateType.Fall) && Mathf.Abs(rb.linearVelocity.y) < physicsData.jumpHangTimeThreshold) {
            SetGravityScale(physicsData.gravityScale * physicsData.jumpHangGravityMult);
        }
        else if (rb.linearVelocity.y < 0) {
            //Higher gravity if falling
            SetGravityScale(physicsData.gravityScale * physicsData.fallGravityMult);
            //Caps maximum fall speed, so when falling over large distances we don't accelerate to insanely high speeds
            rb.linearVelocity = new Vector2(rb.linearVelocity.x, Mathf.Max(rb.linearVelocity.y, -physicsData.maxFallSpeed));
        }
        else {
            //Default gravity if standing on a platform or moving upwards
            SetGravityScale(physicsData.gravityScale);
        }
    }

    private void FixedUpdate() {
        if (IsRiding) return;

        // What slows down on its way up does not lose him, unless it is made to throw.
        bool kept = ride != null && !ride.Throws && rode > 0f && rb.linearVelocity.y <= rode + 0.5f;
        bool aboard = ride != null && !state.IsDashing && (kept || rb.linearVelocity.y <= Mathf.Max(0f, ride.Velocity.y) + 0.1f);
        rode = aboard ? ride.Velocity.y : 0f;
        if (state.IsDashing) carried = Vector2.zero;
        rb.linearVelocity -= new Vector2(carried.x, 0f);
        // A jump keeps the ride's speed, so straight up from a moving slab lands on it again.
        if (aboard) carried = ride.Velocity;
        else if (LastOnGroundTime > 0f && ride == null) carried = Vector2.zero;
        else carried = new Vector2(Mathf.MoveTowards(carried.x, 0f, (Mathf.Abs(moveInput.x) > 0.01f ? 20f : 1f) * Time.fixedDeltaTime), 0f);

        //Handle Run
        if ((!state.IsUsingAbility || state.CurrentState == PlayerStateType.Burst) && !state.IsDashing) {
            Run();
        }

        // Going down with it too, or every descent is a row of tiny falls.
        // The body's drag takes its share of every speed, and of this one it must not.
        float held = 1f + rb.linearDamping * Time.fixedDeltaTime;
        rb.linearVelocity = new Vector2(rb.linearVelocity.x + carried.x * held, carried.y < 0f ? Mathf.Min(rb.linearVelocity.y, carried.y) : kept && aboard ? carried.y : rb.linearVelocity.y);

        FollowGround();
        HandleWallJumpReturnAssist();

        //Handle Slide
        if (state.CurrentState == PlayerStateType.WallSlide)
            Slide();
    }

    // Roofs, feathers, hanging bridges. On ground that leans he walks along it, and standing still he stays: his body is a box
    // without friction, so left alone he would hop downhill and creep. On flat ground nothing here does anything.
    private void FollowGround() {
        float was = climb, stood = stoodAt;
        climb = 0f;
        stoodAt = float.NaN;
        FootGap = Mathf.MoveTowards(FootGap, 0f, 4f * Time.fixedDeltaTime);
        if (!standing || state.IsDashing || rb.linearVelocity.y > Mathf.Max(0f, was) + Thrown) return;

        Vector2 feet = _groundCheckPoint.position;
        RaycastHit2D hit = Physics2D.Raycast(feet + Vector2.up * 0.5f, Vector2.down, 1.4f, _groundLayer);
        if (!hit || hit.normal.y > 0.998f || hit.normal.y < 0.6f) return;

        float lean = -hit.normal.x / hit.normal.y, half = box.bounds.extents.x;
        // The corner of the box touches first, so his middle always stands this far over the ground.
        float over = box.bounds.min.y - hit.point.y, rest = half * Mathf.Abs(lean);
        // Two bodies that touch are pushed apart along the lean, and so he would creep down every roof. Ground that breathes does it even more.
        if (carried.x == 0f && Mathf.Abs(moveInput.x) < 0.01f && Mathf.Abs(rb.linearVelocity.x) < 1f) {
            stoodAt = float.IsNaN(stood) ? rb.position.x : stood;
            rb.linearVelocity = new Vector2(Mathf.Clamp((stoodAt - rb.position.x) * 15f, -1f, 1f), rb.linearVelocity.y);
        }
        climb = rb.linearVelocity.x * lean;
        float carry = ride != null ? ride.Velocity.y : 0f;
        rb.linearVelocity = new Vector2(rb.linearVelocity.x, climb + carry - Mathf.Clamp((over - rest) * 18f, -3f, 9f));
        FootGap = Mathf.Clamp(over, 0f, 0.6f);
        SetGravityScale(0f);
    }

    void UpdateState() {
        if (state.IsUsingAbility) {
            return;
        }

        // ACTION STATES
        if (state.IsAttacking) {
            return;
        }

        if (state.IsDashing) {
            state.CurrentState = PlayerStateType.Dash;
            return;
        }

        if (state.IsSliding) {
            state.CurrentState = PlayerStateType.WallSlide;
            return;
        }

        // AIR STATES
        if (LastOnGroundTime <= 0) {
            if (rb.linearVelocity.y > 0.1f)
                state.CurrentState = PlayerStateType.Jump;
            else 
                state.CurrentState = PlayerStateType.Fall;

            return;
        }

        // GROUND STATES
        if (Mathf.Abs(rb.linearVelocity.x) > 0.1f && moveInput.x != 0)
            state.CurrentState = PlayerStateType.Run;
        else
            state.CurrentState = PlayerStateType.Idle;
    }

    #region GENERAL METHODS
    public void SetGravityScale(float scale) {
        rb.gravityScale = scale;
    }

    private void Sleep(float duration) => TimeManager.Hold(this, duration);

    private void OnDisable() {
        TimeManager.Release(this);

        // The dash coroutine dies with a disabled object, leaving IsBusy permanent.
        if (state != null) state.IsDashing = false;
        if (combat != null) combat.Pogoed -= OnPogo;
        IsRiding = false;
    }

    // Light Rails (RailRider). The ride is a dash that does not end on its timer: IsDashing stays
    // on so the Flare Dash keeps burning, the trail stays lit and attacks stay blocked.
    public bool IsRiding { get; private set; }

    public void BeginRide() {
        if (dashRoutine != null) StopCoroutine(dashRoutine);
        dashRoutine = null;
        IsRiding = true;
        state.IsDashing = true;
        SetGravityScale(0);
    }

    // Leaving a rail hands back a dash charge and keeps the speed, like a dash jump.
    // Jumping off resets the air jumps, so a rail can lead into a whole new chain.
    public void EndRide(Vector2 velocity, bool jump) {
        if (!IsRiding) return;
        IsRiding = false;
        state.IsDashing = false;
        state.CurrentState = PlayerStateType.Jump;
        dashEndedAt = -999f;
        rb.linearVelocity = velocity;
        dashJumpCarryTimer = dashJumpCarryTime;
        if (dashesLeft < MaxDashes) dashesLeft++;
        DashEnded?.Invoke();

        if (jump) {
            jumpNumber = 1;
            SoundManager.Play(SoundId.Jump);
            Jump();
        }
    }
    #endregion


    //MOVEMENT METHODS
    #region RUN METHODS
    // Running answers at once, but a lunge, a recoil or a blow taken has to carry him a little: for that long the legs
    // pull no harder than they always did.
    private const float LooseLegs = 6.67f;
    private float looseUntil, helplessUntil;
    public void Carry(float seconds) => looseUntil = Mathf.Max(looseUntil, Time.time + seconds);

    // Thrown up by the place itself (a hole in the lake). He has a dash and his jump in the air again.
    private bool launched;
    public void Launch() {
        launched = true;
        jumpCutQueued = false;
        jumpNumber = 1;
        LastOnGroundTime = 0f;
        dashesLeft = MaxDashes;
    }

    // Struck: for this long the keys do nothing.
    public void Stagger(float seconds) { helplessUntil = Time.time + seconds; Carry(seconds); }

    private void Run() {
        if (Time.time < helplessUntil) return;
        if (glide.Gliding && glide.InWind) {
            Vector2 with = glide.Wind + new Vector2(moveInput.x * physicsData.runMaxSpeed * 0.65f, 0f);
            rb.linearVelocity = Vector2.MoveTowards(rb.linearVelocity, with, windGrip * Time.fixedDeltaTime);
            return;
        }

        //Calculate the direction we want to move in and our desired velocity
        float speedMult = flow != null ? flow.SpeedMultiplier : 1f;
        float targetSpeed = moveInput.x * physicsData.runMaxSpeed * speedMult * Wade + Gust;


        //Gets an acceleration value based on if we are accelerating (includes turning)
        float accelRate = (Mathf.Abs(targetSpeed) > 0.01f) ? physicsData.runAccelAmount : physicsData.runDeccelAmount;

        // Quicker to start and stop as the player grows, so extra speed never feels floaty.
        if (flow != null) accelRate *= flow.AccelMultiplier;
        if (Time.time < looseUntil) accelRate = Mathf.Min(accelRate, LooseLegs);

        if (wallJumpTimer > 0f)
            accelRate *= physicsData.wallJumpRunLerp;

        // Just after a dash jump the carried speed is kept even with the stick let go;
        // only pushing the other way slows it.
        if (dashJumpCarryTimer > 0f && LastOnGroundTime <= 0f
            && !(Mathf.Abs(moveInput.x) > 0.01f && Mathf.Sign(moveInput.x) != Mathf.Sign(rb.linearVelocity.x))) {
            accelRate = 0;
        }

        //Conserve Momentum
        if (physicsData.doConserveMomentum && Mathf.Abs(rb.linearVelocity.x) > Mathf.Abs(targetSpeed) && Mathf.Sign(rb.linearVelocity.x) == Mathf.Sign(targetSpeed) && Mathf.Abs(targetSpeed) > 0.01f && LastOnGroundTime < 0) {
            accelRate = 0;
        }

        float newVelX = Mathf.Lerp(rb.linearVelocity.x, targetSpeed, accelRate * Time.fixedDeltaTime);

        rb.linearVelocity = new Vector2(newVelX, rb.linearVelocity.y);
    }
    #endregion

    #region JUMP METHODS

    // Normal jump
    private void Jump() {
        //Ensures we can't call Jump multiple times from one press
        LastPressedJumpTime = 0;
        LastOnGroundTime = 0;
        airborneUntil = Time.time + LeavesGround;

        float force = physicsData.jumpForce;

        if (jumpNumber > 1) {
            force *= 0.8f;
            if (flow != null) flow.AddStack();
        }

        rb.linearVelocity = new Vector2(rb.linearVelocity.x, rb.linearVelocity.y * 0.2f);

        rb.AddForce(Vector2.up * force, ForceMode2D.Impulse);
    }

    // Every frame, not on the release event - the release can arrive before the jump.
    private void TryCutJump() {
        // Something else threw him up: that is not for his finger to stop.
        if (launched) {
            if (rb.linearVelocity.y > 0f) { jumpCutQueued = false; return; }
            launched = false;
        }
        if (!jumpCutQueued) return;

        if (rb.linearVelocity.y <= 0f) {
            // Already falling, nothing to cut.
            if (LastOnGroundTime > 0) jumpCutQueued = false;
            return;
        }

        if (jumpNumber != 1 || wallJumpTimer > 0f) return;

        rb.linearVelocity = new Vector2(rb.linearVelocity.x,
                                        rb.linearVelocity.y * physicsData.jumpCutMultiplier);
        jumpCutQueued = false;
    }


    // Wall jump
    private void WallJump(int dir) {
        LastPressedJumpTime = 0;
        LastOnGroundTime = 0;
        LastOnWallTime = 0;
        LastOnWallRightTime = 0;
        LastOnWallLeftTime = 0;


        wallJumpTimer = physicsData.wallJumpTime;
        wallJumpRegrabTimer = physicsData.wallJumpRegrabDelay;
        wallJumpReturnTimer = physicsData.wallJumpTime + physicsData.wallJumpReturnWindow;
        usedWallReturnAssist = false;
        lastWallJumpDir = dir;
        jumpNumber = 1;

        state.IsSliding = false;
        state.CurrentState = PlayerStateType.Jump;

        if (flow != null) flow.AddStack();

        float xForce = Mathf.Abs(physicsData.wallJumpForce.x) * dir;
        rb.linearVelocity = new Vector2(xForce, physicsData.wallJumpForce.y);
    }

    private void RegisterWallCheck(bool hitWall, Transform checkPoint) {
        if (!hitWall) return;

        if (checkPoint.position.x > transform.position.x) {
            LastOnWallRightTime = physicsData.coyoteTime;
            wallDir = 1;
        }
        else {
            LastOnWallLeftTime = physicsData.coyoteTime;
            wallDir = -1;
        }
    }

    private void HandleWallJumpReturnAssist() {
        if (usedWallReturnAssist) return;
        if (wallJumpTimer > 0f) return;
        if (wallJumpReturnTimer <= 0f) return;
        if (LastOnGroundTime > 0f) return;

        int returnDir = -lastWallJumpDir;

        if (returnDir > 0 && moveInput.x <= 0.1f) return;
        if (returnDir < 0 && moveInput.x >= -0.1f) return;

        usedWallReturnAssist = true;

        float yVel = Mathf.Max(rb.linearVelocity.y, physicsData.wallJumpReturnMinY);
        rb.linearVelocity = new Vector2(returnDir * physicsData.wallJumpReturnSpeed, yVel);
    }

    #endregion

    #region DASH METHODS
    //Dash Coroutine
    private IEnumerator StartDash(Vector2 dir) {
        state.IsDashing = true;
        SoundManager.Play(SoundId.Dash);

        dashesLeft--;
        lastDashTime = Time.time;

        dashFromGround = LastOnGroundTime > 0f;

        // Air dashes only: dashing back and forth on the floor is not a chain.
        if (flow != null && !dashFromGround) flow.AddStack();
        float gScale = physicsData.gravityScale;

        rb.linearVelocity = Vector2.zero;
        
        rb.AddForce(dir * physicsData.dashSpeed, ForceMode2D.Impulse);
        DashStarted?.Invoke(dir);

        float startTime = Time.time;

        while (Time.time - startTime <= physicsData.dashTime) {
            yield return null;
        }

        //Dash over
        dashEndedAt = Time.time;
        dashEndSpeed = Mathf.Abs(rb.linearVelocity.x);
        dashRoutine = null;
        state.IsDashing = false;
        DashEnded?.Invoke();
    }

    // One charge at a time, never in parallel.
    private void TickFootsteps() {
        // The bank spaces these out, so asking every frame is fine.
        if (state.CurrentState == PlayerStateType.WallSlide) SoundManager.Play(SoundId.WallSlide);

        bool walking = state.IsGrounded
                       && !state.IsBusy
                       && Mathf.Abs(moveInput.x) > 0.1f
                       && Mathf.Abs(rb.linearVelocity.x) > 0.5f;

        if (!walking) {
            // Primed, so the first step lands as you start moving.
            stepTravelled = stepDistance;
            return;
        }

        stepTravelled += Mathf.Abs(rb.linearVelocity.x) * Time.deltaTime;
        if (stepTravelled < stepDistance) return;

        stepTravelled = 0f;
        SoundManager.Play(SoundId.Footstep);
    }

    private void TickDashRefill() {
        if (dashesLeft > MaxDashes) dashesLeft = MaxDashes;

        // Counts during the dash too, or the real gap is dashTime + dashRefillTime.
        if (dashesLeft >= MaxDashes) {
            dashRefillTimer = 0f;
            return;
        }

        // In the air the charge waits for a floor or a wall, so dashes cannot be chained
        // forever across a gap. A pogo is the one way to earn one back mid-air (OnPogo).
        bool touching = LastOnGroundTime > 0 || LastOnWallTime > 0;
        if (!touching && !state.IsDashing) return;

        float refillTime = DashRefillTime;
        dashRefillTimer += Time.deltaTime;
        if (dashRefillTimer < refillTime) return;

        // Carries the overshoot, so the second charge is not a frame slower.
        dashRefillTimer -= refillTime;
        dashesLeft++;
    }
    #endregion

    #region OTHER MOVEMENT METHODS
    private void Slide() {

        float speedDif = physicsData.slideSpeed - rb.linearVelocity.y;
        float movement = speedDif * physicsData.slideAccel;
        movement = Mathf.Clamp(movement, -Mathf.Abs(speedDif) * (1 / Time.fixedDeltaTime), Mathf.Abs(speedDif) * (1 / Time.fixedDeltaTime));

        rb.AddForce(movement * Vector2.up);
    }
    #endregion


    #region CHECK METHODS

    private bool CanJump() {
        int allowedJumps = GameManager.Instance.activeRun.isDoubleJumpUnlocked ? physicsData.jumpAmount : 1;
        return (LastOnGroundTime > 0 || jumpNumber < allowedJumps)
            // Not IsBusy: a blow must not swallow the jump pressed with it.
            && !state.IsDashing && !state.IsUsingAbility && state.CurrentState != PlayerStateType.Dead;
    }

    private bool CanWallJump() {
        if (!GameManager.Instance.activeRun.isWallJumpUnlocked) return false;
        if (wallJumpRegrabTimer > 0f) return false;

        return LastPressedJumpTime > 0 && LastOnWallTime > 0 && LastOnGroundTime <= 0 && !state.IsBusy;
    }
    private bool CanDash() {
       
        if (!GameManager.Instance.activeRun.isDashUnlocked) return false;

        // Separate from the refill, or two charges chain with no gap.
        if (Time.time < lastDashTime + physicsData.dashCooldown) return false;

        return !state.IsBusy && dashesLeft > 0 && LastPressedDashTime > 0;

    }

    public bool CanSlide() {
        if (!GameManager.Instance.activeRun.isWallJumpUnlocked) return false;

        if (LastOnWallTime > 0 && !Rises && state.CurrentState != PlayerStateType.Jump && state.CurrentState != PlayerStateType.Dash && LastOnGroundTime <= 0)
            return true;
        else
            return false;
    }
    #endregion

    #region EDITOR METHODS
    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.green;
        Gizmos.DrawWireCube(_groundCheckPoint.position, _groundCheckSize);
        Gizmos.color = Color.blue;
        Gizmos.DrawWireCube(_frontWallCheckPoint.position, _wallCheckSize);
        Gizmos.DrawWireCube(_backWallCheckPoint.position, _wallCheckSize);
    }
    #endregion
}
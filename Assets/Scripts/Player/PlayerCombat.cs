using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using static PlayerHealth;
using static PlayerState;

public class PlayerCombat : MonoBehaviour {
    [Header("References")]
    private Rigidbody2D rb;
    private PlayerInput input;
    [SerializeField] private PlayerMovement movement;
    [SerializeField] private PlayerState state;
    [SerializeField] private PlayerHealth health;
    [SerializeField] private Collider2D attackColliderRight;
    [SerializeField] private Collider2D attackColliderLeft;
    [SerializeField] private Collider2D attackColliderUp;
    [SerializeField] private Collider2D attackColliderDown;
    [SerializeField] private Transform attackPointRight;
    [SerializeField] private Transform attackPointLeft;
    [SerializeField] private Transform attackPointUp;
    [SerializeField] private Transform attackPointDown;
    [SerializeField] private GameObject slashPrefab;
    [SerializeField] private EffectSpawner effectSpawner;


    [Header("Settings")]
    private int damage = 2;
    [SerializeField] private int highDamage = 2;
    [SerializeField] private int midDamage = 3;
    [SerializeField] private int lowDamage = 5;
    // The asset, not a copy of its number: the shop's description and the damage the player
    // actually deals came from two separate fields and had already drifted apart.
    [SerializeField] private StrengthUpgrade strength;
    [Space(2)]
    [SerializeField] private float attackCooldown = 0.2f;
    [SerializeField] private float attackDuration = 0.1f;
    [SerializeField] private float attackSpeed = 1f;

    // Same direction as the damage tiers above.
    [Header("Stability - hitbox size")]
    [SerializeField] private float highSize = 1f;
    [SerializeField] private float midSize = 1.1f;
    [SerializeField] private float lowSize = 1.25f;

    // Gap between swings only; attackDuration stays fixed.
    [Header("Stability - swing rate")]
    [SerializeField] private float highRate = 1f;
    [SerializeField] private float midRate = 1.1f;
    [SerializeField] private float lowRate = 1.2f;

    // Visual only, on top of the hitbox size.
    [Header("Stability - slash look")]
    [SerializeField] private float midSlashGrow = 1.05f;
    [SerializeField] private float lowSlashGrow = 1.12f;
    [SerializeField] private Color midSlashTint = Color.white;
    [SerializeField] private Color lowSlashTint = Color.white;

    // The hitbox is live for 0.1s, too short to judge by eye.
    [SerializeField] private bool drawHitboxGizmo = true;
    [Space(2)]
    [SerializeField] private float recoilForceX = 5f;
    [SerializeField] private float recoilForceY = 2f;
    [SerializeField] private float pogoForce = 15f;
    [Space(2)]
    [Tooltip("Seconds the game stands still: whole, cracked, burning")]
    [SerializeField] private float[] hitPauses = { 0.03f, 0.04f, 0.05f };
    [SerializeField] private float[] killPauses = { 0.06f, 0.07f, 0.09f };

    [Header("Camera Shake")]
    [SerializeField] private float hitShakeDuration = 0.04f;
    [Tooltip("Whole, cracked, burning. A kill shakes by one more")] [SerializeField] private float[] hitShakes = { 1f, 2f, 3.5f };
    [SerializeField] private float hitShakeFrequency = 2f;

    [SerializeField] private float killShakeDuration = 0.08f;
    [SerializeField] private float killShakeFrequency = 2.5f;

    [Header("Layers")]
    [SerializeField] private LayerMask groundLayer;
    [SerializeField] private LayerMask enemyLayer;
    [SerializeField] private LayerMask breakableLayer;
    [SerializeField] private LayerMask spikeLayer;

    private float lastAttackTime;
    private ContactFilter2D filter;
    private ContactFilter2D gfilter;
    private Collider2D[] results = new Collider2D[32];


    private HashSet<IDamageable> hitDamageables = new();

    // Enemies, breakables and spikes - what any player attack can touch. EmberForm reuses it.
    public ContactFilter2D HitFilter => filter;
    public LayerMask GroundLayer => groundLayer;

    // Every swing, hit or miss, with the centre of the hitbox. EmberForm lights the ground from it.
    public System.Action<Vector2> Swung;

    // A down-strike bounced off something. MovementFlow counts it as a chained move.
    public System.Action Pogoed;

    private AttackType currentAttackType;
    private int attackDir;

    // Absolute, never multiplied onto the current scale, so swings cannot compound.
    private Transform[] attackScalers;
    private Vector3[] attackBaseScales;
    private Vector3[] attackBasePositions;

    // An enemy cannot be hurt for 0.1s after a hit, so swinging faster than this only wastes hits.
    // Speed past the limit is paid out as damage instead.
    [SerializeField] private float shortestGap = 0.125f;
    private float SpeedToSpare => Mathf.Max(1f, shortestGap / WantedCooldown);
    private float CooldownNow => Mathf.Max(shortestGap, WantedCooldown);

    private float WantedCooldown => attackCooldown / (attackSpeed * RateFor(Stability) * (Held != null ? Held.rate : 1f) * SwiftEmber);

    private static GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;

    // Null is the blade: every field below then keeps its own number.
    private static Weapon Held => Run != null ? Run.equippedWeapon : null;

    // What the shop's strength adds to any blow of his.
    public int StrengthBonus => Run != null && strength != null ? Run.strengthLevel * strength.damagePerLevel : 0;

    private float SwiftEmber {
        get {
            float worn = Run != null ? Run.Worn(TalismanType.SwiftEmber) : 0f;
            if (worn <= 0f) return 1f;
            return Stability == StabilityState.Low ? 1f + worn : Stability == StabilityState.High ? 0.9f : 1f;
        }
    }

    private WeaponView view;
    private PixelHero dots;
    private bool drawing;

    // The katana's blow is ready. WeaponView shows it, so the player never has to count.
    public bool DrawReady => Held != null && Held.drawDelay > 0f && Time.time >= lastAttackTime + Held.drawDelay * (Stability == StabilityState.Low ? 0.8f : 1f);

    private float dashEndedAt = -10f;
    private float lastHitAt = -10f;
    private int chainCount;

    private void OnEnable() { if (movement != null) movement.DashEnded += OnDashEnded; }
    private void OnDisable() { if (movement != null) movement.DashEnded -= OnDashEnded; }
    private void OnDashEnded() => dashEndedAt = Time.time;

    private StabilityState Stability => health.CurrentStabilityState;

    public StabilityState CurrentStability => Stability;
    public float CurrentAttackScale => SizeFor(Stability);
    public float CurrentCooldown => CooldownNow;

    private void Awake() {
        // Disable Colliders on start
        attackColliderRight.enabled = false;
        attackColliderLeft.enabled = false;
        attackColliderUp.enabled = false;
        attackColliderDown.enabled = false;

        attackScalers = new[] {
            attackColliderRight.transform, attackColliderLeft.transform,
            attackColliderUp.transform,    attackColliderDown.transform
        };

        attackBaseScales = new Vector3[attackScalers.Length];
        attackBasePositions = new Vector3[attackScalers.Length];

        for (int i = 0; i < attackScalers.Length; i++) {
            attackBaseScales[i] = attackScalers[i].localScale;
            attackBasePositions[i] = attackScalers[i].localPosition;
        }

        filter = new ContactFilter2D();
        filter.SetLayerMask(enemyLayer | breakableLayer | spikeLayer);
        filter.useTriggers = true;

        gfilter = new ContactFilter2D();
        gfilter.SetLayerMask(groundLayer);
        gfilter.useTriggers = false;

        rb = GetComponent<Rigidbody2D>();
        input = GetComponent<PlayerInput>();
    }

    // Start, not Awake: PlayerMovement finds the picture in its own Awake.
    private void Start() {
        if (PixelWorld.Here) {
            dots = PixelHero.Attach(movement.Body, state);
            CutToTheArc();
            return;
        }
        // First: it changes what he is drawn with, and the arms take the same.
        HeroFire.Attach(movement.Body, state);
        HeroBody.Attach(movement.Body, state);
        view = WeaponView.Attach(movement.Body, this, state);
    }

    // The blow as it is drawn, in units from his middle, a little over its rim. Four boxes from before the pixel art missed everything above his head,
    // where half of the arc is, and reached a whole unit further down than the blade.
    private static readonly Vector2[] ArcAhead = { new(-0.5f, 0.9f), new(-0.3f, 1.9f), new(0.4f, 2.25f), new(1.2f, 2.1f), new(1.9f, 1.65f), new(2.4f, 0.95f), new(2.6f, 0.1f), new(2.55f, -0.5f), new(2.4f, -0.72f), new(-0.2f, -0.72f) };
    private static readonly Vector2[] ArcUp = { new(-1.8f, 0.4f), new(-1.65f, 1.4f), new(-1f, 2.2f), new(0f, 2.5f), new(1f, 2.2f), new(1.65f, 1.4f), new(1.8f, 0.4f) };
    private static readonly Vector2[] ArcDown = { new(-1.8f, 0f), new(-1.6f, -1f), new(-1f, -1.65f), new(0f, -1.9f), new(1f, -1.65f), new(1.6f, -1f), new(1.8f, 0f) };

    private void CutToTheArc() {
        for (int i = 0; i < attackScalers.Length; i++) {
            var blade = attackScalers[i].GetComponent<PolygonCollider2D>();
            if (blade == null) continue;
            Vector3 his = attackScalers[i].parent.lossyScale;
            Vector2[] arc = i < 2 ? ArcAhead : i == 2 ? ArcUp : ArcDown;
            var points = new Vector2[arc.Length];
            for (int k = 0; k < arc.Length; k++) points[k] = new Vector2(arc[k].x * (i == 1 ? -1f : 1f) / his.x, arc[k].y / his.y);
            blade.pathCount = 1;
            blade.offset = Vector2.zero;
            blade.SetPath(0, points);
            attackScalers[i].localRotation = Quaternion.identity;
            attackBaseScales[i] = Vector3.one;
            attackBasePositions[i] = Vector3.zero;
        }
    }

    private enum AttackType {
        Side,
        Up,
        Down
    }

    private const float AskedFor = 0.12f;
    private float askedAt = -1f;

    // This swing already threw him back, off a body or off a wall.
    private bool struck, rang;

    private void Update() {
        float cooldown = CooldownNow;

        // A press a moment too early is meant, not lost.
        if (input.AttackPressed) askedAt = Time.time;

        if (Time.time - askedAt <= AskedFor && Time.time >= lastAttackTime + cooldown && !state.IsBusy) {
            askedAt = -1f;
            drawing = DrawReady;
            lastAttackTime = Time.time;
            StartCoroutine(DoAttack());
        }
    }


    private IEnumerator DoAttack() {
        attackDir = state.IsFacingRight ? 1 : -1;

        // Not scaled by stability: the window to land a hit never shrinks.
        float active = attackDuration / attackSpeed;
        // As long as the arc is seen.
        if (dots != null) active = Mathf.Min(PixelHero.BlowTime, CooldownNow - 0.04f);

        var (activeCollider, attackType) = GetAttackData();

        currentAttackType = attackType;

        state.IsAttacking = true;
        state.CurrentState = GetStateFromAttack(attackType);

        hitDamageables.Clear();
        struck = rang = false;

        switch (health.CurrentStabilityState) {
            case StabilityState.High:
                damage = highDamage; // damage = 2
                break;

            case StabilityState.Mid:
                damage = midDamage; // damage = 3
                break;

            case StabilityState.Low:
                damage = lowDamage; // damage = 5
                break;
        }

        damage += StrengthBonus;

        Weapon weapon = Held;
        bool lunging = weapon != null && attackType == AttackType.Side && Time.time < dashEndedAt + weapon.lungeWindow;
        float weight = SpeedToSpare * (weapon == null ? 1f : weapon.damage * (lunging ? weapon.lungeDamage : 1f) * (drawing ? weapon.drawDamage : 1f));
        // Half rounds up: the engine's own rounding sends 2.5 to 2.
        damage = Mathf.Max(1, Mathf.FloorToInt(damage * weight + 0.5f));
        if (lunging) { rb.linearVelocity = new Vector2(attackDir * weapon.lungeSpeed, rb.linearVelocity.y); movement.Carry(0.25f); }

        if (drawing && attackType == AttackType.Side) { rb.linearVelocity = new Vector2(attackDir * weapon.drawStep, rb.linearVelocity.y); movement.Carry(0.25f); }

        // Per swing, so healing, resting and loading all resolve with no wiring.
        ApplyAttackSize(SizeFor(Stability));

        // The screen shakes when something was hit, never for a swing through air: a shake has to mean contact.

        SoundManager.Play(drawing ? SoundId.DrawCut : weapon != null ? weapon.swing : SoundId.Attack);

        float aim = attackType == AttackType.Up ? 90f : attackType == AttackType.Down ? -90f : 0f;
        // In dots the arc is part of his picture.
        if (dots != null) dots.Swing(aim, weapon != null ? weapon.Id : null, drawing);
        else {
            SpawnSlash(attackType);
            view.Swing(aim, drawing);
        }
        activeCollider.enabled = true;

        ProcessAttackHit(activeCollider, attackType);
        if (Stability == StabilityState.Low) {
            bool spear = weapon != null && weapon.lanceLength > 0f;
            if (dots != null) {
                // The spear throws further and harder: there the fire is only the picture of its first four units.
                float tip = FireTongue.Throw(transform, Way(attackType), dots.Blow, weapon != null ? weapon.Id : null, drawing && attackType == AttackType.Side, struck, !spear, groundLayer, filter, hitDamageables);
                if (spear) ThrowLance(weapon, activeCollider, attackType, tip + FireTongue.Length);
            } else if (spear) ThrowLance(weapon, activeCollider, attackType, 0f);
        }
        if (drawing && weapon.drawEcho > 0f && Stability == StabilityState.Low) StartCoroutine(Echo(activeCollider.bounds, damage * weapon.drawEcho));
        Swung?.Invoke(dots != null && attackType == AttackType.Side ? (Vector2)transform.position + Vector2.right * (attackDir * 1.4f * Reach) : activeCollider.bounds.center);

        // Looked at every step while the blade is out, so what steps into the swing is hit as well.
        for (float until = Time.time + active; Time.time < until;) {
            yield return new WaitForFixedUpdate();
            ProcessAttackHit(activeCollider, attackType);
        }

        activeCollider.enabled = false;
        state.IsAttacking = false;
    }

    private float SizeFor(StabilityState s) =>
        s == StabilityState.High ? highSize : s == StabilityState.Mid ? midSize : lowSize;

    private float RateFor(StabilityState s) =>
        s == StabilityState.High ? highRate : s == StabilityState.Mid ? midRate : lowRate;

    private void ApplyAttackSize(float scale) {
        if (attackScalers == null) return;

        // Position scales too, so the arrangement grows outward instead of in place.
        // The offsets already point the right way, so one multiply covers all four.
        float reach = Reach, width = Held != null ? Held.width : 1f;
        for (int i = 0; i < attackScalers.Length; i++) {
            if (attackScalers[i] == null) continue;

            // The first two boxes point sideways, the last two up and down.
            var shape = i < 2 ? new Vector3(reach, width, 1f) : new Vector3(width, reach, 1f);
            attackScalers[i].localScale = Vector3.Scale(attackBaseScales[i], shape) * scale;
            attackScalers[i].localPosition = attackBasePositions[i] * (scale * reach);
        }

        // Overlap runs later this frame, and physics only refreshes shapes on its own step.
        Physics2D.SyncTransforms();
    }

    // Current tier, not the last swing's size. White High, yellow Mid, red Low.
    private void OnDrawGizmos() {
        if (!drawHitboxGizmo || health == null) return;

        StabilityState tier = Stability;
        float scale = SizeFor(tier);

        Gizmos.color = tier == StabilityState.High ? Color.white
                     : tier == StabilityState.Mid  ? Color.yellow
                     : Color.red;

        DrawHitbox(attackColliderRight, scale, 0);
        DrawHitbox(attackColliderLeft,  scale, 1);
        DrawHitbox(attackColliderUp,    scale, 2);
        DrawHitbox(attackColliderDown,  scale, 3);
    }

    private void DrawHitbox(Collider2D col, float scale, int index) {
        if (col == null) return;

        Transform t = col.transform;

        // Base values: the transform still holds the last swing's size and position.
        bool cached = attackBaseScales != null && index < attackBaseScales.Length;

        Vector3 baseScale = cached ? attackBaseScales[index] : t.localScale;
        Vector3 localPos = (cached ? attackBasePositions[index] : t.localPosition) * scale;

        Vector3 worldPos = t.parent != null ? t.parent.TransformPoint(localPos) : localPos;

        Gizmos.matrix = Matrix4x4.TRS(worldPos, t.rotation, baseScale * scale);

        if (col is PolygonCollider2D poly && poly.points.Length > 1) {
            Vector2[] p = poly.points;
            for (int i = 0; i < p.Length; i++)
                Gizmos.DrawLine(p[i] + poly.offset, p[(i + 1) % p.Length] + poly.offset);
        }
        else if (col is BoxCollider2D box) {
            Gizmos.DrawWireCube(box.offset, box.size);
        }

        Gizmos.matrix = Matrix4x4.identity;
    }

    // Process the attack
    private void ProcessAttackHit(Collider2D activeCollider, AttackType attackType) {
        int count = activeCollider.Overlap(filter, results);

        for (int i = 0; i < count; i++) {
            if (results[i].transform.root == transform)
                continue;
            if (!Flesh.Counts(results[i])) continue;

            IDamageable damageable = results[i].GetComponentInParent<IDamageable>();

            if (damageable != null && !hitDamageables.Contains(damageable)) {
                hitDamageables.Add(damageable);

                // Once a swing, however many it touched.
                bool blow = !struck && CountChain();
                int dealt = blow ? Mathf.RoundToInt(damage * Held.chainDamage) : damage;
                // Spark, pause and shake say "you are hurting it". What he cannot hurt yet answers by itself.
                bool deaf = damageable is LampSleeper { Cold: true };
                bool burns = dots != null && Stability == StabilityState.Low, destroyed;
                Burning.Blow = burns;
                try { destroyed = damageable.TakeDamage(dealt, transform.position); }
                finally { Burning.Blow = false; }
                if (deaf) {
                    if (!struck) ApplyRecoil(attackType, damageable);
                    struck = true;
                    continue;
                }

                // The right moment always sounds and shines the same, also when it kills.
                bool twice = damageable is EnemyHealth && StuckBeak.DoubleFrame == Time.frameCount;
                SoundManager.Play(twice ? SoundId.HitDouble : destroyed ? SoundId.Kill : SoundId.HitDealt);

                Transform hitTransform = ((MonoBehaviour)damageable).transform;

                // In dots the light stands where the blade met the body, not at its feet.
                if (dots != null) {
                    Vector2 wound = results[i].ClosestPoint(activeCollider.bounds.center);
                    // The right moment looks the same in every state.
                    if (burns && !twice) Burning.Burst(wound, Way(attackType), false);
                    else PixelSpark.Show(wound, state.IsFacingRight, attackType != AttackType.Side, twice);
                    if (burns && !destroyed) Burning.On(damageable as EnemyHealth, results[i], 2);
                }
                else effectSpawner.SpawnHitEffect( hitTransform.position, attackType != AttackType.Side  );
                if (blow) FinishChain(hitTransform.position);
                // Once a swing: under the blow, in the same frame.
                if (!struck && Stability == StabilityState.Mid) SoundManager.Play(SoundId.HitUnder);

                if (!struck) {
                    TimeManager.Instance.HitStop((destroyed ? killPauses : hitPauses)[Tier]);

                    ShakeHit(destroyed);

                    ApplyRecoil(attackType, damageable);

                    struck = true;
                }
            }
        }

        // The arc reaches over his head and down to the floor. Only a wall in front of him throws him back.
        float tip = 2.6f * Reach * SizeFor(Stability);
        int groundHits = dots == null ? activeCollider.Overlap(gfilter, results)
            : Physics2D.OverlapBox((Vector2)transform.position + Vector2.right * (attackDir * tip * 0.5f), new Vector2(tip, 1.2f), 0f, gfilter, results);

        for (int i = 0; i < groundHits; i++) {
            if (results[i].transform.root == transform)
                continue;

            if (currentAttackType == AttackType.Down || currentAttackType == AttackType.Up)
                continue;

            if (!struck && !rang) {
                ApplyWallRecoil();
                rang = true;
            }
        }

}


    // WEAPON HABITS

    private float Reach => Held == null ? 1f : Held.reach * (drawing ? Held.drawReach : 1f);

    // The cut that already happened, happening. Its line hangs in the air first.
    private IEnumerator Echo(Bounds area, float dmg) {
        Vector2 half = new Vector2(area.extents.x, area.extents.y * 0.25f);
        LightFlash.Streak((Vector2)area.center - half, (Vector2)area.center + half, 0.12f, lowSlashTint);
        yield return new WaitForSeconds(0.28f);
        LightFlash.Streak((Vector2)area.center - half, (Vector2)area.center + half, 0.7f, lowSlashTint);
        foreach (Collider2D c in Physics2D.OverlapBoxAll(area.center, area.size, 0f, filter.layerMask)) {
            if (c.transform.root == transform) continue;
            c.GetComponentInParent<IDamageable>()?.TakeDamage(Mathf.Max(1, Mathf.RoundToInt(dmg)), transform.position);
        }
    }

    // True on the hit that completes the chain. Too slow, and it starts over.
    private bool CountChain() {
        if (Held == null || Held.chain <= 0) return false;

        chainCount = Time.time <= lastHitAt + Held.chainGap ? chainCount + 1 : 1;
        lastHitAt = Time.time;
        if (chainCount < Held.chain) return false;

        chainCount = 0;
        return true;
    }

    private void FinishChain(Vector2 at) {
        bool ember = Stability == StabilityState.Low && Held.emberBlast > 0f;
        LightFlash.Ring(at, ember ? Held.emberBlast : 1f, 0.35f, lowSlashTint);
        if (ember) Strike(Physics2D.OverlapCircleAll(at, Held.emberBlast, filter.layerMask), damage);
    }

    // Light keeps going where the spear stops, through everything but rock.
    private Vector2 Way(AttackType type) => type == AttackType.Up ? Vector2.up : type == AttackType.Down ? Vector2.down : Vector2.right * attackDir;

    private void ThrowLance(Weapon weapon, Collider2D box, AttackType type, float seenFrom) {
        SoundManager.Play(SoundId.Lance);
        Vector2 dir = Way(type);
        float tip = type == AttackType.Side ? box.bounds.extents.x : box.bounds.extents.y;
        Vector2 from = dots != null ? (Vector2)transform.position + dir * tip : box.bounds.center;

        RaycastHit2D wall = Physics2D.Raycast(from, dir, tip + weapon.lanceLength, groundLayer);
        float length = wall.collider != null ? wall.distance : tip + weapon.lanceLength;
        Vector2 size = type == AttackType.Side ? new Vector2(length, 0.7f) : new Vector2(0.7f, length);

        if (seenFrom <= 0f) LightFlash.Streak(from, from + dir * length, 0.5f, lowSlashTint);
        else if (seenFrom < tip + length) LightFlash.Streak((Vector2)transform.position + dir * seenFrom, from + dir * length, 0.5f, lowSlashTint);
        Strike(Physics2D.OverlapBoxAll(from + dir * length * 0.5f, size, 0f, filter.layerMask), Mathf.Max(1, Mathf.RoundToInt(damage * weapon.lanceDamage)));
    }

    // Whatever the swing itself already touched is left alone.
    private void Strike(Collider2D[] found, int dmg) {
        foreach (Collider2D c in found) {
            if (c.transform.root == transform) continue;
            IDamageable target = c.GetComponentInParent<IDamageable>();
            if (target != null && hitDamageables.Add(target)) target.TakeDamage(dmg, transform.position);
        }
    }

    // getting data about which attack is happening
    private (Collider2D, AttackType) GetAttackData() {
        // From where the blow was read too: asked of the movement it was a frame old, and up pressed together with the blow struck ahead.
        float vertical = input.Movement.y;

        if (vertical > 0.5f)
            return (attackColliderUp, AttackType.Up);

        if (vertical < -0.5f && movement.LastOnGroundTime <= 0)
            return (attackColliderDown, AttackType.Down);

        return (attackDir == 1 ? attackColliderRight : attackColliderLeft, AttackType.Side);
    }

    // shake screen
    private int Tier => Stability == StabilityState.High ? 0 : Stability == StabilityState.Mid ? 1 : 2;

    private void ShakeHit(bool isKill) {
        if (CameraShakeManager.Instance == null) return;

        if (isKill) {
            CameraShakeManager.Instance.Shake(killShakeDuration, hitShakes[Tier] + 1f, killShakeFrequency);
        }
        else {
            CameraShakeManager.Instance.Shake(hitShakeDuration, hitShakes[Tier], hitShakeFrequency);
        }
    }

    // Recoil knockback / pogo when hitting
    private void ApplyRecoil(AttackType type, IDamageable hit = null) {
        int dir = attackDir;

        switch (type) {
            case AttackType.Side:
                rb.linearVelocity = new Vector2(0, rb.linearVelocity.y);
                rb.AddForce(new Vector2(-dir * recoilForceX * (Held != null ? Held.recoil : 1f), 0), ForceMode2D.Impulse);
                movement.Carry(0.12f);
                break;

            // The target decides the launch, so pads can differ from enemies.
            case AttackType.Down:
                float force = pogoForce;
                if (hit is MonoBehaviour hitObject) {
                    PogoTarget pad = hitObject.GetComponentInParent<PogoTarget>();
                    if (pad != null) force *= pad.PogoMultiplier;
                }

                rb.linearVelocity = new Vector2(rb.linearVelocity.x, 0);
                rb.AddForce(Vector2.up * force, ForceMode2D.Impulse);
                Pogoed?.Invoke();
                break;

            case AttackType.Up:
                if (state.IsGrounded) break;

                rb.linearVelocity = new Vector2(rb.linearVelocity.x, 0);
                rb.AddForce(Vector2.down * recoilForceY, ForceMode2D.Impulse);
                break;
        }
    }

    // Recoil from wall
    private void ApplyWallRecoil() {
        int dir = attackDir;
        
        rb.linearVelocity = new Vector2(0, rb.linearVelocity.y);
        rb.AddForce(new Vector2(-dir * recoilForceX, 0), ForceMode2D.Impulse);
        movement.Carry(0.12f);
    }

    // Get state
    private PlayerStateType GetStateFromAttack(AttackType type) {
        switch (type) {
            case AttackType.Side: return PlayerStateType.SideAttack;
            case AttackType.Up: return PlayerStateType.UpAttack;
            case AttackType.Down: return PlayerStateType.DownAttack;
            default: return PlayerStateType.Idle;
        }
    }

    // Slash VFX
    private void SpawnSlash(AttackType type) {
        Transform point;
        Quaternion rot = Quaternion.identity;

        switch (type) {
            case AttackType.Side:
                if (attackDir == 1) {  // right
                    point = attackPointRight;
                    rot = Quaternion.identity;
                }
                else {  // left
                    point = attackPointLeft;
                    rot = Quaternion.Euler(0, 0, 180);
                }
                break;

            case AttackType.Up:
                point = attackPointUp;
                rot = Quaternion.Euler(0, 0, 90);
                break;

            case AttackType.Down:
                point = attackPointDown;
                rot = Quaternion.Euler(0, 0, -90);
                break;

            default:
                return;
        }

        GameObject slash = Instantiate(slashPrefab, transform);

        // The slash points along its own x whichever way it is turned.
        float reach = Reach, width = Held != null ? Held.width : 1f;
        slash.transform.localPosition = point.localPosition * reach;
        slash.transform.localRotation = rot;

        // Off the prefab's scale, not the instance's, so it cannot compound.
        StabilityState tier = Stability;
        float grow = tier == StabilityState.High ? 1f : tier == StabilityState.Mid ? midSlashGrow : lowSlashGrow;
        slash.transform.localScale = Vector3.Scale(slashPrefab.transform.localScale, new Vector3(reach, width, 1f)) * SizeFor(tier) * grow;
        if (Held != null) slash.GetComponent<SpriteRenderer>().color = Held.slashTint;

        if (tier != StabilityState.High)
            slash.GetComponent<SpriteRenderer>().color = tier == StabilityState.Mid ? midSlashTint : lowSlashTint;

        Animator anim = slash.GetComponent<Animator>();

        anim.Play(Random.value < 0.5f ? "Slasher1" : "Slasher2");

    }
}
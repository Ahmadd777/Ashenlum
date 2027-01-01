using System.Collections;
using UnityEngine;

// A beak that hits nobody stays in the floor for a while, and every blow on it then counts double. So standing there and striking is the worst
// way to fight it, and letting it miss the best. Its pictures run here, because a blow shakes it without stopping the clock it is stuck by.
public class StuckBeak : MonoBehaviour, IArmoured {
    [SerializeField] private float stuckTime = 1.17f;
    [Tooltip("From the first moment of the strike: until then it can still hit")] [SerializeField] private float strikeTime = 0.28f;
    [Tooltip("Pulls itself out. It cannot warn before that is over")] [SerializeField] private float liftTime = 0.3f;
    [SerializeField] private float freeTime = 0.24f, joltTime = 0.2f;
    [Tooltip("Seconds from the hit until it may warn again")] [SerializeField] private float afterHit = 0.6f;
    [SerializeField] private int worth = 2;
    [SerializeField] private Animator animator;

    [Header("How it dies")]
    [SerializeField] private Sprite[] falls;
    [SerializeField] private float[] fallTimes;
    [SerializeField] private Sprite[] hangs;
    [SerializeField] private float[] hangTimes;

    // When it pulls, after the beak went in.
    private static readonly float[] Tugs = { 0.24f, 0.5f, 0.87f, 0.96f };
    private const float Stamp = 0.82f;

    public bool Stuck { get; private set; }
    public float StrikeTime => strikeTime;
    public float AfterHit => afterHit;

    // The frame in which a blow last counted double, for whoever lights and sounds that blow.
    public static int DoubleFrame { get; private set; } = -1;

    private Rigidbody2D rb;
    private float jolted;

    private void Awake() {
        if (animator == null) animator = GetComponentInChildren<Animator>();
        rb = GetComponent<Rigidbody2D>();
        if (TryGetComponent(out EnemyHealth life)) life.OnDied += () => SoundManager.PlayFrom(SoundId.ScavengerDeath, transform.position);
    }

    public IEnumerator Stick() {
        Stuck = true;
        jolted = 0f;
        if (rb != null) rb.linearVelocity = new Vector2(0f, rb.linearVelocity.y);
        animator.Play("Stuck", 0, 0f);
        SoundManager.PlayFrom(SoundId.ScavengerStuck, transform.position);
        bool shaking = false;
        for (float t = 0f, was = 0f; t < stuckTime; was = t, t += Time.deltaTime) {
            if (jolted > 0f) {
                jolted -= Time.deltaTime;
                shaking = true;
            } else {
                if (shaking) animator.Play("Stuck", 0, t / stuckTime);
                shaking = false;
                foreach (float tug in Tugs) if (was < tug && t >= tug) SoundManager.PlayFrom(SoundId.ScavengerTug, transform.position, tug < 0.3f ? 0.6f : 1f);
                if (was < Stamp && t >= Stamp) SoundManager.PlayFrom(SoundId.ScavengerStep, transform.position);
            }
            yield return null;
        }
        Stuck = false;
        animator.Play("LiftOff", 0, 0f);
        SoundManager.PlayFrom(SoundId.ScavengerFree, transform.position);
        yield return new WaitForSeconds(liftTime);
    }

    // It hit, so it was never stuck.
    public IEnumerator Pull() {
        animator.Play("Free", 0, 0f);
        yield return new WaitForSeconds(freeTime);
    }

    public void Free() => Stuck = false;

    public int Soak(int damage, Vector2 attackerPos) {
        SoundManager.PlayFrom(SoundId.ScavengerHurt, transform.position);
        if (!Stuck) return damage;
        DoubleFrame = Time.frameCount;
        jolted = joltTime;
        animator.Play("StuckHurt", 0, 0f);
        return damage * worth;
    }

    // Killed with the beak in the floor it hangs there first.
    public void LieDown(Corpse corpse) {
        if (corpse == null) return;
        if (Stuck) corpse.Show(hangs, hangTimes, false);
        else corpse.Show(falls, fallTimes, true);
    }
}

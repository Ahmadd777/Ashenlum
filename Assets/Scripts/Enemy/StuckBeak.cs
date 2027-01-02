using System.Collections;
using UnityEngine;

// A beak that hits nobody stays in the floor for a while, and every blow on it then counts three times. So standing there and striking is the worst
// way to fight it, and letting it miss the best. Its pictures run here, because a blow shakes it without stopping the clock it is stuck by.
public class StuckBeak : MonoBehaviour, IArmoured {
    [SerializeField] private float stuckTime = 1.5f;
    [Tooltip("From the first moment of the strike: until then it can still hit")] [SerializeField] private float strikeTime = 0.28f;
    [Tooltip("Pulls itself out. It cannot warn before that is over")] [SerializeField] private float liftTime = 0.3f;
    [Tooltip("How long its picture of being stuck runs. Stuck for longer, it holds the last one")] [SerializeField] private float pictureTime = 1.5f;
    [SerializeField] private float freeTime = 0.24f, joltTime = 0.2f;
    [Tooltip("Seconds from the hit until it may warn again")] [SerializeField] private float afterHit = 0.6f;
    [SerializeField] private int worth = 3;
    [Tooltip("The last part of the warning, in which it no longer turns after him")] [SerializeField] private float commits = 0.3f;
    [SerializeField] private Animator animator;

    [Header("How it dies")]
    [SerializeField] private Sprite[] falls;
    [SerializeField] private float[] fallTimes;
    [SerializeField] private Sprite[] hangs;
    [SerializeField] private float[] hangTimes;

    // When it pulls, after the beak went in.
    private static readonly float[] Tugs = { 0.24f, 0.5f, 1.2f, 1.29f };
    private const float Stamp = 1.15f;

    public bool Stuck { get; private set; }
    public float StrikeTime => strikeTime;
    public float AfterHit => afterHit;
    public float Commits => commits;

    // The frame in which a blow last counted for more, for whoever lights and sounds that blow.
    public static int DoubleFrame { get; private set; } = -1;

    private Rigidbody2D rb;
    private float jolted;

    private void Awake() {
        if (animator == null) animator = GetComponentInChildren<Animator>();
        rb = GetComponent<Rigidbody2D>();
        if (TryGetComponent(out EnemyHealth life)) life.OnDied += () => SoundManager.PlayFrom(SoundId.ScavengerDeath, transform.position);
    }

    // The head comes down through the whole space before the breast, not only where the beak ends: nobody is safe under the chin.
    public void ReachIn(BoxCollider2D box, float side) {
        if (box == null) return;
        float middle = side * (box.transform.localPosition.x + box.offset.x), far = middle + box.size.x * 0.5f, near = middle - box.size.x * 0.5f;
        if (near < 0.01f) return;
        box.size = new Vector2(far, box.size.y);
        box.offset = new Vector2(side * far * 0.5f - box.transform.localPosition.x, box.offset.y);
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
                if (shaking) animator.Play("Stuck", 0, Mathf.Min(t / pictureTime, 0.999f));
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
        // The fire only licks at it: three times as much is for a blade at the right moment.
        if (!Stuck || FireTongue.Touching) return damage;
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

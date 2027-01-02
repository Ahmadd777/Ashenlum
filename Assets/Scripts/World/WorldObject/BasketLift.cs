using System.Collections;
using UnityEngine;

// Two baskets on one rope over a wheel. The one with more in it goes down and the other one goes up. His own weight only ever takes him
// down; to go up he cuts the knot, and a jar falls into the other basket. After a while it comes back to where it waits.
// The left basket is the end of a deck and tied down: he walks into it. Cut from elsewhere it stays and waits, for it never leaves without him.
public class BasketLift : MonoBehaviour {
    [SerializeField] private LiftBasket left;
    [SerializeField] private LiftBasket right;
    [SerializeField] private SpriteRenderer leftRope;
    [SerializeField] private SpriteRenderer rightRope;
    [Tooltip("How high over the left basket its rope begins")] [SerializeField] private float leftHook = 1.6f;
    [SerializeField] private SpriteRenderer wheel;
    [SerializeField] private Sprite[] turns;

    [Header("Way")]
    [SerializeField] private float high;
    [SerializeField] private float low;
    [SerializeField] private float topSpeed = 7f;
    [SerializeField] private float pull = 9f;
    [Tooltip("With the jar in it")] [SerializeField] private float jarSpeed = 13f;
    [SerializeField] private float jarPull = 26f;
    [Tooltip("As fast as he falls, nearly: it is there when he is")] [SerializeField] private float homeSpeed = 12f;
    [SerializeField] private float homePull = 60f;
    [Tooltip("Seconds nobody is in it before it goes home")] [SerializeField] private float patience = 0.3f;
    [Tooltip("It stays up as long as he is higher than this, or he falls through the empty shaft")] [SerializeField] private float homeBelow = 25f;

    [Header("He and the knot")]
    [Tooltip("So long he has to stand in it before the jar lets go. A touch in passing sent it up without him")] [SerializeField] private float settles = 0.3f;
    [Tooltip("In it for so long, and then again and again, it strains upwards and the rope jerks it back: it wants to go and something holds it")] [SerializeField] private float strainsAfter = 0.5f;
    [SerializeField] private float strainEvery = 1.5f, strainHeight = 0.25f;

    [Header("Jar")]
    [SerializeField] private LiftKnot knot;
    [SerializeField] private SpriteRenderer jar;
    [Tooltip("How high over the waiting right basket the jar hangs")] [SerializeField] private float jarHeight = 2f;
    [SerializeField] private Sprite[] shards;

    private const float RopeTop = 0.6f, Hook = 1.6f, JarFoot = 0.1f;
    private const float Up = 0.3f, Jerk = 0.08f;
    private float leftAt, speed, alone, strain, strained = -1f;
    private PlayerHealth him;
    private bool jarIn, jarFalls, cut;

    // It waits with the left basket below, where he comes from.
    private void Start() {
        leftAt = low;
        Place(true);
        HangJar(0f);
    }

    // He stands in it and it cannot go.
    public bool Waits => left.Loaded && !cut && !jarIn && !jarFalls && leftAt <= low + 0.05f;

    // True when there was a jar to let go.
    public bool Cut() {
        if (cut || jarIn || jarFalls || jar == null || !jar.enabled) return false;
        cut = true;
        return true;
    }

    private IEnumerator Drop() {
        jarFalls = true;
        float fall = 0f, y = jar.transform.position.y;
        while (y > right.transform.position.y + JarFoot) {
            fall += 60f * Time.deltaTime;
            y = Mathf.Max(right.transform.position.y + JarFoot, y - fall * Time.deltaTime);
            jar.transform.position = new Vector3(jar.transform.position.x, y, 0f);
            yield return null;
        }
        SoundManager.PlayFrom(SoundId.Clang, jar.transform.position);
        jarFalls = false;
        jarIn = true;
        // It lies in the basket until he has stepped off, or he would go down again before he can.
        while (leftAt < high - 0.05f || left.Loaded) yield return null;
        // Not while he is already falling beside it.
        for (float t = 0f; t < 0.6f && !HeIsBelow(); t += Time.deltaTime) yield return null;
        jarIn = false;
        jar.enabled = false;
        Break();
    }

    private void Break() {
        SoundManager.PlayFrom(SoundId.HitDealt, jar.transform.position);
        foreach (Sprite s in shards) {
            var bit = new GameObject("Shard").AddComponent<SpriteRenderer>();
            bit.sprite = s;
            bit.sharedMaterial = jar.sharedMaterial;
            bit.sortingOrder = jar.sortingOrder;
            bit.transform.position = jar.transform.position + new Vector3(Random.Range(-0.5f, 0.5f), Random.Range(0.2f, 1f), 0f);
            var rb = bit.gameObject.AddComponent<Rigidbody2D>();
            rb.gravityScale = 4f;
            rb.linearVelocity = new Vector2(Random.Range(-5f, 5f), Random.Range(5f, 11f));
            Destroy(bit.gameObject, 1.4f);
        }
    }

    private void HangJar(float over) {
        if (jar == null) return;
        jar.enabled = true;
        jar.transform.position = new Vector3(right.transform.position.x, high + jarHeight + over, 0f);
        if (knot != null) knot.Tie();
    }

    private void FixedUpdate() {
        if (cut && left.Stood >= settles && leftAt <= low + 0.05f) {
            cut = false;
            StartCoroutine(Drop());
        }
        Strain();
        bool full = left.Loaded || right.Loaded || jarIn;
        alone = full || jarFalls ? 0f : alone + Time.fixedDeltaTime;
        float want = jarIn ? jarSpeed : left.Loaded == right.Loaded ? 0f : left.Loaded ? -topSpeed : topSpeed, hard = jarIn ? jarPull : pull;
        if (alone > patience && HeIsBelow()) {
            want = leftAt > low ? -homeSpeed : 0f;
            hard = homePull;
        }
        speed = Mathf.MoveTowards(speed, want, hard * Time.fixedDeltaTime);
        // Soft into the end, or his knees feel it.
        float room = speed < 0f ? leftAt - low : high - leftAt, most = Mathf.Sqrt(2f * hard * 1.4f * Mathf.Max(0f, room)) + 0.05f;
        float before = leftAt;
        leftAt = Mathf.Clamp(leftAt + Mathf.Clamp(speed, -most, most) * Time.fixedDeltaTime, low, high);
        if (Mathf.Approximately(before, leftAt)) speed = 0f;
        Place(false);
        if (jar == null) return;
        if (jarIn) jar.transform.position = new Vector3(jar.transform.position.x, high + low - leftAt + JarFoot, 0f);
        else if (!jar.enabled && leftAt <= low + 0.01f) HangJar(0f);
    }

    // Only a picture of a pull: the way itself does not change, so the jar may fall at any moment of it.
    private void Strain() {
        float t = left.Stood - strainsAfter, was = strained, goal = 0f;
        strained = t;
        if (knot != null) knot.Hold(Waits ? Mathf.Max(0.01f, left.Stood) : 0f);
        if (t >= 0f && knot != null && !cut && !jarIn && !jarFalls && leftAt <= low + 0.05f) {
            float now = t % strainEvery, before = was < 0f ? -1f : was % strainEvery;
            if (before < 0f || before > now) {
                SoundManager.PlayFrom(SoundId.PanCreak, left.transform.position);
                knot.Pull();
            }
            if (before < Up && now >= Up) knot.Nudge();
            if (now < Up) goal = strainHeight * Mathf.Sin(now / Up * Mathf.PI * 0.5f);
        }
        strain = goal > 0f ? goal : Mathf.MoveTowards(strain, 0f, strainHeight / Jerk * Time.fixedDeltaTime);
    }

    private bool HeIsBelow() {
        if (him == null) him = FindFirstObjectByType<PlayerHealth>();
        return him == null || him.transform.position.y < homeBelow;
    }

    private void Place(bool now) {
        float rightAt = high + low - leftAt;
        if (now) {
            left.transform.position = new Vector3(left.transform.position.x, leftAt, 0f);
            right.transform.position = new Vector3(right.transform.position.x, rightAt, 0f);
        } else {
            left.Go(leftAt + strain);
            right.Go(rightAt - strain);
        }
    }

    private void LateUpdate() {
        Rope(leftRope, left.transform.position.y + leftHook);
        Rope(rightRope, right.transform.position.y + Hook);
        // A quarter of a unit of rope is one step of the wheel.
        if (turns != null && turns.Length > 0) wheel.sprite = turns[(int)Mathf.Repeat(Mathf.Floor(leftAt * 4f), turns.Length)];
    }

    private void Rope(SpriteRenderer rope, float basket) {
        float top = wheel.transform.position.y + RopeTop, end = basket;
        rope.transform.position = new Vector3(rope.transform.position.x, end, 0f);
        rope.size = new Vector2(rope.size.x, Mathf.Max(0.0625f, top - end));
    }
}

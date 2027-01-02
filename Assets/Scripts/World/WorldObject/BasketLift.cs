using System.Collections;
using UnityEngine;

// Two baskets on one rope over a wheel. The one with more in it goes down and the other one goes up. His own weight only ever takes him
// down; to go up he cuts the knot, and a jar falls into the other basket. After a while it comes back to where it waits.
// The knot may be cut from anywhere. The jar holds on until he stands in the left basket, which sinks toward him meanwhile: it never leaves without him.
public class BasketLift : MonoBehaviour {
    [SerializeField] private LiftBasket left;
    [SerializeField] private LiftBasket right;
    [SerializeField] private SpriteRenderer leftRope;
    [SerializeField] private SpriteRenderer rightRope;
    [SerializeField] private SpriteRenderer wheel;
    [SerializeField] private Sprite[] turns;

    [Header("Way")]
    [SerializeField] private float high;
    [SerializeField] private float low;
    [SerializeField] private float topSpeed = 7f;
    [SerializeField] private float pull = 9f;
    [Tooltip("With the jar in it")] [SerializeField] private float jarSpeed = 13f;
    [SerializeField] private float jarPull = 26f;
    [SerializeField] private float homeSpeed = 3f;
    [Tooltip("Seconds nobody is in it before it goes home")] [SerializeField] private float patience = 2.5f;

    [Header("Cut, and he is not in it yet")]
    [Tooltip("So far the left basket sinks toward him")] [SerializeField] private float dip = 2.8f;
    [SerializeField] private float dipSpeed = 5f;
    [Tooltip("Who jumped out of it to strike falls back into it first")] [SerializeField] private float dipAfter = 0.7f;
    [Tooltip("Cut from anywhere else it has to answer at once")] [SerializeField] private float dipAfterElsewhere = 0.1f;

    [Header("Jar")]
    [SerializeField] private LiftKnot knot;
    [SerializeField] private SpriteRenderer jar;
    [Tooltip("How high over the waiting right basket the jar hangs")] [SerializeField] private float jarHeight = 5f;
    [SerializeField] private Sprite[] shards;

    private const float RopeTop = 0.6f, Hook = 1.6f, JarFoot = 0.1f;
    private float leftAt, speed, alone, dipFrom;
    private bool jarIn, jarFalls, cut;

    // It waits with the left basket below, where he comes from.
    private void Start() {
        leftAt = low;
        Place(true);
        HangJar(0f);
    }

    // True when there was a jar to let go.
    public bool Cut() {
        if (cut || jarIn || jarFalls || jar == null || !jar.enabled) return false;
        cut = true;
        dipFrom = Time.time + (left.JustLoaded ? dipAfter : dipAfterElsewhere);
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
        yield return new WaitForSeconds(0.6f);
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
        if (cut && left.Loaded && leftAt <= low + 0.3f) {
            cut = false;
            StartCoroutine(Drop());
        }
        bool full = left.Loaded || right.Loaded || jarIn;
        alone = full || jarFalls ? 0f : alone + Time.fixedDeltaTime;
        float want = jarIn ? jarSpeed : left.Loaded == right.Loaded ? 0f : left.Loaded ? -topSpeed : topSpeed, hard = jarIn ? jarPull : pull;
        if (alone > patience) want = leftAt > low ? -homeSpeed : 0f;
        float bottom = Mathf.Min(low, leftAt);
        if (cut && !left.Loaded && !right.Loaded && Time.time > dipFrom) {
            bottom = low - dip;
            want = -dipSpeed;
        }
        speed = Mathf.MoveTowards(speed, want, hard * Time.fixedDeltaTime);
        // Soft into the end, or his knees feel it.
        float room = speed < 0f ? leftAt - bottom : high - leftAt, most = Mathf.Sqrt(2f * hard * 1.4f * Mathf.Max(0f, room)) + 0.05f;
        float before = leftAt;
        leftAt = Mathf.Clamp(leftAt + Mathf.Clamp(speed, -most, most) * Time.fixedDeltaTime, bottom, high);
        if (Mathf.Approximately(before, leftAt)) speed = 0f;
        Place(false);
        if (jar == null) return;
        if (jarIn) jar.transform.position = new Vector3(jar.transform.position.x, high + low - leftAt + JarFoot, 0f);
        else if (!jar.enabled && leftAt <= low + 0.01f) HangJar(0f);
    }

    private void Place(bool now) {
        float rightAt = high + low - leftAt;
        if (now) {
            left.transform.position = new Vector3(left.transform.position.x, leftAt, 0f);
            right.transform.position = new Vector3(right.transform.position.x, rightAt, 0f);
        } else {
            left.Go(leftAt);
            right.Go(rightAt);
        }
    }

    private void LateUpdate() {
        Rope(leftRope, left.transform.position.y);
        Rope(rightRope, right.transform.position.y);
        // A quarter of a unit of rope is one step of the wheel.
        if (turns != null && turns.Length > 0) wheel.sprite = turns[(int)Mathf.Repeat(Mathf.Floor(leftAt * 4f), turns.Length)];
    }

    private void Rope(SpriteRenderer rope, float basket) {
        float top = wheel.transform.position.y + RopeTop, end = basket + Hook;
        rope.transform.position = new Vector3(rope.transform.position.x, end, 0f);
        rope.size = new Vector2(rope.size.x, Mathf.Max(0.0625f, top - end));
    }
}

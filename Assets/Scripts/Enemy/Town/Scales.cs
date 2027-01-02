using System.Collections.Generic;
using UnityEngine;

// The Weigher's arena: two pans on one rope. The heavier one goes down and lifts the other. He weighs one, an iron one, she weighs four.
public class Scales : MonoBehaviour {
    [SerializeField] private LiftBasket left;
    [SerializeField] private LiftBasket right;
    [SerializeField] private SpriteRenderer leftRope;
    [SerializeField] private SpriteRenderer rightRope;

    [Header("Way")]
    [Tooltip("Both pans hang here when they weigh the same")] [SerializeField] private float level = 57f;
    [SerializeField] private float swing = 6f;
    [SerializeField] private float perWeight = 1.5f;
    [SerializeField] private float topSpeed = 7f;
    [SerializeField] private float pull = 16f;

    [Header("When she comes down")]
    [SerializeField] private float slamSpeed = 32f;
    [Tooltip("How fast whoever stands on the other pan leaves it")] [SerializeField] private float throwSpeed = 36f;

    [Header("Rope")]
    [SerializeField] private float ropeTop = 70f;
    [Tooltip("How high over the pan its own ropes meet")] [SerializeField] private float hook = 6f;

    public const float HalfPan = 6.5f;

    // How far the left pan is over the middle, and how fast it goes.
    private float at, speed;
    private int slamming = -1, bossSide = -1;
    private float bossWeight;
    private readonly List<IronWeight> irons = new();

    // The last third of the fight: the rope is going, and nothing hangs still.
    public float Sway { get; set; }

    private LiftBasket Pan(int side) => side == 0 ? left : right;
    public Transform Holder(int side) => Pan(side).transform;
    public float Top(int side) => Pan(side).transform.position.y;
    public float Centre(int side) => Pan(side).transform.position.x;
    public int SideOf(float x) => x < (left.transform.position.x + right.transform.position.x) * 0.5f ? 0 : 1;

    // -1: she is on neither.
    public void Stand(int side, float weight) { bossSide = side; bossWeight = weight; }
    public void Add(IronWeight iron) => irons.Add(iron);
    public void Remove(IronWeight iron) => irons.Remove(iron);
    public int IronsOn(int side) { int n = 0; foreach (IronWeight i in irons) if (i != null && i.Side == side) n++; return n; }

    private float On(int side) => (Pan(side).Loaded ? 1f : 0f) + (bossSide == side ? bossWeight : 0f) + IronsOn(side);

    // Was he on the other one, and is now in the air?
    public bool Slam(int side) {
        slamming = side;
        LiftBasket other = Pan(1 - side);
        if (!other.Loaded) return false;
        GameObject hero = GameObject.FindGameObjectWithTag("Player");
        if (hero == null || !hero.TryGetComponent(out Rigidbody2D body)) return false;
        body.linearVelocity = new Vector2(body.linearVelocity.x, throwSpeed);
        return true;
    }

    private void Start() {
        at = Wanted();
        left.transform.position = new Vector3(left.transform.position.x, level + at, 0f);
        right.transform.position = new Vector3(right.transform.position.x, level - at, 0f);
    }

    private float Wanted() => Mathf.Clamp((On(1) - On(0)) * perWeight, -swing, swing) + Mathf.Sin(Time.time * 1.9f) * Sway;

    private void FixedUpdate() {
        if (slamming >= 0) {
            float end = slamming == 0 ? -swing : swing;
            at = Mathf.MoveTowards(at, end, slamSpeed * Time.fixedDeltaTime);
            speed = 0f;
            if (Mathf.Approximately(at, end)) slamming = -1;
        }
        else {
            speed = Mathf.MoveTowards(speed, Mathf.Clamp((Wanted() - at) * 3.5f, -topSpeed, topSpeed), pull * Time.fixedDeltaTime);
            at += speed * Time.fixedDeltaTime;
        }
        left.Go(level + at);
        right.Go(level - at);
    }

    private void LateUpdate() {
        Rope(leftRope, left.transform.position);
        Rope(rightRope, right.transform.position);
    }

    private void Rope(SpriteRenderer rope, Vector3 pan) {
        rope.transform.position = new Vector3(pan.x - rope.size.x * 0.5f, pan.y + hook, 0f);
        rope.size = new Vector2(rope.size.x, Mathf.Max(0.0625f, ropeTop - pan.y - hook));
    }
}

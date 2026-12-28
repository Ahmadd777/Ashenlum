using System.Collections.Generic;
using UnityEngine;

// The Swift's Road (Docs/regions/Swift.md): the hardest way in the game, and on nobody's way. One point of life from the first step on. A fall costs half a second: he stands at
// the last perch again, and one of his feathers stays where he fell. After an hour the needle is full of them, and they show where the hard place is.
public class SwiftRoad : MonoBehaviour {
    // As many as a save should carry. The oldest go first.
    public const int Most = 400;

    [SerializeField] private Sprite feather;
    [SerializeField] private Material plain;
    [Tooltip("The road lies between these heights. Above it the Swift has his own rule")] [SerializeField] private float from, to;

    private readonly Queue<GameObject> lying = new();
    private Vector2 perch;
    private PlayerMovement hero;
    private PlayerHealth health;
    private Rigidbody2D rb;
    private float clock = -1f, last = -9f;

    public static SwiftRoad Here { get; private set; }
    public int Falls => Run != null ? Run.swiftFalls : 0;
    public float Clock => Mathf.Max(0f, clock);
    public float Best => Run != null ? Run.swiftBest : 0f;
    private static GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;

    private void Awake() => Here = this;
    private void OnDestroy() { if (Here == this) Here = null; }

    private void Start() {
        if (Run == null) return;
        foreach (Vector2 at in Run.swiftFeathers) Lay(at);
    }

    private void Update() {
        if (hero == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            hero = p.GetComponentInParent<PlayerMovement>();
            health = p.GetComponentInParent<PlayerHealth>();
            rb = p.GetComponentInParent<Rigidbody2D>();
            perch = p.transform.position;
        }
        if (hero == null || health == null || rb == null) return;
        float y = rb.position.y;
        if (y < from || y > to) return;
        if (health.CurrentHP > 1) health.Drain(health.CurrentHP - 1);
        if (clock >= 0f) clock += Time.deltaTime;
    }

    // A perch he has reached. The first one starts the clock, the last one stops it.
    public void Rest(Vector2 at, bool first, bool top) {
        perch = at;
        if (first) clock = 0f;
        if (!top || clock <= 0f || Run == null) return;
        if (Run.swiftBest <= 0f || clock < Run.swiftBest) Run.swiftBest = clock;
        clock = -1f;
        GameManager.Instance.SaveNow();
    }

    public void Fall() => Fall(perch);

    public void Fall(Vector2 back) {
        if (rb == null || Time.time - last < 0.15f) return;
        last = Time.time;
        Vector2 at = rb.position;
        if (Run != null) {
            Run.swiftFalls++;
            Run.swiftFeathers.Add(at);
            if (Run.swiftFeathers.Count > Most) Run.swiftFeathers.RemoveAt(0);
        }
        Lay(at);
        SoundManager.PlayFrom(SoundId.LampOut, at);
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.08f);
        hero.Arrive(back, Vector2.zero, Vector2.zero, true, (0, 1f));
        hero.Fresh();
    }

    private void Lay(Vector2 at) {
        var g = new GameObject("Feather");
        g.transform.SetParent(transform, true);
        g.transform.position = at;
        // Each lies differently, but the same one always the same.
        g.transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Repeat(at.x * 137f + at.y * 71f, 360f));
        var r = g.AddComponent<SpriteRenderer>();
        r.sprite = feather;
        r.sharedMaterial = plain;
        r.sortingOrder = 3;
        lying.Enqueue(g);
        if (lying.Count > Most) Destroy(lying.Dequeue());
    }
}

using UnityEngine;

// A piece of a tower that wants to fly. A short chain holds it. He strikes the peg, the chain lets go, and it goes up with whoever stands on it
// until the long chain is tight. When he has left it, somebody far below winds it in again.
[RequireComponent(typeof(Rigidbody2D))]
public class TiedStone : MonoBehaviour, ICarries {
    [SerializeField] private float rise = 15f, takes = 2.3f, waits = 3f, back = 4.5f, foot = 4f;
    [SerializeField] private SpriteRenderer chain;
    [SerializeField] private Transform picture;
    [SerializeField] private TetherPeg peg;
    [Tooltip("Nobody ties this one again")] [SerializeField] private bool loose;

    public Vector2 Velocity { get; private set; }
    public bool Free => at > 0.01f || going;

    private Rigidbody2D rb, player;
    private Collider2D ground;
    private Vector2 home;
    private float at, from, clock, left, phase;
    private bool going, down;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        ground = GetComponent<Collider2D>();
        home = rb.position;
        phase = home.x;
        if (chain != null) chain.drawMode = SpriteDrawMode.Tiled;
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.GetComponentInParent<Rigidbody2D>();
    }

    public bool Cut() {
        if (going && !down) return false;
        going = true;
        down = false;
        from = at;
        clock = left = 0f;
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        if (peg != null) peg.Show(false);
        return true;
    }

    private void FixedUpdate() {
        float dt = Time.fixedDeltaTime;
        if (going && !down) {
            clock += dt;
            float k = Mathf.Clamp01(clock / takes);
            // Quick at first, like a cork, and soft at the end of the chain.
            at = Mathf.Lerp(from, 1f, 1f - (1f - k) * (1f - k) * (1f - k));
            if (k >= 1f && !loose) {
                left = On() ? 0f : left + dt;
                if (left > waits) { down = true; clock = 0f; from = at; SoundManager.PlayFrom(SoundId.Clang, transform.position); }
            }
        } else if (down) {
            clock += dt;
            // Winding goes tooth by tooth.
            float k = Mathf.Clamp01(clock / back), tooth = 14f;
            k = (Mathf.Floor(k * tooth) + Mathf.SmoothStep(0f, 1f, Mathf.Repeat(k * tooth, 1f))) / tooth;
            at = Mathf.Lerp(from, 0f, k);
            if (k >= 1f) { going = down = false; at = 0f; if (peg != null) peg.Show(true); }
        }
        // It is never quite still: it pulls.
        Vector2 to = home + Vector2.up * (rise * at + Mathf.Sin(Time.time * 1.7f + phase) * 0.12f);
        Velocity = (to - rb.position) / dt;
        rb.MovePosition(to);
    }

    private bool On() => player != null && ground.bounds.Contains(new Vector3(player.position.x, ground.bounds.max.y - 0.05f, ground.bounds.center.z)) && player.position.y > ground.bounds.max.y - 0.5f && player.position.y < ground.bounds.max.y + 4f;

    private void LateUpdate() {
        if (chain == null) return;
        float high = Mathf.Max(1f, chain.transform.position.y - foot);
        chain.size = new Vector2(chain.size.x, high);
    }
}

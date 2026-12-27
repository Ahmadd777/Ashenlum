using UnityEngine;

// A candle as thick as a pillar. His blow lights it, the next one puts it out. Lit it gets lower; what runs off makes the other one higher.
[RequireComponent(typeof(Rigidbody2D))]
public class Candle : MonoBehaviour, ICarries {
    [SerializeField] private float tall = 15f, least = 2f, melts = 1.2f;
    [Tooltip("Gets what runs off. Empty: it is lost")] [SerializeField] private Candle other;
    [SerializeField] private SpriteRenderer flame, trunk;
    [SerializeField] private Sprite[] flames;
    [Tooltip("Nobody can shut himself in: as soon as he is this far away it stands as it stood")] [SerializeField] private float forgets = 26f;

    // How fast a burned down one of the stairs comes back.
    private const float Grows = 9f;

    public bool Lit { get; private set; }
    public float Tall { get; private set; }
    public bool Low => Tall <= least + 0.001f;
    public Vector2 Velocity { get; private set; }

    private Rigidbody2D rb;
    private Transform he;
    private float foot, gets;
    private bool growing;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        Tall = tall;
        // The body is the top of it: the trunk hangs down from there into the floor.
        foot = rb.position.y - tall;
        flame.enabled = false;
        Dress();
    }

    public void Struck() {
        if (growing) return;
        if (!Lit && Low) { SoundManager.PlayFrom(SoundId.Clang, transform.position); return; }
        Lit = !Lit;
        // The two of a pair never burn at once: the wax would only go round in a circle.
        if (Lit && other != null && other.Lit) other.Struck();
        SoundManager.PlayFrom(Lit ? SoundId.Ignite : SoundId.LampOut, transform.position);
    }

    public void Light() { if (!Lit) Struck(); }
    public void Snuff() { if (Lit) Struck(); }
    public float Foot => foot;

    public void Regrow() { Lit = false; growing = true; }

    private void Update() {
        flame.enabled = Lit;
        flame.sprite = flames[(int)(Time.time * 9f) % flames.Length];
        Dress();
        if (he == null) {
            var legs = FindFirstObjectByType<PlayerMovement>();
            if (legs == null) return;
            he = legs.transform;
        }
        if (Mathf.Abs(he.position.x - transform.position.x) < forgets || Lit == false && Tall == tall) return;
        Lit = growing = false;
        gets = 0f;
        Tall = tall;
        rb.position = new Vector2(rb.position.x, foot + Tall);
    }

    // Only what stands over the floor is drawn, so there may be a room under it.
    private void Dress() => trunk.size = new Vector2(trunk.size.x, Tall);

    private void FixedUpdate() {
        float step = 0f;
        if (growing) {
            step = Mathf.Min(Grows * Time.fixedDeltaTime, tall - Tall);
            if (Tall + step >= tall - 0.001f) growing = false;
        }
        else if (Lit) {
            step = Mathf.Min(melts * Time.fixedDeltaTime, Tall - least);
            if (other != null) other.gets += step;
            if (Tall - step <= least + 0.001f) Lit = false;
            step = -step;
        }
        step += gets;
        gets = 0f;
        Tall += step;
        Velocity = new Vector2(0f, step / Time.fixedDeltaTime);
        rb.MovePosition(new Vector2(rb.position.x, foot + Tall));
    }
}

using UnityEngine;

// A candle as thick as a pillar. His blow lights it, the next one puts it out. Lit it gets lower; what runs off makes the other one higher.
[RequireComponent(typeof(Rigidbody2D))]
public class Candle : MonoBehaviour, ICarries {
    [SerializeField] private float tall = 15f, least = 2f, melts = 1.2f;
    [Tooltip("Gets what runs off. Empty: it is lost")] [SerializeField] private Candle other;
    [SerializeField] private SpriteRenderer flame;
    [SerializeField] private Sprite[] flames;

    public bool Lit { get; private set; }
    public float Tall { get; private set; }
    public Vector2 Velocity { get; private set; }

    private Rigidbody2D rb;
    private float foot, gets;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        Tall = tall;
        // The body is the top of it: the trunk hangs down from there into the floor.
        foot = rb.position.y - tall;
        flame.enabled = false;
    }

    public void Struck() {
        if (!Lit && Tall <= least) { SoundManager.PlayFrom(SoundId.Clang, transform.position); return; }
        Lit = !Lit;
        // The two of a pair never burn at once: the wax would only go round in a circle.
        if (Lit && other != null && other.Lit) other.Struck();
        SoundManager.PlayFrom(Lit ? SoundId.Ignite : SoundId.LampOut, transform.position);
    }

    private void Update() {
        flame.enabled = Lit;
        flame.sprite = flames[(int)(Time.time * 9f) % flames.Length];
    }

    private void FixedUpdate() {
        float step = 0f;
        if (Lit) {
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

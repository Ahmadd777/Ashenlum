using UnityEngine;

// Grass, ferns, vines, banners and cages. They move a little in the wind, bend away from whoever
// passes and swing back. What is soft can be cut. Asleep while off screen.
[RequireComponent(typeof(SpriteRenderer))]
public class LifeSway : MonoBehaviour {
    [SerializeField] private float wind = 2.5f;
    [SerializeField] private float push = 22f;
    [SerializeField] private float reach = 1.1f;
    [SerializeField] private float stiffness = 60f;
    [SerializeField] private float damping = 5f;
    [SerializeField] private bool hangs;
    [SerializeField] private bool cuttable;

    private const float StubHeight = 0.3f;

    private Bounds bounds;
    private Vector3 size;
    private float phase, rest, bend, speed;
    private bool isCut;

    private void Awake() {
        bounds = GetComponent<SpriteRenderer>().bounds;
        size = transform.localScale;
        rest = transform.localEulerAngles.z;
        phase = transform.position.x * 0.7f;
    }

    private void Start() => enabled = GetComponent<SpriteRenderer>().isVisible;
    private void OnBecameVisible() => enabled = true;
    private void OnBecameInvisible() => enabled = false;

    private void Update() {
        // A hitch must not throw the spring off its hook.
        float dt = Mathf.Min(Time.deltaTime, 0.033f);
        if (dt <= 0f) return;

        Vector2 p = LifeSense.Position;
        float side = p.x - bounds.center.x;
        float target = 0f;
        if (Mathf.Abs(side) < bounds.extents.x + reach && p.y > bounds.min.y - 1.3f && p.y < bounds.max.y + 1.3f) {
            // Along his way when he moves, aside when he stands in it.
            float v = LifeSense.Velocity.x;
            float dir = Mathf.Abs(v) > 1f ? Mathf.Sign(v) * Mathf.Clamp01(Mathf.Abs(v) / 12f) : -Mathf.Sign(side) * 0.35f;
            target = (hangs ? dir : -dir) * push;
        }

        speed += ((target - bend) * stiffness - speed * damping) * dt;
        bend += speed * dt;
        float gust = Mathf.Sin(Time.time * 1.3f + phase) * wind;
        transform.localRotation = Quaternion.Euler(0f, 0f, rest + bend + gust);

        if (cuttable && !isCut && LifeSense.CutHere(bounds.center)) Cut();
    }

    private void Cut() {
        isCut = true;
        transform.localScale = new Vector3(size.x, size.y * StubHeight, size.z);
        speed += Random.Range(-300f, 300f);
        LifeScrap.Burst(GetComponent<SpriteRenderer>(), bounds.center, 3, 0.3f);
        SoundManager.PlayFrom(SoundId.Paper, transform.position);
    }
}

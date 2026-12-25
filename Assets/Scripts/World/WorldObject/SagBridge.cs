using UnityEngine;

// A bridge of rope, or a net: it hangs in a curve, bends where he stands and swings back after him. One picture strip is
// laid along the curve column by column, so every dot of it stays on the grid.
[RequireComponent(typeof(SpriteRenderer), typeof(EdgeCollider2D))]
public class SagBridge : MonoBehaviour {
    [Header("Shape")]
    [SerializeField] private Vector2 from;
    [SerializeField] private Vector2 to;
    [SerializeField] private float sag = 3f;

    [Header("Weight")]
    [Tooltip("How far it goes down under him in the middle. Close to an end it is less")] [SerializeField] private float give = 1.2f;
    [SerializeField] private float stiffness = 60f;
    [SerializeField] private float damping = 5f;
    [Tooltip("How much of a hard landing goes into the rope")] [SerializeField] private float landing = 0.12f;

    [Header("Picture")]
    [Tooltip("Readable. As wide as its pattern repeats")] [SerializeField] private Texture2D strip;
    [Tooltip("The row of the strip he stands on, counted from below")] [SerializeField] private int foot = 4;

    private const float Dot = 1f / PixelWorld.DotsPerUnit;
    private const int Points = 48;

    private SpriteRenderer picture;
    private EdgeCollider2D edge;
    private Texture2D cloth;
    private Color32[] pattern, dots;
    private readonly Vector2[] line = new Vector2[Points + 1];
    private float down, speed, at = 0.5f, weight;
    private Transform guest;
    private bool settled, dirty = true;
    private int wide, high;
    private float low;

    private void Awake() {
        picture = GetComponent<SpriteRenderer>();
        edge = GetComponent<EdgeCollider2D>();
        wide = Mathf.RoundToInt((to.x - from.x) / Dot);
        high = Mathf.CeilToInt((Mathf.Abs(to.y - from.y) + sag + give * 2f) / Dot) + strip.height + 8;
        cloth = new Texture2D(wide, high, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
        pattern = strip.GetPixels32();
        dots = new Color32[wide * high];
        low = Mathf.Min(from.y, to.y) - sag - give * 2f - foot * Dot;
        // The corner of the picture hangs under the lower left end; this point of it stays on the object.
        picture.sprite = Sprite.Create(cloth, new Rect(0, 0, wide, high), new Vector2(-from.x / (wide * Dot), -low / (high * Dot)), PixelWorld.DotsPerUnit, 0, SpriteMeshType.FullRect);
        Shape();
        Draw();
    }

    private void OnDestroy() {
        if (cloth != null) Destroy(cloth);
    }

    // Is this place on the bridge as it hangs with nobody on it? For the map.
    public bool Near(Vector2 p, float reach) {
        if (p.x < from.x || p.x > to.x) return false;
        float u = Mathf.InverseLerp(from.x, to.x, p.x);
        return Mathf.Abs(Mathf.Lerp(from.y, to.y, u) - sag * 4f * u * (1f - u) - p.y) < reach;
    }

    // Something struck it: a bell, a heavy foot.
    public void Shake(float push) {
        speed -= push;
        settled = false;
    }

    private void OnCollisionEnter2D(Collision2D hit) {
        if (hit.collider.GetComponentInParent<PlayerMovement>() == null) return;
        guest = hit.transform;
        Shake(Mathf.Max(0f, -hit.relativeVelocity.y) * landing + 1f);
    }

    private void OnCollisionStay2D(Collision2D hit) {
        if (hit.collider.GetComponentInParent<PlayerMovement>() != null) guest = hit.transform;
    }

    private void OnCollisionExit2D(Collision2D hit) {
        if (hit.transform == guest) guest = null;
    }

    private void FixedUpdate() {
        float dt = Time.fixedDeltaTime;
        if (guest != null) {
            float u = Mathf.InverseLerp(transform.position.x + from.x, transform.position.x + to.x, guest.position.x);
            // It follows his step a little late, like rope does.
            at = Mathf.Lerp(at, Mathf.Clamp(u, 0.04f, 0.96f), 1f - Mathf.Exp(-14f * dt));
            settled = false;
        }
        if (settled) return;
        weight = Mathf.MoveTowards(weight, guest != null ? 1f : 0f, 6f * dt);
        speed += ((weight * give - down) * stiffness - speed * damping) * dt;
        down += speed * dt;
        if (guest == null && weight <= 0f && Mathf.Abs(speed) < 0.02f && Mathf.Abs(down) < 0.02f) {
            down = speed = 0f;
            settled = true;
        }
        Shape();
    }

    private void LateUpdate() {
        if (!settled || dirty) Draw();
        dirty = !settled;
    }

    // The height of the rope at a share of its length.
    private float Height(float u) {
        float hang = Mathf.Lerp(from.y, to.y, u) - sag * 4f * u * (1f - u);
        float tent = u < at ? u / at : (1f - u) / (1f - at);
        // Rope has no sharp corner, and it gives most in the middle.
        return hang - down * (tent * tent * (3f - 2f * tent)) * Mathf.Sqrt(4f * at * (1f - at));
    }

    private void Shape() {
        for (int i = 0; i <= Points; i++) {
            float u = i / (float)Points;
            line[i] = new Vector2(Mathf.Lerp(from.x, to.x, u), Height(u));
        }
        edge.points = line;
    }

    private void Draw() {
        System.Array.Clear(dots, 0, dots.Length);
        for (int x = 0; x < wide; x++) {
            int y = Mathf.RoundToInt((Height((x + 0.5f) / wide) - low) / Dot) - foot, from0 = x % strip.width;
            for (int k = 0; k < strip.height; k++) {
                if (y + k < 0 || y + k >= high) continue;
                Color32 c = pattern[k * strip.width + from0];
                if (c.a > 0) dots[(y + k) * wide + x] = c;
            }
        }
        cloth.SetPixels32(dots);
        cloth.Apply(false);
    }
}

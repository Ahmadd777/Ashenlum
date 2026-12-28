using UnityEngine;

// The dark at the bottom of the well, in dots: only a flame makes a hole in it. His own light is wider the closer he is to death, so whoever is badly hurt sees more.
public class Gloom : MonoBehaviour {
    private const int W = 320, H = 180;
    [SerializeField] private Color dark = new(0.07f, 0.03f, 0.07f, 1f);
    [SerializeField, Range(0f, 1f)] private float most = 0.9f;
    [SerializeField] private float whole = 4.5f, dying = 9f, his = 6f;

    public Transform Other { get; set; }
    // 0: day, 1: as dark as it gets.
    public float Deep { get; set; }

    private Texture2D cloth;
    private Color32[] dots;
    private SpriteRenderer picture;
    private Material own;
    private Camera eye;
    private PlayerHealth he;

    private void Awake() {
        cloth = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
        dots = new Color32[W * H];
        picture = gameObject.AddComponent<SpriteRenderer>();
        picture.sprite = Sprite.Create(cloth, new Rect(0, 0, W, H), new Vector2(0.5f, 0.5f), 8f);
        picture.sortingOrder = 45;
        picture.enabled = false;
    }

    // A material of its own. Sharing one, Unity drew the dark and the things next to it in one go with one picture: warning lines went black, and a feather filled the screen.
    public void Wear(Material plain) {
        if (own != null) Destroy(own);
        own = new Material(plain);
        picture.sharedMaterial = own;
    }

    private void OnDestroy() {
        if (cloth != null) Destroy(cloth);
        if (own != null) Destroy(own);
    }

    private void LateUpdate() {
        picture.enabled = Deep > 0.01f;
        if (!picture.enabled) return;
        if (eye == null) eye = FindFirstObjectByType<Camera>();
        if (he == null) he = FindFirstObjectByType<PlayerHealth>();
        if (eye == null) return;
        // On the grid of the dots, or the edge of the light crawls.
        Vector2 mid = eye.transform.position;
        mid = new Vector2(Mathf.Round(mid.x * 8f) / 8f, Mathf.Round(mid.y * 8f) / 8f);
        transform.position = new Vector3(mid.x, mid.y, 0f);
        float flicker = 0.25f * Mathf.Sin(Time.time * 9f) + 0.15f * Mathf.Sin(Time.time * 23f);
        float mine = he == null ? 0f : Mathf.Lerp(dying, whole, (float)he.CurrentHP / he.MaxHP) + flicker;
        Vector2 a = he == null ? mid : (Vector2)he.transform.position, b = Other != null ? (Vector2)Other.position + Vector2.up : a;
        for (int y = 0; y < H; y++) {
            float wy = mid.y + (y + 0.5f - H * 0.5f) / 8f;
            for (int x = 0; x < W; x++) {
                float wx = mid.x + (x + 0.5f - W * 0.5f) / 8f;
                float near = Mathf.Min(Far(wx - a.x, wy - a.y, mine), Other != null ? Far(wx - b.x, wy - b.y, his - flicker) : 9f);
                float step = near < 0.62f ? 0f : near < 0.82f ? 0.34f : near < 1f ? 0.66f : 1f;
                dots[y * W + x] = new Color(dark.r, dark.g, dark.b, step * most * Deep);
            }
        }
        cloth.SetPixels32(dots);
        cloth.Apply(false);
    }

    private static float Far(float x, float y, float r) => r <= 0f ? 9f : Mathf.Sqrt(x * x + y * y) / r;
}

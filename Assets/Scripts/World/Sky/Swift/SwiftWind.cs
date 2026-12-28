using UnityEngine;

// The third stretch of the Swift's Road: the wind blows one way, holds its breath, and blows the other way. Always the same beat, so it can be learned and even counted with closed eyes.
public class SwiftWind : MonoBehaviour {
    [SerializeField] private float from, to, left, right;
    [SerializeField] private float strength = 9f;
    [Tooltip("Seconds of wind, and of quiet before it turns")] [SerializeField] private float blows = 1.35f, quiet = 0.5f;
    [SerializeField] private int threads = 34;
    [SerializeField] private Material plain;

    public static SwiftWind Here { get; private set; }

    private PlayerMovement legs;
    private SpriteRenderer[] lines;
    private float[] pace;
    private Material own;
    private Texture2D dot;
    private bool pushed;
    private int beat = -1;

    // The wind at any moment, also one that is still to come: right is more than nothing.
    public float At(float time) {
        float one = blows + quiet, t = Mathf.Repeat(time, one * 2f), way = t < one ? 1f : -1f, k = Mathf.Repeat(t, one);
        return way * strength * Mathf.Clamp01(k / 0.12f) * Mathf.Clamp01((blows - k) / 0.12f);
    }

    private void Awake() {
        Here = this;
        dot = new Texture2D(1, 1) { filterMode = FilterMode.Point };
        dot.SetPixel(0, 0, Color.white);
        dot.Apply();
        // Its own material: see Gloom.
        own = new Material(plain);
        var sprite = Sprite.Create(dot, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0.5f), 1f);
        lines = new SpriteRenderer[threads];
        pace = new float[threads];
        for (int i = 0; i < threads; i++) {
            lines[i] = new GameObject("Thread").AddComponent<SpriteRenderer>();
            lines[i].transform.SetParent(transform, false);
            lines[i].transform.position = new Vector3(Random.Range(left, right), Mathf.Lerp(from, to, (i + 0.5f) / threads), 0f);
            lines[i].sprite = sprite;
            lines[i].sharedMaterial = own;
            lines[i].sortingOrder = 3;
            pace[i] = Random.Range(1.6f, 2.8f);
        }
    }

    private void OnDestroy() {
        if (Here == this) Here = null;
        if (own != null) Destroy(own);
        if (dot != null) Destroy(dot);
    }

    private void OnDisable() { if (pushed && legs != null) legs.Gust = 0f; pushed = false; }

    private void Update() {
        if (legs == null) legs = FindFirstObjectByType<PlayerMovement>();
        float wind = At(Time.time), one = blows + quiet;
        float y = legs == null ? -999f : legs.rb.position.y;
        bool inside = y > from && y < to;
        if (inside) { legs.Gust = wind; pushed = true; }
        else if (pushed) { legs.Gust = 0f; pushed = false; }
        // The breath before it turns is what he hears, and the threads already lean the new way: that is the warning.
        int now = Mathf.FloorToInt((Time.time + quiet) / one);
        if (now != beat) { beat = now; if (inside) SoundManager.Play(SoundId.Gust); }
        float next = (now & 1) == 0 ? 1f : -1f, force = Mathf.Abs(wind) / strength, drift = force > 0.05f ? wind : next * strength * 0.12f;
        for (int i = 0; i < lines.Length; i++) {
            Vector3 p = lines[i].transform.position;
            p.x += drift * pace[i] * Time.deltaTime;
            if (p.x > right) p.x = left; else if (p.x < left) p.x = right;
            lines[i].transform.position = p;
            float wide = Mathf.Lerp(0.25f, 2.2f, force) * pace[i] * 0.5f;
            wide = Mathf.Min(wide, 2f * Mathf.Min(p.x - left, right - p.x) + 0.06f);
            lines[i].transform.localScale = new Vector3(wide, 0.0625f, 1f);
            lines[i].color = new Color(0.62f, 0.68f, 0.86f, Mathf.Lerp(0.35f, 0.85f, force));
        }
    }
}

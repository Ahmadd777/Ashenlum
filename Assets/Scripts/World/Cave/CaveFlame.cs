using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

// Try-out. The fire he carries, drawn anew in every picture: it remembers where his head was and burns along that way. Standing it is a candle,
// running it is a tail as long as himself. Every dot is worked out on the grid of the game, in four flat colours.
public class CaveFlame : MonoBehaviour {
    [SerializeField] private float perSecond = 24f;
    [Tooltip("How long a piece of it burns, small and great, in seconds")]
    [SerializeField] private float shortest = 0.10f, longest = 0.46f;
    [Tooltip("How thick it is at his head, small and great, in dots")]
    [SerializeField] private float thin = 2.4f, thick = 10.5f;
    [SerializeField] private float rises = 58f;

    private const int W = 176, H = 112;
    private static readonly Color32 None = new(0, 0, 0, 0), White = new(255, 243, 205, 255), Yellow = new(255, 190, 60, 255), Orange = new(238, 110, 32, 255), Red = new(166, 44, 28, 255);

    private readonly Dictionary<string, Vector2> crowns = new();
    private readonly List<(Vector2 at, float born)> trail = new();
    private readonly Color32[] dots = new Color32[W * H];
    private readonly float[] heat = new float[W * H], old = new float[W * H];
    private SpriteRenderer body, picture;
    private Texture2D sheet;
    private PlayerHealth health;
    private float next;

    // Where his head is, for the light.
    public Vector2 Head { get; private set; }

    public void Carry(Transform hero) {
        health = hero.GetComponent<PlayerHealth>();
        body = hero.GetComponentInChildren<PixelHero>().GetComponent<SpriteRenderer>();
        foreach (string line in Resources.Load<TextAsset>("Pixel/Crown").text.Split('\n')) {
            string[] w = line.Trim().Split(' ');
            if (w.Length == 3) crowns[w[0]] = new Vector2(float.Parse(w[1], CultureInfo.InvariantCulture), float.Parse(w[2], CultureInfo.InvariantCulture));
        }
        sheet = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
        picture = new GameObject("Flame").AddComponent<SpriteRenderer>();
        picture.transform.SetParent(transform, false);
        picture.sprite = Sprite.Create(sheet, new Rect(0, 0, W, H), new Vector2(0.5f, 0.5f), 16f, 0, SpriteMeshType.FullRect);
        picture.sharedMaterial = PixelWorld.Plain;
        picture.sortingLayerID = body.sortingLayerID;
        // Behind him: his skull and his cloak are in front of it.
        picture.sortingOrder = body.sortingOrder - 1;
        Head = hero.position;
    }

    private void OnDestroy() {
        if (sheet != null) Destroy(sheet);
    }

    private void LateUpdate() {
        if (body == null) return;
        Vector2 off = body.sprite != null && crowns.TryGetValue(body.sprite.name, out Vector2 c) ? c : new Vector2(-2f, 9f);
        Head = (Vector2)body.transform.position + new Vector2(body.flipX ? -off.x : off.x, off.y) / 16f;
        picture.enabled = health.CurrentHP > 0;
        trail.Add((Head, Time.time));
        float life = Mathf.Lerp(shortest, longest, CaveFire.Blaze);
        while (trail.Count > 2 && Time.time - trail[0].born > life) trail.RemoveAt(0);
        // Not in every picture of the screen: fire in dots has its own beat.
        if (Time.time < next) return;
        next = Time.time + 1f / perSecond;
        Burn(life);
    }

    private void Burn(float life) {
        Vector2 middle = new(Mathf.Round(Head.x * 16f) / 16f, Mathf.Round(Head.y * 16f) / 16f);
        picture.transform.position = middle;
        System.Array.Clear(heat, 0, heat.Length);
        float beat = Time.time, fat = Mathf.Lerp(thin, thick, CaveFire.Blaze) * (0.92f + 0.08f * Mathf.Sin(beat * 31f));
        Vector2 last = Vector2.zero;
        float before = -1f;
        for (int i = trail.Count - 1; i >= 0; i--) {
            float age = (beat - trail[i].born) / life;
            if (age > 1f) break;
            // It goes up while it burns, and it licks.
            Vector2 p = (Round(i, age) - middle) * 16f + new Vector2(W * 0.5f, H * 0.5f);
            p.y += rises * age * life * (0.6f + age) + Mathf.Sin(beat * 23f + age * 9f) * 3.2f * age;
            p.x += Mathf.Sin(beat * 17f - age * 7f) * 2.4f * age;
            if (before >= 0f) {
                float way = Vector2.Distance(last, p);
                int steps = Mathf.Max(1, Mathf.CeilToInt(way / 2f));
                for (int s = 1; s <= steps; s++) {
                    float t = (float)s / steps;
                    Blob(Vector2.Lerp(last, p, t), Mathf.Lerp(before, age, t), fat);
                }
            }
            else Blob(p, 0f, fat);
            last = p;
            before = age;
        }
        for (int i = 0; i < heat.Length; i++) {
            float h = heat[i];
            // Holes and tongues that run up through it. Close to his head it is whole, at its end only pieces are left.
            if (h > 0f) {
                int x = i % W, y = i / W;
                float n = Mathf.PerlinNoise(x * 0.17f + middle.x * 2.7f + 40f, y * 0.15f + middle.y * 2.4f - beat * 5.5f) * 0.7f + Mathf.PerlinNoise(x * 0.41f + 9f, y * 0.36f - beat * 9f) * 0.3f;
                h -= (0.10f + 0.95f * old[i]) * Mathf.Max(0f, n - 0.28f);
            }
            dots[i] = h > 0.70f ? White : h > 0.46f ? Yellow : h > 0.22f ? Orange : h > 0.04f ? Red : None;
        }
        sheet.SetPixels32(dots);
        sheet.Apply(false);
    }

    // A jump makes a corner in his way. The older the fire, the rounder that corner.
    private Vector2 Round(int i, float age) {
        int k = Mathf.RoundToInt(age * 7f), a = Mathf.Max(0, i - k), b = Mathf.Min(trail.Count - 1, i + k);
        Vector2 sum = Vector2.zero;
        for (int j = a; j <= b; j++) sum += trail[j].at;
        return sum / (b - a + 1);
    }

    private void Blob(Vector2 p, float age, float fat) {
        float r = fat * Mathf.Pow(1f - age, 0.75f) * (1f + 0.25f * Mathf.Sin(age * 14f - Time.time * 26f) * age);
        if (r < 0.6f) return;
        int x0 = Mathf.Max(0, Mathf.FloorToInt(p.x - r)), x1 = Mathf.Min(W - 1, Mathf.CeilToInt(p.x + r)), y0 = Mathf.Max(0, Mathf.FloorToInt(p.y - r)), y1 = Mathf.Min(H - 1, Mathf.CeilToInt(p.y + r));
        float hot = 1f - 0.62f * age;
        for (int y = y0; y <= y1; y++)
            for (int x = x0; x <= x1; x++) {
                float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), p) / r;
                if (d >= 1f) continue;
                float h = (1f - d * d) * hot;
                int i = y * W + x;
                if (h > heat[i]) { heat[i] = h; old[i] = age; }
            }
    }
}

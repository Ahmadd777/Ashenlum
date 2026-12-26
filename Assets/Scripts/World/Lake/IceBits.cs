using UnityEngine;

// Splinters of ice, and sparks. They jump up, fall, and are gone before they are in the way.
public class IceBits : MonoBehaviour {
    private const float Weight = 42f;
    private static readonly Color[] Tones = { Color.white, new Color(0.87f, 0.95f, 0.97f), new Color(0.56f, 0.74f, 0.83f), new Color(0.36f, 0.55f, 0.7f) };
    private static Sprite dot;

    private SpriteRenderer[] parts;
    private Vector2[] ways;
    private Color[] tones;
    private float age, floor;

    // Off iron they are sparks.
    public static readonly Color[] Hot = { Color.white, new Color(1f, 0.85f, 0.48f), new Color(0.96f, 0.55f, 0.18f), new Color(0.78f, 0.27f, 0.13f) };

    public static void At(Vector2 at, int count, float wide, float force, Color[] tones = null) {
        var b = new GameObject("Bits").AddComponent<IceBits>();
        b.tones = tones ?? Tones;
        b.transform.position = at;
        b.Make(count, wide, force);
    }

    private void Make(int count, float wide, float force) {
        if (dot == null) {
            var t = new Texture2D(1, 1) { filterMode = FilterMode.Point };
            t.SetPixel(0, 0, Color.white);
            t.Apply();
            dot = Sprite.Create(t, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0.5f), PixelWorld.DotsPerUnit);
        }
        parts = new SpriteRenderer[count];
        ways = new Vector2[count];
        for (int i = 0; i < count; i++) {
            var p = new GameObject("Bit").AddComponent<SpriteRenderer>();
            p.transform.SetParent(transform, false);
            p.transform.localPosition = new Vector3(Random.Range(-wide, wide), Random.Range(0f, 0.4f), 0f);
            p.transform.localScale = new Vector3(Random.Range(2, 6), Random.Range(2, 5), 1f);
            p.sharedMaterial = PixelWorld.Plain;
            p.sprite = dot;
            p.sortingOrder = 44;
            p.color = tones[i % tones.Length];
            ways[i] = new Vector2(p.transform.localPosition.x / Mathf.Max(wide, 0.1f) * force * 0.45f + Random.Range(-2f, 2f), Random.Range(0.45f, 1f) * force);
            parts[i] = p;
        }
    }

    private void Update() {
        age += Time.deltaTime;
        if (age > 0.85f) { Destroy(gameObject); return; }
        for (int i = 0; i < parts.Length; i++) {
            ways[i].y -= Weight * Time.deltaTime;
            parts[i].transform.localPosition += (Vector3)(ways[i] * Time.deltaTime);
            if (age > 0.55f) parts[i].enabled = Mathf.Repeat(age * 20f + i, 2f) < 1f;
        }
    }
}

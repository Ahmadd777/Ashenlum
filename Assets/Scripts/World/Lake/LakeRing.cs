using UnityEngine;

// The light that runs along the ice when somebody went through it. Both ways, on the line between the two sides.
public class LakeRing : MonoBehaviour {
    private const int Count = 22;
    private const float Time0 = 0.7f;
    private static Sprite dot;

    private readonly SpriteRenderer[] parts = new SpriteRenderer[Count];
    private readonly Vector2[] ways = new Vector2[Count];
    private float age, high;

    public static void At(Vector2 at, float high) {
        var r = new GameObject("Ring in the ice").AddComponent<LakeRing>();
        r.transform.position = at;
        r.high = high;
    }

    private void Start() {
        if (dot == null) {
            var t = new Texture2D(1, 1) { filterMode = FilterMode.Point };
            t.SetPixel(0, 0, Color.white);
            t.Apply();
            dot = Sprite.Create(t, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0.5f), PixelWorld.DotsPerUnit);
        }
        for (int i = 0; i < Count; i++) {
            var p = new GameObject("Drop").AddComponent<SpriteRenderer>();
            p.transform.SetParent(transform, false);
            p.sharedMaterial = PixelWorld.Plain;
            p.sprite = dot;
            p.sortingOrder = 44;
            p.transform.localScale = Vector3.one * (i % 3 == 0 ? 3f : 2f);
            p.color = i % 2 == 0 ? new Color(0.87f, 0.96f, 1f) : new Color(0.56f, 0.78f, 0.93f);
            float side = i % 2 == 0 ? 1f : -1f;
            // Some go up with him, the rest runs along the ice.
            ways[i] = i < 12 ? new Vector2(side * Random.Range(1.5f, 6f), Random.Range(0.5f, 1f) * Mathf.Sqrt(high) * 7f) : new Vector2(side * Random.Range(9f, 26f), Random.Range(0f, 1.5f));
            parts[i] = p;
        }
    }

    private void Update() {
        age += Time.deltaTime;
        if (age >= Time0) { Destroy(gameObject); return; }
        for (int i = 0; i < Count; i++) {
            Vector2 w = ways[i];
            float fall = i < 12 ? 40f : 0f;
            Vector2 at = new Vector2(w.x * age, w.y * age - fall * age * age / 2f);
            parts[i].enabled = at.y > -0.2f && age < Time0 * (0.6f + 0.4f * ((i * 7) % 10) / 10f);
            parts[i].transform.localPosition = new Vector3(Snap(at.x), Snap(at.y), 0f);
        }
    }

    private static float Snap(float v) => Mathf.Round(v * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;
}

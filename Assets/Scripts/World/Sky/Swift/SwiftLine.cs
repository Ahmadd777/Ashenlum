using UnityEngine;

// Where he is going to be. Thin for as long as he can still get out of it, then white and broad for a moment, and whoever stands in it is cut.
public class SwiftLine : MonoBehaviour {
    private const float Wide = 0.55f;
    private static Sprite dot;
    // Only for lines, for the same reason as in Gloom.
    private static Material own;
    private SpriteRenderer look, rim;
    private Vector2 a, b;
    private float born, tell, cutAt = -1f;

    public bool Cut => cutAt >= 0f;
    public Vector2 A => a;
    public Vector2 B => b;
    public float Age => Time.time - born;
    public float Due => born + tell - Time.time;

    public static SwiftLine Draw(Vector2 from, Vector2 to, float tell, Material plain) {
        if (dot == null) {
            var t = new Texture2D(1, 1) { filterMode = FilterMode.Point };
            t.SetPixel(0, 0, Color.white);
            t.Apply();
            dot = Sprite.Create(t, new Rect(0, 0, 1, 1), new Vector2(0.5f, 0.5f), 1f);
        }
        if (own == null) own = new Material(plain);
        var l = new GameObject("Line").AddComponent<SwiftLine>();
        l.a = from;
        l.b = to;
        l.tell = tell;
        l.born = Time.time;
        l.look = l.gameObject.AddComponent<SpriteRenderer>();
        l.look.sprite = dot;
        l.look.sharedMaterial = own;
        // Above the dark of the last part: a warning nobody can see is no warning.
        l.look.sortingOrder = 61;
        // A dark edge on both sides: one half of the sky here is nearly white.
        l.rim = new GameObject("Rim").AddComponent<SpriteRenderer>();
        l.rim.transform.SetParent(l.transform, false);
        l.rim.sprite = dot;
        l.rim.sharedMaterial = own;
        l.rim.sortingOrder = 60;
        l.rim.color = new Color(0.1f, 0.02f, 0.08f, 0.85f);
        l.transform.position = (from + to) * 0.5f;
        l.transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(to.y - from.y, to.x - from.x) * Mathf.Rad2Deg);
        l.Update();
        return l;
    }

    public void Strike() {
        if (Cut) return;
        cutAt = Time.time;
        SoundManager.PlayFrom(SoundId.MirrorSlash, transform.position);
    }

    // Distance of a point from the way he takes.
    public static float Off(Vector2 p, Vector2 a, Vector2 b) {
        Vector2 d = b - a;
        return Vector2.Distance(p, a + d * Mathf.Clamp01(Vector2.Dot(p - a, d) / Mathf.Max(0.01f, d.sqrMagnitude)));
    }

    // The one who is cut is asked for by his body, not by one point of it: feet, middle, head.
    public bool Meets(Bounds body) {
        for (float k = 0.1f; k < 1f; k += 0.4f) if (Off(new Vector2(body.center.x, Mathf.Lerp(body.min.y, body.max.y, k)), a, b) < Wide) return true;
        return false;
    }

    private void Update() {
        if (look == null) return;
        float long_ = Vector2.Distance(a, b);
        if (!Cut) {
            float k = Mathf.Clamp01((Time.time - born) / tell);
            // The last third is broad: that is the moment to be gone.
            float wide = k > 0.66f ? 0.19f : 0.125f;
            transform.localScale = new Vector3(long_, wide, 1f);
            rim.transform.localScale = new Vector3(1f, (wide + 0.13f) / wide, 1f);
            look.color = k > 0.66f ? new Color(1f, 0.16f, 0.2f) : new Color(0.93f, 0.2f, 0.26f, 0.6f + 0.4f * k);
            return;
        }
        float t = (Time.time - cutAt) / 0.16f;
        if (t >= 1f) { Destroy(gameObject); return; }
        transform.localScale = new Vector3(long_, Mathf.Lerp(Wide * 1.6f, 0.07f, t), 1f);
        rim.transform.localScale = new Vector3(1f, 1.35f, 1f);
        look.color = new Color(1f, 1f, 1f, 1f - t * t);
        rim.color = new Color(0.86f, 0.1f, 0.16f, 0.9f * (1f - t * t));
    }
}

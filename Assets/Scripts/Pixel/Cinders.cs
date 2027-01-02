using UnityEngine;

// Killed by a burning blow he is cinders in little more than half a second: black first, then eaten from the side that was struck.
// Times and colours are the drawing's own (Docs/Studio/Art/dima/life/cinders.py); the eating itself is done by Cinders.shader.
public class Cinders : MonoBehaviour {
    private const float Burns = 0.6f, First = 0.12f, Last = 0.84f, Dots = 16f;
    private const int Steps = 8;

    private struct Spark { public SpriteRenderer picture; public Vector2 from, speed; public float born, life, sway; public int first; }

    private static Shader shader;
    private static Texture2D noise;

    private SpriteRenderer body;
    private Material fire;
    private Sprite[] pictures;
    private Spark[] sparks;
    private float age;

    // away: 1 when the blow threw him to the right, so he burns from the left. flesh: what is drawn of him, without the empty rim of the picture.
    public static bool Leave(SpriteRenderer was, Bounds flesh, float away) {
        if (shader == null) shader = Resources.Load<Shader>("Pixel/Cinders");
        if (noise == null) noise = Resources.Load<Texture2D>("Pixel/CinderNoise");
        if (was == null || was.sprite == null || shader == null || noise == null) return false;

        var c = new GameObject("Cinders").AddComponent<Cinders>();
        c.pictures = PixelSheet.Load("Cinders")["cinder"].frames;
        c.transform.SetPositionAndRotation(was.transform.position, was.transform.rotation);
        c.transform.localScale = was.transform.lossyScale;
        c.body = c.gameObject.AddComponent<SpriteRenderer>();
        c.body.sprite = was.sprite;
        c.body.flipX = was.flipX;
        c.body.sortingLayerID = was.sortingLayerID;
        c.body.sortingOrder = was.sortingOrder;
        c.Prepare(flesh, away >= 0f ? 1f : -1f);
        return true;
    }

    private void Prepare(Bounds flesh, float away) {
        Sprite s = body.sprite;
        Vector3 scale = transform.lossyScale;
        bool mirrored = body.flipX != scale.x < 0f;
        // The flesh in dots of the sheet.
        float dots = s.pixelsPerUnit / Mathf.Max(0.01f, Mathf.Abs(scale.y));
        Vector2 low = ((Vector2)flesh.min - (Vector2)transform.position) * dots, high = ((Vector2)flesh.max - (Vector2)transform.position) * dots;
        if (mirrored) (low.x, high.x) = (-high.x, -low.x);
        Rect r = s.textureRect;
        Vector2 pivot = s.rect.position + s.pivot;
        low = Vector2.Max(low + pivot, r.min);
        high = Vector2.Min(high + pivot, r.max);
        fire = new Material(shader);
        fire.SetTexture("_Noise", noise);
        fire.SetVector("_Cell", new Vector4(r.xMin, r.yMin, r.xMax, r.yMax));
        fire.SetVector("_Body", new Vector4(low.x, low.y, Mathf.Max(1f, high.x - low.x), Mathf.Max(1f, high.y - low.y)));
        // From which side of the SHEET it is eaten.
        fire.SetFloat("_Side", away > 0f != mirrored ? 1f : -1f);
        body.sharedMaterial = fire;

        sparks = new Spark[Mathf.Clamp(Mathf.RoundToInt(flesh.size.x * flesh.size.y * Dots * Dots / 40f), 16, 36)];
        for (int i = 0; i < sparks.Length; i++) {
            Vector2 on = Random.insideUnitCircle * 0.5f;
            float across = away > 0f ? on.x + 0.5f : 0.5f - on.x;
            float when = 0.74f * (0.85f * across + 0.15f * (on.y + 0.5f)) + 0.26f * Random.value;
            var picture = new GameObject("Cinder").AddComponent<SpriteRenderer>();
            // Not a child: the body may be mirrored or scaled.
            picture.sharedMaterial = PixelWorld.Plain;
            picture.sortingLayerID = body.sortingLayerID;
            picture.sortingOrder = body.sortingOrder + 1;
            sparks[i] = new Spark {
                picture = picture,
                from = (Vector2)flesh.center + Vector2.Scale(on, flesh.size),
                speed = new Vector2(Random.Range(4f, 22f) * away, Random.Range(26f, 62f)),
                born = Mathf.Clamp01((when - First) / (Last - First)) * Burns,
                life = Random.Range(0.32f, 0.6f),
                sway = Random.value * 6f,
                first = Mathf.Max(0, Random.Range(-1, 3)),
            };
        }
        Show();
    }

    // With the game's clock: the blow that kills stops it, and he stands there black for that moment.
    private void Update() {
        age += Time.deltaTime;
        if (age > Burns * 2f) { Destroy(gameObject); return; }
        Show();
    }

    private void Show() {
        body.enabled = age < Burns;
        int step = Mathf.Min(Steps, (int)(age / Burns * Steps) + 1);
        fire.SetFloat("_Line", First + (float)step / Steps * (Last - First));
        foreach (Spark s in sparks) {
            float t = age - s.born;
            s.picture.enabled = t >= 0f && t < s.life;
            if (!s.picture.enabled) continue;
            s.picture.sprite = pictures[Mathf.Min(5, (int)(s.first + t / s.life * (6 - s.first)))];
            Vector2 at = s.from * Dots + new Vector2(s.speed.x * t + 1.5f * Mathf.Sin(s.sway + t * 9f), s.speed.y * t - 14f * t * t);
            s.picture.transform.position = new Vector3(Mathf.Round(at.x) / Dots, Mathf.Round(at.y) / Dots, transform.position.z);
        }
    }

    private void OnDestroy() {
        if (fire != null) Destroy(fire);
        if (sparks == null) return;
        foreach (Spark s in sparks) if (s.picture != null) Destroy(s.picture.gameObject);
    }
}

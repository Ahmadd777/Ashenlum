using UnityEngine;

// A streak or a ring of light that thins out and is gone. Drawn in code, so a weapon needs no prefab.
public class LightFlash : MonoBehaviour {
    private const float Life = 0.18f;
    private static Material material;

    private LineRenderer line;
    private float width, age;

    public static void Streak(Vector2 from, Vector2 to, float width, Color color) => Make(new Vector3[] { from, to }, width, color, false);

    public static void Ring(Vector2 at, float radius, float width, Color color) {
        var points = new Vector3[32];
        for (int i = 0; i < points.Length; i++) {
            float a = i * Mathf.PI * 2f / points.Length;
            points[i] = at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * radius;
        }
        Make(points, width, color, true);
    }

    private static void Make(Vector3[] points, float width, Color color, bool loop) {
        if (material == null) material = new Material(Shader.Find("Sprites/Default"));
        var flash = new GameObject("Light flash").AddComponent<LightFlash>();
        LineRenderer l = flash.line = flash.gameObject.AddComponent<LineRenderer>();
        flash.width = width;
        l.sharedMaterial = material;
        l.positionCount = points.Length;
        l.SetPositions(points);
        l.loop = loop;
        l.startColor = color;
        l.endColor = loop ? color : new Color(color.r, color.g, color.b, 0.2f);
        l.widthMultiplier = width;
        l.sortingOrder = 50;
    }

    private void Update() {
        age += Time.deltaTime;
        if (age >= Life) { Destroy(gameObject); return; }
        line.widthMultiplier = width * (1f - age / Life);
    }
}

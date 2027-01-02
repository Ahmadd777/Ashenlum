using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

// What can be hit of a creature is what is drawn of it. One box on the chest missed every head that was bent down, stuck or lying, and answered in empty
// air when it leaned away. The box itself stays, for walking and standing; the hero's blows ask this shape instead, and it changes with every picture.
// The shapes are read off the sheets by Tools/art/pixel/flesh.py.
public class Flesh : MonoBehaviour {
    private const float Dots = 16f;

    private static Dictionary<string, Vector2[]> shapes;

    // Strikes that are part of the creature's own picture: they hurt only where that picture is. All others (waves, sparks, landings) are drawn by themselves.
    private static readonly HashSet<string> InPicture = new() { "Axe", "Blade", "Shears", "Low", "Anchor", "Beak", "Lamp", "Scoop", "Claws", "Belly", "Jaws", "Lance", "Staff", "Hammer", "Tongue" };

    private SpriteRenderer picture;
    private Collider2D[] boxes;
    private PolygonCollider2D shape;
    public Collider2D Shape => shape;
    private Sprite shown;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void Forget() => shapes = null;

    // On the object that takes the damage. Whatever has no shape in the table keeps its box.
    public static void Attach(GameObject struck, SpriteRenderer picture) {
        if (picture == null || picture.sprite == null || !Known(picture.sprite) || struck.GetComponent<Flesh>() != null) return;
        var flesh = struck.AddComponent<Flesh>();
        flesh.picture = picture;
        flesh.boxes = struck.GetComponents<Collider2D>();
        var go = new GameObject("Flesh") { layer = LayerMask.NameToLayer("Enemy") };
        go.transform.SetParent(struck.transform, false);
        flesh.shape = go.AddComponent<PolygonCollider2D>();
        flesh.shape.isTrigger = true;
        flesh.shape.pathCount = 1;
        flesh.LateUpdate();
    }

    // Does a blow on this collider touch the creature?
    public static bool Counts(Collider2D c) {
        Flesh flesh = c.GetComponentInParent<Flesh>();
        if (flesh == null || c == flesh.shape) return true;
        return System.Array.IndexOf(flesh.boxes, c) < 0 && c.GetComponent<EnemyHitbox>() == null;
    }

    // Does this strike, as it is drawn now, reach him?
    public static bool Reaches(EnemyHitbox strike, SpriteRenderer picture, Bounds him) {
        if (picture == null || picture.sprite == null || !InPicture.Contains(strike.name)) return true;
        if (!Table.TryGetValue("!" + Key(picture.sprite), out Vector2[] p)) return true;
        // A graze is not a hit.
        him.Expand(-0.12f);
        float k = Dots / picture.sprite.pixelsPerUnit;
        var at = new Vector2[p.Length];
        for (int i = 0; i < p.Length; i++) {
            at[i] = picture.transform.TransformPoint(new Vector3(picture.flipX ? -p[i].x * k : p[i].x * k, p[i].y * k));
            if (him.Contains(new Vector3(at[i].x, at[i].y, him.center.z))) return true;
        }
        for (int x = -1; x <= 1; x++)
            for (int y = -2; y <= 2; y++)
                if (Within(at, (Vector2)him.center + new Vector2(him.extents.x * x, him.extents.y * y * 0.5f))) return true;
        return false;
    }

    private static bool Within(Vector2[] p, Vector2 q) {
        bool inside = false;
        for (int i = 0, j = p.Length - 1; i < p.Length; j = i++)
            if (p[i].y > q.y != p[j].y > q.y && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) inside = !inside;
        return inside;
    }

    private void LateUpdate() {
        if (picture == null) return;
        bool on = picture.enabled && picture.sprite != null && BoxOn();
        if (shape.enabled != on) shape.enabled = on;
        if (!on) return;

        if (picture.sprite != shown) {
            shown = picture.sprite;
            if (Table.TryGetValue(Key(shown), out Vector2[] now)) shape.SetPath(0, now);
        }
        // Follows the picture, not the box: a boss is turned and tilted by its picture alone.
        float k = Dots / shown.pixelsPerUnit;
        Transform its = shape.transform, his = picture.transform;
        Vector3 size = his.lossyScale * k, mine = transform.lossyScale;
        if (picture.flipX) size.x = -size.x;
        size = new Vector3(size.x / mine.x, size.y / mine.y, 1f);
        if (its.position != his.position) its.position = his.position;
        if (its.rotation != his.rotation) its.rotation = his.rotation;
        if (its.localScale != size) its.localScale = size;
    }

    // Out of reach whenever its own code says so.
    private bool BoxOn() {
        foreach (Collider2D box in boxes) if (box != null && box.enabled) return true;
        return false;
    }

    private static string Key(Sprite s) => s.texture.name + "/" + s.name;
    private static bool Known(Sprite s) => Table.ContainsKey(Key(s));

    private static Dictionary<string, Vector2[]> Table {
        get {
            if (shapes != null) return shapes;
            shapes = new Dictionary<string, Vector2[]>();
            var text = Resources.Load<TextAsset>("Pixel/Flesh");
            if (text == null) return shapes;
            foreach (string line in text.text.Split('\n')) {
                string[] w = line.Trim().Split(' ');
                if (w.Length < 4) continue;
                var p = new Vector2[w.Length - 1];
                for (int i = 0; i < p.Length; i++) {
                    string[] at = w[i + 1].Split(',');
                    p[i] = new Vector2(float.Parse(at[0], CultureInfo.InvariantCulture), float.Parse(at[1], CultureInfo.InvariantCulture));
                }
                shapes[w[0]] = p;
            }
            return shapes;
        }
    }
}

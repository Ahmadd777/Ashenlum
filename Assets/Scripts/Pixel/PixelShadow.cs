using System.Collections.Generic;
using UnityEngine;

// The dark under the feet of the hero and of everything that lives. Without it a figure floats in front of the picture;
// with it he stands in it (measured in three good games, Docs/study/pixel_gap.md). Hard, flat, as wide as the body.
public class PixelShadow : MonoBehaviour {
    // From this high above the ground nothing is seen of it any more.
    private const float Highest = 6f;
    private static readonly Color Dark = new Color(0.03f, 0.02f, 0.05f, 0.8f);
    private static readonly Dictionary<int, Sprite> ovals = new();

    private SpriteRenderer body, dark;
    private Collider2D box;
    private int ground;

    public static void Under(GameObject who, SpriteRenderer body) {
        if (body == null || who.GetComponent<PixelShadow>() != null) return;
        var box = who.GetComponent<Collider2D>();
        if (box == null) return;
        var shadow = who.AddComponent<PixelShadow>();
        shadow.body = body;
        shadow.box = box;
        shadow.ground = LayerMask.GetMask("Ground");
        shadow.dark = new GameObject("Shadow").AddComponent<SpriteRenderer>();
        shadow.dark.transform.SetParent(who.transform, false);
        shadow.dark.sharedMaterial = PixelWorld.Plain;
        shadow.dark.color = Dark;
        shadow.dark.sortingLayerID = body.sortingLayerID;
        shadow.dark.sortingOrder = body.sortingOrder - 1;
    }

    private void LateUpdate() {
        dark.enabled = false;
        if (body == null || !body.enabled || !body.isVisible || !box.enabled) return;
        Bounds b = box.bounds;
        var from = new Vector2(b.center.x, b.min.y + 0.2f);
        RaycastHit2D under = Physics2D.Raycast(from, Vector2.down, Highest, ground);
        if (!under || under.distance <= 0f) return;

        // A little wider than the box, which is always slimmer than the picture. The higher he is, the smaller it gets.
        float half = b.extents.x * 1.35f * Mathf.Lerp(1f, 0.35f, under.distance / Highest);
        float left = Side(from, under.point.y, -half), right = Side(from, under.point.y, half);
        int wide = Mathf.RoundToInt((left + right) * PixelWorld.DotsPerUnit);
        if (wide < 4) return;

        dark.enabled = true;
        dark.sprite = Oval(wide);
        Transform t = dark.transform;
        t.position = new Vector3(Snap(from.x + (right - left) * 0.5f), Snap(under.point.y), transform.position.z);
        Vector3 s = transform.lossyScale;
        t.localScale = new Vector3(1f / s.x, 1f / s.y, 1f);
    }

    // No shadow hangs in the air past the edge of a ledge.
    private float Side(Vector2 from, float floor, float way) {
        for (int i = 4; i > 0; i--) {
            RaycastHit2D hit = Physics2D.Raycast(from + Vector2.right * (way * i / 4f), Vector2.down, Highest, ground);
            if (hit && Mathf.Abs(hit.point.y - floor) < 0.15f) return Mathf.Abs(way) * i / 4f;
        }
        return 0f;
    }

    private static float Snap(float v) => Mathf.Round(v * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;

    private static Sprite Oval(int wide) {
        if (ovals.TryGetValue(wide, out Sprite known) && known != null) return known;
        int tall = wide > 40 ? 5 : wide > 14 ? 4 : 3;
        var picture = new Texture2D(wide, tall, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, hideFlags = HideFlags.HideAndDontSave };
        for (int y = 0; y < tall; y++) {
            float up = (y + 0.5f) / tall * 2f - 1f, reach = Mathf.Sqrt(1f - up * up) * wide * 0.5f;
            for (int x = 0; x < wide; x++) picture.SetPixel(x, y, Mathf.Abs(x + 0.5f - wide * 0.5f) <= reach ? Color.white : Color.clear);
        }
        picture.Apply();
        // Most of it lies on the near side of the line he stands on: the floor is seen a little from above.
        Sprite oval = Sprite.Create(picture, new Rect(0f, 0f, wide, tall), new Vector2(0.5f, (tall - 1f) / tall), PixelWorld.DotsPerUnit, 0, SpriteMeshType.FullRect);
        oval.hideFlags = HideFlags.HideAndDontSave;
        return ovals[wide] = oval;
    }
}

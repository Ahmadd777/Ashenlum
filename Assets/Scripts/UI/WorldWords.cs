using UnityEngine;

// Words and keys that stand in the world. The ink would scratch them to pieces, so they have a layer of their
// own that the renderer leaves out and draws again after the ink (see InkBuilder).
public static class WorldWords {
    public const string LayerName = "Words";

    private static Sprite soft;

    public static void LiftOverInk(GameObject words) {
        int layer = LayerMask.NameToLayer(LayerName);
        if (layer < 0) return;
        foreach (Transform t in words.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;
    }

    // Quiet behind the words: white letters are lost on a lit wall. Dark in the middle, nothing at the edge.
    public static SpriteRenderer Plate(Transform parent, int order) {
        if (soft == null) {
            const int wide = 64, high = 32;
            var picture = new Texture2D(wide, high, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            for (int y = 0; y < high; y++) {
                for (int x = 0; x < wide; x++) {
                    float u = Mathf.Min(x, wide - 1 - x) / 14f, v = Mathf.Min(y, high - 1 - y) / 10f;
                    picture.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.SmoothStep(0f, 1f, u) * Mathf.SmoothStep(0f, 1f, v)));
                }
            }
            picture.Apply();
            // One unit wide and one unit high, so its scale is its size.
            soft = Sprite.Create(picture, new Rect(0, 0, wide, high), Vector2.one * 0.5f, high);
        }

        var plate = new GameObject("Plate").AddComponent<SpriteRenderer>();
        plate.transform.SetParent(parent, false);
        plate.gameObject.layer = parent.gameObject.layer;
        plate.sharedMaterial = new Material(Shader.Find("Sprites/Default"));
        plate.sprite = soft;
        plate.color = new Color(0.008f, 0.008f, 0.012f, 0.86f);
        plate.sortingOrder = order;
        return plate;
    }

    public static void Fit(SpriteRenderer plate, Vector3 middle, Vector2 size) {
        plate.transform.localPosition = middle;
        plate.transform.localScale = new Vector3(size.x * 0.5f, size.y, 1f);
    }
}

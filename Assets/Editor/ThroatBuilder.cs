using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Tilemaps;

// Hangs a passage between two places (Throat) into the open scene. The picture is the same file on both sides (Tools/art/pixel/throat.py).
public static class ThroatBuilder {
    private const string Art = "Assets/Sprites/Pixel/Places/Throats/";
    // Over the rock of the place, under him.
    private const int Order = 0;

    // above: from the top of the picture down to the middle. reach: how far the camera may go past the middle.
    public static void Set(string picture, float above, Vector2 middle, Vector2 way, string id, string to, string target, Vector2 enter, float reach, float dark = 0f) {
        Transform t = new GameObject("Throat " + id).transform;
        t.SetParent(RegionKit.Root != null ? RegionKit.Root : GameObject.Find("Region").transform, false);
        t.position = middle;
        MireAssets.Set(t.gameObject.AddComponent<Throat>(), "id", id, "sceneToLoad", to, "targetId", target, "way", way);
        // A lit one shows every step, so the next place has to be ready long before the middle.
        if (Mathf.Abs(way.y) < 0.5f) MireAssets.Set(t.GetComponent<Throat>(), "dark", 24f);
        else if (dark > 0f) MireAssets.Set(t.GetComponent<Throat>(), "dark", dark);

        string file = Art + picture + ".png";
        AssetDatabase.ImportAsset(file);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(file), SpriteAlignment.BottomLeft);
        var sprite = AssetDatabase.LoadAssetAtPath<Sprite>(file);
        var r = new GameObject("Picture").AddComponent<SpriteRenderer>();
        r.transform.SetParent(t, false);
        r.sprite = sprite;
        r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        r.sortingOrder = Order;
        Vector2 size = sprite.bounds.size;
        r.transform.position = new Vector3(middle.x - size.x / 2f, middle.y + above - size.y, 0f);

        // Where a loaded game puts him: not in the dark.
        Transform e = new GameObject("Entrance " + id).transform;
        e.SetParent(t, false);
        e.position = enter;
        MireAssets.Set(e.gameObject.AddComponent<SceneEntrance>(), "entranceId", id);
        // One that goes sideways lies inside the outline its place gives.
        if (Mathf.Abs(way.y) > 0.5f) Widen(middle, size.x / 2f, reach, way);
    }

    // The camera has an outline it may not leave. The passage gets its own piece of it.
    private static void Widen(Vector2 middle, float side, float reach, Vector2 way) {
        var rim = GameObject.Find("Camera/Camera Bounds").GetComponent<PolygonCollider2D>();
        Rect all = Rect.MinMaxRect(float.MaxValue, float.MaxValue, float.MinValue, float.MinValue);
        foreach (Vector2 p in rim.GetPath(0)) all = Rect.MinMaxRect(Mathf.Min(all.xMin, p.x), Mathf.Min(all.yMin, p.y), Mathf.Max(all.xMax, p.x), Mathf.Max(all.yMax, p.y));
        float a = Mathf.Max(middle.x - side, all.xMin), b = middle.x + side;
        // Not narrower than what he sees, or the camera would jump aside on the way in.
        float right = Mathf.Max(all.xMax, b);
        rim.SetPath(0, way.y < 0f
            ? new[] { new Vector2(all.xMin, all.yMin), new Vector2(a, all.yMin), new Vector2(a, middle.y - reach), new Vector2(right, middle.y - reach), new Vector2(right, all.yMax), new Vector2(all.xMin, all.yMax) }
            : new[] { all.min, new Vector2(all.xMax, all.yMin), all.max, new Vector2(b, all.yMax), new Vector2(b, middle.y + reach), new Vector2(a, middle.y + reach), new Vector2(a, all.yMax), new Vector2(all.xMin, all.yMax) });
    }

    // The end of the abbey: the shaft has no floor any more. Run after Emberfall was built or drawn.
    [MenuItem("Ashenlum/Places/The way from the abbey down to the hanging town")]
    public static void FromEmberfall() {
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Emberfall.unity");
        foreach (string old in new[] { "Region/DoorToAshfall", "Region/Throat Ember_1" }) { GameObject go = GameObject.Find(old); if (go != null) Object.DestroyImmediate(go); }
        var map = GameObject.Find("Grid/Tilemap").GetComponent<Tilemap>();
        for (int x = 176; x < 184; x++) for (int y = -75; y < -26; y++) map.SetTile(new Vector3Int(x, y, 0), null);
        TilemapDresser.RebuildCollision(map);
        RegionKit.Root = GameObject.Find("Region").transform;
        Set("Emberfall_Town", 36f, new Vector2(180f, -41f), Vector2.down, "Ember_1", "Town", "Town_0", new Vector2(168f, -4.75f), 30f, 24f);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[THROAT] the abbey ends in the town");
    }
}

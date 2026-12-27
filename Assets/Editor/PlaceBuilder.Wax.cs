using System;
using UnityEditor;
using UnityEngine;

// The house of wax (Tools/art/pixel/wax.py, Docs/regions/Wax.md). Nothing in the game leads here.
public static partial class PlaceBuilder {
    [Serializable] private class WaxBook { public float[] candles, pool, stairs, folk_at, hall; public string[] folk; }

    [MenuItem("Ashenlum/Places/The house of wax")]
    public static void Wax() {
        Own["Wax"] = _ => { Candles(); Chair(); };
        Build("Wax");
    }

    private static void Candles() {
        var b = JsonUtility.FromJson<WaxBook>(System.IO.File.ReadAllText(Notes + "Wax.json"));
        var all = new Candle[b.candles.Length / 7];
        for (int i = 0; i < all.Length; i++) {
            float x = b.candles[i * 7], tall = b.candles[i * 7 + 2], top = b.candles[i * 7 + 1] + tall;
            GameObject g = Moves("Candle " + x, x, top);
            SpriteRenderer trunk = Picture(g.transform, "strip_trunk", x, top, -1);
            trunk.sprite = Held("strip_trunk", new Vector2(0.5f, 1f));
            trunk.drawMode = SpriteDrawMode.Tiled;
            trunk.size = new Vector2(3f, tall);
            // A low one may grow: its body goes deep enough into the floor for that.
            float deep = Mathf.Max(tall, 18f);
            MireAssets.Box(g, new Vector2(0f, -deep * 0.5f), new Vector2(3f, deep), false);
            SpriteRenderer cap = Picture(g.transform, "cap", x, top, 0);
            cap.sprite = Held("cap", new Vector2(0.5f, 1f));
            SpriteRenderer flame = Picture(g.transform, "flame_0", x, top, 3);
            flame.sprite = Held("flame_0", new Vector2(0.5f, 0f));
            all[i] = g.AddComponent<Candle>();
            MireAssets.Set(all[i], "tall", tall, "least", b.candles[i * 7 + 4], "melts", b.candles[i * 7 + 5], "trunk", trunk, "flame", flame, "flames", Frames("flame", 2, new Vector2(0.5f, 0f)));
            var k = new GameObject("Wick") { layer = LayerMask.NameToLayer("Breakable") };
            k.transform.SetParent(g.transform, false);
            MireAssets.Box(k, new Vector2(0f, -deep * 0.5f - 0.8f), new Vector2(b.candles[i * 7 + 3] >= 0f ? 4.6f : 7f, deep + 0.4f), true); // wide enough for the fists, which reach only 1.6, but the two of a pair must not be lit by one blow; not up to the top: striking the next one he would light the one he stands on
            MireAssets.Set(k.AddComponent<Wick>(), "candle", all[i]);
        }
        for (int i = 0; i < all.Length; i++) if (b.candles[i * 7 + 3] >= 0f) MireAssets.Set(all[i], "other", all[(int)b.candles[i * 7 + 3]]);

        // A blow asks for the root of whoever struck, so these stand outside of the region, and nobody has swept away those of the last build.
        foreach (Foe old in UnityEngine.Object.FindObjectsByType<Foe>(FindObjectsInactive.Include, FindObjectsSortMode.None)) UnityEngine.Object.DestroyImmediate(old.gameObject);
        foreach (WaxKing old in UnityEngine.Object.FindObjectsByType<WaxKing>(FindObjectsInactive.Include, FindObjectsSortMode.None)) UnityEngine.Object.DestroyImmediate(old.gameObject);
        foreach (BurningStairs old in UnityEngine.Object.FindObjectsByType<BurningStairs>(FindObjectsInactive.Include, FindObjectsSortMode.None)) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var line = new GameObject("Burning stairs");
        line.transform.position = new Vector2(b.stairs[0], b.stairs[1] + b.stairs[2] * 0.5f);
        MireAssets.Box(line, Vector2.zero, new Vector2(1f, b.stairs[2]), true);
        MireAssets.Set(line.AddComponent<BurningStairs>(), "steps", System.Array.FindAll(all, c => b.candles[System.Array.IndexOf(all, c) * 7 + 6] > 0f));

        for (int i = 0; i < b.folk.Length; i++) {
            var one = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Wax/" + b.folk[i] + ".prefab"));
            one.transform.position = new Vector3(b.folk_at[i * 2], b.folk_at[i * 2 + 1] + 0.05f, 0f);
        }

        float wide = b.pool[1] - b.pool[0], mid = (b.pool[0] + b.pool[1]) * 0.5f;
        GameObject p = Moves("Soft wax", mid, b.pool[2]);
        MireAssets.Box(p, new Vector2(0f, -1.5f), new Vector2(wide, 3f), false);
        MireAssets.Set(p.AddComponent<SoftWax>(), "wide", wide);
        // The picture stays where it is, before his feet: he goes down behind it.
        Picture(RegionKit.Scenery, "soft", b.pool[0], b.pool[2] - 2f, 3);
    }

    // The last hall: a floor that sinks, the chair on it, and the King.
    private static void Chair() {
        var b = JsonUtility.FromJson<WaxBook>(System.IO.File.ReadAllText(Notes + "Wax.json"));
        float left = b.hall[0], right = b.hall[1], top = b.hall[2], mid = (left + right) * 0.5f;
        GameObject g = Moves("The floor that sinks", mid, top);
        MireAssets.Box(g, new Vector2(0f, -3f), new Vector2(right - left, 6f), false);
        SpriteRenderer slab = Picture(g.transform, "slab", mid, top, 1);
        slab.sprite = Held("slab", new Vector2(0.5f, 1f));
        SpriteRenderer chair = Picture(g.transform, "chair", mid, top - 0.6f, -1);
        chair.sprite = Held("chair", new Vector2(0.5f, 0f));
        var hall = g.AddComponent<SinkingHall>();

        var he = ((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Wax/The King of Light.prefab"))).GetComponent<WaxKing>();
        he.transform.position = new Vector3(mid, top, 0f);
        Transform l = RegionKit.Child(RegionKit.Root, "Left edge"), r = RegionKit.Child(RegionKit.Root, "Right edge");
        l.position = new Vector3(left, top, 0f);
        r.position = new Vector3(right, top, 0f);
        MireAssets.Set(he, "hall", hall, "leftEdge", l, "rightEdge", r);

        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The King");
        room.position = new Vector3(left + 5f, top + 6f, 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, new Vector2(2f, 12f), true);
        MireAssets.Set(room.gameObject.AddComponent<RegionEncounter>(), "bossId", "WaxKing", "boss", he, "music", "BossKing");
    }
}

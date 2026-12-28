using System;
using UnityEditor;
using UnityEngine;

// The top of the needle (Tools/art/pixel/swift.py, Docs/regions/Swift.md). A try-out: nothing in the game leads here yet.
public static partial class PlaceBuilder {
    [Serializable] private class SwiftBook { public float[] swift, road, wind, wind2, ruin, rope; public Thorn[] thorns; public Ledge[] perches; }
    [Serializable] private class Thorn { public string file; public float[] at, box, to; public float round, ahead; public bool pogo; }
    [Serializable] private class Ledge { public float x, y, wide; public bool first, top; }

    [MenuItem("Ashenlum/Places/The top of the needle")]
    public static void Needle() {
        Own["Swift"] = _ => { Perch(); Road(); };
        Build("Swift");
    }

    private static void Perch() {
        var b = JsonUtility.FromJson<SwiftBook>(System.IO.File.ReadAllText(Notes + "Swift.json"));
        foreach (Swift old in UnityEngine.Object.FindObjectsByType<Swift>(FindObjectsInactive.Include, FindObjectsSortMode.None)) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var he = ((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Sky/The Swift.prefab"))).GetComponent<Swift>();
        he.transform.position = new Vector3((b.swift[0] + b.swift[1]) * 0.5f, b.swift[2] + 8f, 0f);
        Transform l = RegionKit.Child(RegionKit.Root, "Left edge"), r = RegionKit.Child(RegionKit.Root, "Right edge");
        l.position = new Vector3(b.swift[0], b.swift[2], 0f);
        r.position = new Vector3(b.swift[1], b.swift[2], 0f);
        MireAssets.Set(he, "leftEdge", l, "rightEdge", r);
        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The Swift");
        room.position = new Vector3(b.swift[0] + 18f, b.swift[2] + 7f, 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, new Vector2(18f, 13f), true);
        MireAssets.Set(room.gameObject.AddComponent<RegionEncounter>(), "bossId", "Swift", "boss", he, "music", "BossKing");
    }

    // What ends a try, and where he comes back to.
    private static void Road() {
        var b = JsonUtility.FromJson<SwiftBook>(System.IO.File.ReadAllText(Notes + "Swift.json"));
        Transform all = RegionKit.Child(RegionKit.Root, "The Swift's Road");
        MireAssets.Set(all.gameObject.AddComponent<SwiftRoad>(), "feather", Held("feather", new Vector2(0.5f, 0.5f)), "plain", AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"), "from", b.road[0], "to", b.road[1]);
        foreach (float[] wind in new[] { b.wind, b.wind2 })
            MireAssets.Set(RegionKit.Child(all, "The wind " + wind[0]).gameObject.AddComponent<SwiftWind>(), "from", wind[0], "to", wind[1], "left", wind[2], "right", wind[3], "threads", Mathf.RoundToInt(wind[1] - wind[0]), "plain", AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        Transform fall = RegionKit.Child(all, "The tower falls");
        SpriteRenderer heap = Picture(fall, "heap", 22f, b.ruin[0] - 40f, 6);
        heap.sprite = Held("heap", new Vector2(0.5f, 1f - 8f / 416f));
        heap.transform.position = new Vector3(28f, b.ruin[0] - 10f, 0f);
        var bricks = new UnityEngine.Object[14];
        for (int i = 0; i < bricks.Length; i++) {
            SpriteRenderer brick = Picture(fall, "brick", 28f, b.ruin[0], 0);
            brick.sprite = Held("brick", new Vector2(0.5f, 0.5f));
            bricks[i] = brick;
        }
        MireAssets.Set(fall.gameObject.AddComponent<SwiftRuin>(), "from", b.ruin[0], "to", b.ruin[1], "heap", heap, "bricks", bricks);
        Transform down = RegionKit.Root.Find("Down");
        MireAssets.Set(down.gameObject.AddComponent<OnlyAfter>(), "bossId", "Swift", "way", down.GetComponent<Collider2D>(), "picture", Picture(down, "rope", b.rope[0], b.rope[1], 3));
        foreach (Thorn t in b.thorns) {
            Vector2 mid = new((t.box[0] + t.box[2]) * 0.5f, (t.box[1] + t.box[3]) * 0.5f), size = new(t.box[2] - t.box[0], t.box[3] - t.box[1]);
            var g = new GameObject(t.file) { layer = LayerMask.NameToLayer(t.pogo ? "Breakable" : "Spike") };
            g.transform.SetParent(all, false);
            g.transform.position = mid;
            MireAssets.Box(g, Vector2.zero, size, true);
            SpriteRenderer look = Picture(g.transform, t.file, t.at[0], t.at[1], 2);
            var thorn = g.AddComponent<SwiftThorn>();
            if (t.round > 0f) MireAssets.Set(thorn, "a", mid, "b", new Vector2(t.to[0], t.to[1]), "round", t.round, "ahead", t.ahead, "picture", look.transform);
            if (t.pogo) MireAssets.Set(g.AddComponent<PogoTarget>(), "pogoMultiplier", 1.15f);
        }
        foreach (Ledge l in b.perches) {
            Transform g = RegionKit.Child(all, l.top ? "The last perch" : "Perch " + l.y);
            g.position = new Vector3(l.x, l.y, 0f);
            MireAssets.Box(g.gameObject, new Vector2(0f, 0.8f), new Vector2(l.wide, 1.4f), true);
            var perch = g.gameObject.AddComponent<SwiftPerch>();
            MireAssets.Set(perch, "first", l.first, "top", l.top);
            if (!l.top) continue;
            var words = new GameObject("Time and falls").AddComponent<TMPro.TextMeshPro>();
            words.transform.SetParent(g, false);
            words.transform.localPosition = new Vector3(28f - l.x, 5.2f, 0f);
            words.rectTransform.sizeDelta = new Vector2(12f, 6f);
            words.alignment = TMPro.TextAlignmentOptions.Center;
            words.fontSize = 12f;
            words.sortingOrder = 6;
            DotLetters.Set(words);
            MireAssets.Set(perch, "says", words);
        }
    }
}

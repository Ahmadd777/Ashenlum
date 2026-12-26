using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

// The parts only the painted book has: lines that are read away under him, and loose pages that a flame opens (Tools/art/pixel/book.py).
public static partial class PlaceBuilder {
    [Serializable] private class Word { public string file; public float x, w; }
    [Serializable] private class Reading { public string name; public float y, speed, back; public Word[] words; }
    [Serializable] private class Leaf { public string name; public float x, y, high; }

    [Serializable] private class Told { public int deed; public float x, y; }
    [Serializable] private class Desk { public float left, right, floor, at, x, y; }

    // The page nobody has written on yet, and whoever keeps it.
    // What the book writes about whoever plays it.
    private static void Tales(Told[] told) {
        foreach (Told l in told) {
            Transform t = RegionKit.Child(RegionKit.Root, "About him " + l.deed);
            t.position = new Vector3(l.x, l.y, 0f);
            MireAssets.Set(t.gameObject.AddComponent<Chronicle>(), "line", BookAssets.Writes(t), "deed", l.deed);
        }
    }

    private static void Clerk(Desk s) {
        Transform t = RegionKit.Child(RegionKit.Root, "The empty page");
        var gates = new Object[2];
        for (int i = 0; i < 2; i++) {
            // He comes from the right. The way on is behind it.
            var g = new GameObject(i == 0 ? "Red margin, in" : "Red margin, on") { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(t, false);
            g.transform.position = new Vector3(i == 0 ? s.right : s.left, s.floor, 0f);
            Object[] frames = Frames("ink_gate", 3, new Vector2(0.5f, 0f));
            SpriteRenderer look = Picture(g.transform, "ink_gate_0", g.transform.position.x, s.floor, 4);
            look.sprite = (Sprite)frames[0];
            MireAssets.Set(look.gameObject.AddComponent<Flames>(), "picture", look, "frames", frames, "perSecond", 6f);
            MireAssets.Box(g, new Vector2(0f, 12f), new Vector2(1f, 24f), false);
            gates[i] = g;
        }
        // The same page with nobody crossed out. It lies over the other one once the Librarian is dead.
        SpriteRenderer names = Picture(t, "empty_true", s.left, s.floor, -8);
        names.sprite = Held("empty_true", Vector2.zero);
        names.transform.position = new Vector3(s.left, s.floor, 0f);
        MireAssets.Set(names.gameObject.AddComponent<GivenBack>(), "names", names);
        // Not under Region, like the others: a blow asks for the root of whoever struck.
        foreach (Librarian old in Object.FindObjectsByType<Librarian>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(old.gameObject);
        var she = ((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(BookAssets.Boss))).GetComponent<Librarian>();
        she.transform.position = new Vector3(s.at, s.floor, 0f);
        Transform Edge(string name, float x) { Transform e = RegionKit.Child(t, name); e.position = new Vector3(x, s.floor, 0f); return e; }
        MireAssets.Set(she, "leftEdge", Edge("Left edge", s.left + 0.8f), "rightEdge", Edge("Right edge", s.right - 0.8f));
        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The Librarian");
        room.position = new Vector3(s.x, s.floor + 8f, 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, new Vector2(s.right - s.left - 8f, 16f), true);
        var meets = room.gameObject.AddComponent<RegionEncounter>();
        MireAssets.Set(meets, "bossId", "HollowLibrarian", "boss", she, "music", "BossLibrarian", "stillPicture", true, "middle", new Vector2(s.x, s.y), "wayOn", true, "gates", gates,
            "gifts", new Object[] { AssetDatabase.LoadAssetAtPath<Object>("Assets/Data/Abilities/Lantern - Core.asset"), AssetDatabase.LoadAssetAtPath<Object>("Assets/Data/Strengths/StrengthUpgrade.asset") });
    }

    [MenuItem("Ashenlum/Places/The painted book")]
    public static void Pages() {
        BookAssets.Build();
        Build("Book");
    }

    private static void Write(Reading l) {
        Transform t = RegionKit.Child(RegionKit.Root, l.name);
        var looks = new Object[l.words.Length];
        var grounds = new Object[l.words.Length];
        for (int i = 0; i < l.words.Length; i++) {
            Word w = l.words[i];
            var g = new GameObject(w.file) { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(t, false);
            g.transform.position = new Vector3(w.x, l.y, 0f);
            var e = g.AddComponent<EdgeCollider2D>();
            e.points = new[] { Vector2.zero, new Vector2(w.w, 0f) };
            Through(e);
            SpriteRenderer look = Picture(g.transform, w.file, w.x, l.y, -2);
            // The golden rule lies two dots under the top of the picture.
            float high = look.sprite.rect.height;
            look.sprite = Held(w.file, new Vector2(0f, (high - 2f) / high));
            looks[i] = look;
            grounds[i] = e;
        }
        SpriteRenderer quill = Picture(t, "quill", l.words[0].x, l.y, 3);
        quill.sprite = Held("quill", new Vector2(0.42f, 0f));
        MireAssets.Set(t.gameObject.AddComponent<ReadLine>(), "words", looks, "grounds", grounds, "reader", quill, "speed", l.speed, "back", l.back);
    }

    private static void Across(Leaf l) {
        var g = new GameObject("Loose page " + l.name) { layer = LayerMask.NameToLayer("Breakable") };
        g.transform.SetParent(RegionKit.Root, false);
        g.transform.position = new Vector3(l.x, l.y, 0f);
        MireAssets.Box(g, new Vector2(0f, l.high * 0.5f), new Vector2(2.4f, l.high), false);
        Object[] frames = Enumerable.Range(0, 7).Select(i => (Object)Held(l.name + "_" + i, new Vector2(0.5f, 0f))).ToArray();
        SpriteRenderer look = Picture(g.transform, l.name + "_0", l.x, l.y, 3);
        look.sprite = (Sprite)frames[0];
        MireAssets.Set(g.AddComponent<LoosePage>(), "pageId", "book_" + l.name, "picture", look, "blocker", g.GetComponent<Collider2D>(), "frames", frames);
    }
}

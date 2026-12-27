using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

// The parts only the tied-down sky has: roads of wind, and pieces of towers that fly when somebody opens their chain (Tools/art/pixel/sky.py).
public static partial class PlaceBuilder {
    [Serializable] private class Stream { public string name; public float x, y, half, speed, turns, offset; public float[] to; public int count; }
    [Serializable] private class Tied { public string name; public float x, y, rise, wide, high, peg, foot; }
    [Serializable] private class Cock { public float x, y; public int stream; }
    [Serializable] private class Nest { public float left, right, floor, at, x, y, high; }

    [MenuItem("Ashenlum/Places/The tied-down sky")]
    public static void Sky() {
        SkyAssets.Build();
        Build("Sky");
    }

    private static void Roost(Nest s) {
        Transform t = RegionKit.Child(RegionKit.Root, "The nest");
        var gates = new Object[2];
        for (int i = 0; i < 2; i++) {
            // He comes from the right. The way on is behind her.
            var g = new GameObject(i == 0 ? "Wall of wind, in" : "Wall of wind, on") { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(t, false);
            g.transform.position = new Vector3(i == 0 ? s.right - 0.5f : s.left + 0.5f, s.floor, 0f);
            Object[] frames = Frames("windwall", 3, new Vector2(0.5f, 0f));
            SpriteRenderer look = Picture(g.transform, "windwall_0", g.transform.position.x, s.floor, 4);
            look.sprite = (Sprite)frames[0];
            MireAssets.Set(look.gameObject.AddComponent<Flames>(), "picture", look, "frames", frames, "perSecond", 14f);
            // It goes on over the clouds.
            SpriteRenderer above = Picture(g.transform, "windwall_0", g.transform.position.x, s.floor + 22f, 4);
            above.sprite = (Sprite)frames[0];
            MireAssets.Set(above.gameObject.AddComponent<Flames>(), "picture", above, "frames", frames, "perSecond", 14f);
            MireAssets.Box(g, new Vector2(0f, 24f), new Vector2(1.2f, 48f), false);
            gates[i] = g;
        }

        // Not under Region, like the others: a blow asks for the root of whoever struck.
        foreach (Matriarch old in Object.FindObjectsByType<Matriarch>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(old.gameObject);
        var she = ((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(SkyAssets.Boss))).GetComponent<Matriarch>();
        she.transform.position = new Vector3(s.at, s.floor, 0f);
        Transform Edge(string name, float x) { Transform e = RegionKit.Child(t, name); e.position = new Vector3(x, s.floor, 0f); return e; }
        MireAssets.Set(she, "leftEdge", Edge("Left edge", s.left + 1.1f), "rightEdge", Edge("Right edge", s.right - 1.1f));

        WindStream Road(string name, bool right, float up, float half, float speed, int count, bool picture) {
            var w = new GameObject(name);
            w.transform.SetParent(t, false);
            w.transform.position = new Vector3(right ? s.left - 3f : s.right + 3f, s.floor + up, 0f);
            WindStream road = w.AddComponent<WindStream>();
            // The lines of the first road lie almost level.
            MireAssets.Set(road, "to", new Vector2((right ? 1f : -1f) * (s.right - s.left + 6f), 0f), "half", half, "speed", speed, "count", count, "picture", picture, "order", 5, "material", plain,
                "lines", Enumerable.Range(0, 3).Select(k => (Object)Middle("level_" + k)).ToArray());
            w.SetActive(false);
            return road;
        }
        var rise = new GameObject("What she passes").AddComponent<Rising>();
        rise.transform.SetParent(t, false);
        string[] what = { "puff_0", "pass_0", "puff_1", "pass_1", "puff_0", "pass_2", "puff_1", "loose_chain", "puff_0", "loose_chain" };
        float[] fast = { 5f, 4f, 7f, 5.5f, 11f, 4.6f, 9f, 13f, 14f, 15f };
        var things = new Object[what.Length];
        for (int i = 0; i < what.Length; i++) {
            SpriteRenderer r = Picture(rise.transform, what[i], s.left + (s.right - s.left) * ((i * 0.37f + 0.12f) % 1f), s.high + 30f, fast[i] > 10f ? -9 : -11 - (fast[i] < 6f ? 1 : 0));
            r.sprite = Middle(what[i]);
            // A bright cloud that lies level looks like something to stand on.
            if (what[i].StartsWith("puff")) r.color = new Color(1f, 1f, 1f, 0.35f);
            things[i] = r;
        }
        var so = new SerializedObject(rise);
        SerializedProperty speeds = so.FindProperty("speeds");
        speeds.arraySize = fast.Length;
        for (int i = 0; i < fast.Length; i++) speeds.GetArrayElementAtIndex(i).floatValue = fast[i];
        so.ApplyModifiedPropertiesWithoutUndo();
        MireAssets.Set(rise, "things", things, "left", s.left, "right", s.right, "low", s.high - 20f, "high", s.high + 20f);
        var from = new GameObject("Under him");
        from.transform.SetParent(t, false);
        WindStream under = from.AddComponent<WindStream>();
        MireAssets.Set(under, "to", new Vector2(0f, 26f), "half", 2.6f, "speed", 34f, "count", 16, "picture", true, "order", 5, "material", plain, "lines", Enumerable.Range(0, 3).Select(k => (Object)Middle("rise_" + k)).ToArray());
        from.SetActive(false);
        MireAssets.Set(she, "warns", new Object[] { Road("Warning, right", true, 1.7f, 1.5f, 34f, 16, true), Road("Warning, left", false, 1.7f, 1.5f, 34f, 16, true) },
            "gales", new Object[] { Road("Gale, right", true, 5.5f, 5.5f, 11f, 26, false), Road("Gale, left", false, 5.5f, 5.5f, 11f, 26, false) }, "rising", rise, "under", under, "low", new Vector2(s.x, s.y), "high", new Vector2(s.x, s.high));

        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The Matriarch");
        room.position = new Vector3(s.x, s.y, 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, new Vector2(s.right - s.left - 9f, 15f), true);
        var meets = room.gameObject.AddComponent<RegionEncounter>();
        // The old name of the lady of this region: seals and saves ask for it.
        MireAssets.Set(meets, "bossId", "HarpyMatriarch", "boss", she, "music", "BossMatriarch", "stillPicture", true, "middle", new Vector2(s.x, s.y), "wayOn", true, "gates", gates,
            "gifts", new Object[] { AssetDatabase.LoadAssetAtPath<Object>("Assets/Data/Abilities/DoubleJump - Core.asset"), AssetDatabase.LoadAssetAtPath<Object>("Assets/Data/Strengths/StrengthUpgrade.asset") });
    }

    private static void Blow(Book book) {
        var roads = new WindStream[book.streams.Length];
        for (int i = 0; i < roads.Length; i++) {
            Stream s = book.streams[i];
            var t = new GameObject("Wind " + i);
            t.transform.SetParent(RegionKit.Root, false);
            t.transform.position = new Vector3(s.x, s.y, 0f);
            roads[i] = t.AddComponent<WindStream>();
            MireAssets.Set(roads[i], "to", new Vector2(s.to[0], s.to[1]), "half", s.half, "speed", s.speed, "turns", s.turns, "offset", s.offset, "count", s.count, "material", plain,
                "lines", Enumerable.Range(0, 3).Select(k => (Object)Middle(s.name + "_" + k)).ToArray());
        }
        foreach (Cock v in book.vanes ?? new Cock[0]) {
            Object[] looks = Frames("vane", 3, new Vector2(20.5f / 41f, 0f));
            SpriteRenderer r = Picture(RegionKit.Scenery, "vane_0", v.x, v.y, -1);
            r.sprite = (Sprite)looks[0];
            MireAssets.Set(r.gameObject.AddComponent<Vane>(), "wind", roads[v.stream], "picture", r, "looks", looks);
        }
        foreach (Glow f in book.flags ?? new Glow[0]) {
            Object[] frames = Frames("flag", 3, new Vector2(0f, 0.5f));
            SpriteRenderer r = Picture(RegionKit.Scenery, "flag_0", f.x, f.y, -4);
            r.sprite = (Sprite)frames[0];
            MireAssets.Set(r.gameObject.AddComponent<Flames>(), "picture", r, "frames", frames, "perSecond", 6f);
        }
        foreach (Tied s in book.tied ?? new Tied[0]) {
            GameObject t = Moves("Tied stone " + s.x, s.x, s.y);
            SpriteRenderer look = Picture(t.transform, s.name, s.x, s.y, -3);
            float high = look.sprite.rect.height;
            // Its top edge lies ten dots under the top of the picture.
            look.sprite = Held(s.name, new Vector2(0.5f, (high - 10f) / high));
            MireAssets.Box(t, new Vector2(0f, -s.high * 0.4f), new Vector2(s.wide, s.high * 0.8f), false);
            SpriteRenderer chain = Picture(t.transform, "strip_chain", s.x - 0.5f, s.y - s.high * 0.8f, -5);
            chain.sprite = Held("strip_chain", new Vector2(0.5f, 1f));
            chain.drawMode = SpriteDrawMode.Tiled;
            chain.size = new Vector2(1f, chain.transform.position.y - s.foot);
            Sprite shut = Held("peg_shut", new Vector2(0.5f, 0f)), open = Held("peg_open", new Vector2(0.5f, 0f));
            var post = new GameObject("Peg") { layer = LayerMask.NameToLayer("Breakable") };
            post.transform.SetParent(t.transform, false);
            post.transform.localPosition = new Vector3(s.peg, 0f, 0f);
            SpriteRenderer p = Picture(post.transform, "peg_shut", s.x + s.peg, s.y, 0);
            p.sprite = shut;
            MireAssets.Box(post, new Vector2(0f, 1f), new Vector2(1.6f, 2f), true);
            var peg = post.AddComponent<TetherPeg>();
            var stone = t.AddComponent<TiedStone>();
            MireAssets.Set(peg, "stone", stone, "picture", p, "shut", shut, "open", open);
            MireAssets.Set(stone, "rise", s.rise, "foot", s.foot, "chain", chain, "picture", look.transform, "peg", peg);
        }
    }
}

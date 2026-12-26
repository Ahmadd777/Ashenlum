using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

// The parts only the engine has: its beat, and everything that moves on it (Tools/art/pixel/engine.py).
public static partial class PlaceBuilder {
    [Serializable] private class Turning { public string name; public int count, every, turns, steps, order; public float x, y, radius, follow; }
    [Serializable] private class Falling { public float x, low, lift, w, h; public int falls; public bool sleeps; }
    [Serializable] private class Loft { public float left, right, floor, at, x, y; }
    [Serializable] private class Rod { public float x, y, far, wide; public float[] way; public string pattern; public bool throws; }
    [Serializable] private class Moving { public float x, y, wide, speed; }
    [Serializable] private class Burning { public string name; public int count, order; public float x, y; }

    [MenuItem("Ashenlum/Places/The engine")]
    public static void Engine() => Build("Engine");

    private static Object[] Frames(string name, int count, Vector2 at) => Enumerable.Range(0, count).Select(i => (Object)Held(name + "_" + i, at)).ToArray();

    private static GameObject Moves(string name, float x, float y) {
        var t = new GameObject(name) { layer = LayerMask.NameToLayer("Ground") };
        t.transform.SetParent(RegionKit.Root, false);
        t.transform.position = new Vector3(x, y, 0f);
        var rb = t.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        return t;
    }

    // The Waker's loft: two shutters, the hammers under its roof, and he himself.
    private static void Crow(Loft s) {
        Transform t = RegionKit.Child(RegionKit.Root, "The loft");
        var gates = new Object[2];
        for (int i = 0; i < 2; i++) {
            string file = i == 0 ? "shutter" : "shutter_low";
            var g = new GameObject(file) { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(t, false);
            g.transform.position = new Vector3(i == 0 ? s.left : s.right, s.floor, 0f);
            // Behind the roof it comes out of.
            SpriteRenderer look = Picture(g.transform, file, g.transform.position.x, s.floor, -4);
            look.sprite = Held(file, new Vector2(0.5f, 0f));
            float high = look.sprite.bounds.size.y;
            MireAssets.Box(g, new Vector2(0f, high / 2f), new Vector2(look.sprite.bounds.size.x, high), false);
            MireAssets.Set(g.AddComponent<FallingGate>(), "picture", look.transform, "high", high);
            gates[i] = g;
        }

        // Not under Region, like the others: a blow asks for the root of whoever struck.
        foreach (Waker old in Object.FindObjectsByType<Waker>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(old.gameObject);
        var he = ((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(EngineAssets.Boss))).GetComponent<Waker>();
        he.transform.position = new Vector3(s.at, s.floor, 0f);
        Transform Edge(string name, float x) { Transform e = RegionKit.Child(t, name); e.position = new Vector3(x, s.floor, 0f); return e; }
        MireAssets.Set(he, "leftEdge", Edge("Left edge", s.left + 0.9f), "rightEdge", Edge("Right edge", s.right - 1.4f));
        // The one in the middle first: everybody can see what it does to the little one.
        Hammer[] over = Object.FindObjectsByType<Hammer>(FindObjectsSortMode.None).Where(h => h.transform.position.y > s.floor && h.transform.position.x > s.left && h.transform.position.x < s.right)
            .OrderBy(h => Mathf.Abs(h.transform.position.x - s.x)).ToArray();

        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The Waker");
        room.position = new Vector3(s.x, s.y, 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, new Vector2(s.right - s.left - 9f, 20f), true);
        var meets = room.gameObject.AddComponent<RegionEncounter>();
        // The old name of the lord of this region: seals and saves ask for it.
        MireAssets.Set(meets, "bossId", "ForgeWarden", "boss", he, "music", "BossWarden", "stillPicture", true, "middle", new Vector2(s.x, s.y), "wayOn", true);
        void Fill(Object on, string field, params Object[] with) {
            var so = new SerializedObject(on);
            SerializedProperty list = so.FindProperty(field);
            list.arraySize = with.Length;
            for (int i = 0; i < with.Length; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = with[i];
            so.ApplyModifiedPropertiesWithoutUndo();
        }
        Fill(he, "hammers", over);
        Fill(meets, "gates", gates);
        Fill(meets, "gifts", AssetDatabase.LoadAssetAtPath<Object>("Assets/Data/Abilities/WallJump - Core.asset"));
    }

    // The one who still comes to work. What he says and what he does for money is as it was in the old works.
    private static void Forge(float x, float y) {
        var go = new GameObject("Old Smith");
        go.transform.SetParent(RegionKit.Root, false);
        go.transform.position = new Vector3(x, y, 0f);
        Dictionary<string, Sprite> art = GlassAssets.Sheet("Smith");
        SpriteRenderer sr = MireAssets.Renderer(new GameObject("Owl"), art["idle_0"], -1, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        sr.transform.SetParent(go.transform, false);
        SpriteClips clips = MireAssets.Clips(sr.gameObject, sr, art, "idle", new Dictionary<string, (float, bool)> { ["idle"] = (0.42f, true), ["work"] = (0.18f, false) });
        MireAssets.Set(go.AddComponent<Smith>(), "clips", clips);
        MireAssets.Box(go, new Vector2(0.6f, 1.5f), new Vector2(5.4f, 3f), true);
        WorldBuilder.Prompt(go.transform, new Vector2(0f, 4.6f));
        var shop = go.AddComponent<Shop>();
        var so = new SerializedObject(shop);
        so.FindProperty("shopId").stringValue = "smith";
        so.FindProperty("greeting").objectReferenceValue = AssetDatabase.LoadAssetAtPath<Conversation>("Assets/Data/Dialogue/Smith.asset");
        SerializedProperty stock = so.FindProperty("stock");
        stock.arraySize = 1;
        stock.GetArrayElementAtIndex(0).FindPropertyRelative("good").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ShopGood>("Assets/Data/Strengths/StrengthUpgrade.asset");
        stock.GetArrayElementAtIndex(0).FindPropertyRelative("limit").intValue = 0;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Wind(Book book) {
        var beat = new GameObject("Beat").AddComponent<Beat>();
        beat.transform.SetParent(RegionKit.Root, false);
        var so = new SerializedObject(beat);
        SerializedProperty blows = so.FindProperty("blows");
        blows.arraySize = 4;
        for (int i = 0; i < 4; i++) blows.GetArrayElementAtIndex(i).intValue = (int)SoundId.BeatOne + i;
        so.ApplyModifiedPropertiesWithoutUndo();

        foreach (Turning w in book.wheels) {
            Object[] frames = Frames(w.name, w.count, new Vector2(0.5f, 0.5f));
            SpriteRenderer r = Picture(RegionKit.Scenery, w.name + "_0", w.x, w.y, w.order);
            r.sprite = (Sprite)frames[0];
            if (w.follow != 0f) MireAssets.Set(r.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(w.follow, w.follow), "anchor", new Vector2(w.x, w.y));
            var steps = new Object[w.steps];
            for (int i = 0; i < w.steps; i++) {
                float a = i * Mathf.PI * 2f / w.steps;
                GameObject s = Moves("Step " + i, w.x + Mathf.Cos(a) * w.radius, w.y + Mathf.Sin(a) * w.radius);
                Picture(s.transform, "step", s.transform.position.x, s.transform.position.y, w.order + 1).sprite = Held("step", new Vector2(0.5f, 1f));
                Through(MireAssets.Box(s, new Vector2(0f, -0.2f), new Vector2(3.6f, 0.4f), false));
                steps[i] = s.AddComponent<WheelStep>();
            }
            MireAssets.Set(r.gameObject.AddComponent<GreatWheel>(), "radius", w.radius, "turns", w.turns, "steps", steps, "frames", frames, "every", w.every, "picture", r);
        }
        foreach (Falling h in book.hammers) {
            GameObject t = Moves("Hammer " + h.x, h.x, h.low);
            SpriteRenderer look = Picture(t.transform, "hammer", h.x, h.low, -4);
            look.sprite = Held("hammer", new Vector2(0.5f, h.h * 0.5f / look.sprite.bounds.size.y));
            MireAssets.Box(t, Vector2.zero, new Vector2(h.w, h.h), false);
            SpriteRenderer plate = Picture(RegionKit.Scenery, "hammer_plate", h.x - h.w / 2f, h.low - h.h / 2f - 0.4f, 0);
            MireAssets.Set(t.AddComponent<Hammer>(), "lift", h.lift, "falls", h.falls, "size", new Vector2(h.w, h.h), "playerLayers", (LayerMask)LayerMask.GetMask("Player"), "plate", plate, "picture", look, "sleeps", h.sleeps);
        }
        foreach (Rod r in book.rams) {
            bool up = r.way[1] > 0.5f, left = r.way[0] > 0.5f;
            // At home a hand of its head still looks out of the wall.
            GameObject t = Moves("Ram " + r.x + " " + r.y, up ? r.x : left ? r.x - r.wide / 2f + 0.4f : r.x + r.wide / 2f - 0.4f, r.y);
            string file = up ? "ram_up" : "ram_side";
            SpriteRenderer look = Picture(t.transform, file, t.transform.position.x, r.y, -4);
            float w = look.sprite.rect.width;
            look.sprite = Held(file, up ? new Vector2(0.5f, 1f) : new Vector2((w - r.wide * Dots / 2f) / w, 1f));
            look.flipX = !up && !left;
            Through(MireAssets.Box(t, new Vector2(0f, -0.35f), new Vector2(r.wide, 0.7f), false));
            MireAssets.Set(t.AddComponent<Ram>(), "way", new Vector2(r.way[0], r.way[1]), "far", r.far, "pattern", r.pattern, "throws", r.throws, "takes", r.throws ? 0.3f : 0.22f, "picture", look.transform);
        }
        foreach (Moving b in book.belts) {
            var t = new GameObject("Belt " + b.x) { layer = LayerMask.NameToLayer("Ground") };
            t.transform.SetParent(RegionKit.Root, false);
            t.transform.position = new Vector3(b.x, b.y, 0f);
            SpriteRenderer look = Picture(t.transform, "strip_belt_0", b.x, b.y, -2);
            Object[] frames = Frames("strip_belt", 4, new Vector2(0f, 1f));
            look.sprite = (Sprite)frames[0];
            look.drawMode = SpriteDrawMode.Tiled;
            look.size = new Vector2(b.wide, look.sprite.rect.height / Dots);
            MireAssets.Box(t, new Vector2(b.wide / 2f, -0.5f), new Vector2(b.wide, 1f), false);
            MireAssets.Set(t.AddComponent<Belt>(), "speed", b.speed, "picture", look, "frames", frames, "link", 1f);
        }
        foreach (Burning f in book.fires) {
            Object[] frames = Frames(f.name, f.count, new Vector2(0.5f, 0.5f));
            SpriteRenderer r = Picture(RegionKit.Scenery, f.name + "_0", f.x, f.y, f.order);
            r.sprite = (Sprite)frames[0];
            MireAssets.Set(r.gameObject.AddComponent<Flames>(), "picture", r, "frames", frames);
        }
    }
}

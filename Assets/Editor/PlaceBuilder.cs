using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

// Builds a scene straight from its picture (Docs/study/WORLDS.md). A Python file per region (Tools/art/pixel/town.py is the first) draws every
// piece and says in one list where it hangs, where he can stand, what moves and who lives there. No tiles, so the ground can be anything.
public static partial class PlaceBuilder {
    private const string Art = "Assets/Sprites/Pixel/Places/", Notes = "Tools/art/pixel/place_", Plain = "Assets/mats/Pixel.mat";
    private const float Dots = PixelWorld.DotsPerUnit;

    [Serializable] private class Piece { public string file; public float[] at, far, anchor; public int order; public float follow, seconds; public string[] frames; }
    [Serializable] private class Solid { public string name; public float[] line; public bool through, closed; }
    [Serializable] private class Bridge { public string strip; public float[] from, to; public float sag, give, landing; public int foot, order; public bool throws; }
    [Serializable] private class Lift { public string name; public float[] wheel, knot; public float gap, high, low; }
    [Serializable] private class Room { public string name; public float[] at, view; }
    [Serializable] private class Door { public string name, id, to, target; public float[] at, offset, size; }
    [Serializable] private class Thing { public string kind, id, what; public float x, y; public float[] zone; public bool free, feeds; }
    [Serializable] private class Way { public string picture, id, to, target; public float[] at, way, enter; public float above, reach, dark; }
    [Serializable] private class Arena { public float left, right, level, top, gate_top; public float[] boss, trigger, gates; }
    [Serializable] private class In { public string name, id, to, target, verb, remembers, picture; public float[] at; }
    [Serializable] private class Seal { public float x, y, high, eyes, ring; }
    [Serializable] private class Keeper { public float at, spear, left, right, top; public float[] gates, middle; }
    [Serializable] private class Her { public float left, bottom, chest; public float[] top, swell; }
    [Serializable] private class Seed { public float x, y, height; public bool still; }
    [Serializable] private class Spot { public float x, y, wide; }
    [Serializable] private class Line { public string name; public float down, speed; }
    [Serializable] private class Water { public float left, right, high, low, stays; public string body; public Line[] lines; }
    [Serializable] private class Bell { public float x, y; public bool great; public int over; }
    [Serializable] private class Shutter { public float x, y, high, lift; }
    [Serializable] private class Float { public float x, half, lies; public bool mast; }
    [Serializable] private class Glow { public float x, y; }
    [Serializable] private class Square { public float left, right, street, at, y, low; public string bell; public Glow[] lamps; public float[] drains; }
    [Serializable] private class Book {
        public float[] box, start; public PixelWorldBuilder.Sheet[] back; public PixelWorldBuilder.Drift[] drift; public Piece[] pieces; public Solid[] solids;
        public Bridge[] bridges; public Lift[] lifts; public Room[] rooms, deeps; public Door[] doors; public Thing[] things; public Way[] throats; public Arena scales; public Keeper keeper; public In[] ins; public Seal seal; public Her sleeper; public Spot[] panes; public Spot crease, heart; public Seed[] seeds; public float[] edge, deep; public Water tide; public Bell[] bells; public Float[] boats; public Glow[] glows, perches; public Square eater; public Loft waker;
        public Turning[] wheels; public Falling[] hammers; public Rod[] rams; public Moving[] belts; public Burning[] fires; public Shutter[] sluices;
        public Stream[] streams; public Tied[] tied; public Cock[] vanes; public Glow[] flags; public Nest mother; public Reading[] reads; public Leaf[] papers; public Desk desk; public Told[] told;
    }

    private static string folder;
    private static Material plain;
    private static readonly Dictionary<string, Transform> made = new();

    [MenuItem("Ashenlum/Places/The hanging town")]
    public static void Town() {
        TownAssets.Build();
        Build("Town");
    }

    [MenuItem("Ashenlum/Places/The glass house")]
    public static void Glass() {
        GlassAssets.Build();
        Build("Glass");
    }

    [MenuItem("Ashenlum/Places/The drowned street")]
    public static void Street() {
        StreetAssets.Build();
        Build("Street");
    }

    // What one region has and no other: called after the list is built, with every named piece of it.
    public static readonly Dictionary<string, Action<Dictionary<string, Transform>>> Own = new();

    public static void Build(string name) {
        folder = Art + name + "/";
        plain = AssetDatabase.LoadAssetAtPath<Material>(Plain);
        made.Clear();
        Import();
        var book = JsonUtility.FromJson<Book>(File.ReadAllText(Notes + name + ".json"));
        // The player, the camera and the managers come with the scene it is copied from. Its rock does not.
        RegionKit.Begin(name, "Assets/Sprites/Mire/Mire", Color.white, new Rect(0, 0, -1, -1));
        GameObject old = GameObject.Find("Pixel");
        if (old != null) Object.DestroyImmediate(old);
        foreach (var map in Object.FindObjectsByType<UnityEngine.Tilemaps.TilemapRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None)) map.enabled = false;
        // An empty map still remembers the rock of the scene it came from.
        foreach (Collider2D rock in RegionKit.Map.GetComponents<Collider2D>()) rock.enabled = false;

        Transform pixel = new GameObject("Pixel").transform;
        pixel.gameObject.AddComponent<PixelWorld>();
        Air(pixel, book);
        foreach (Piece p in book.pieces) {
            SpriteRenderer r = Picture(RegionKit.Scenery, p.file, p.at[0], p.at[1], p.order);
            if (p.follow != 0f) MireAssets.Set(r.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(p.follow, p.follow), "anchor", new Vector2(p.at[0], p.at[1]));
            // Far away it goes along differently sideways and upwards, and is measured from one place where he sees it.
            if (p.far != null && p.far.Length == 2) MireAssets.Set(r.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(p.far[0], p.far[1]), "anchor", new Vector2(p.anchor[0], p.anchor[1]));
            if (p.frames != null && p.frames.Length > 1)
                MireAssets.Set(r.gameObject.AddComponent<FarLight>(), "target", r, "each", p.seconds, "frames", p.frames.Select(f => (Object)Load(f)).ToArray());
        }
        Transform ground = RegionKit.Child(RegionKit.Root, "Ground");
        foreach (Solid s in book.solids) Stand(ground, s);
        foreach (Bridge b in book.bridges) Hang(b);
        foreach (Lift l in book.lifts) Pair(l);
        if (book.scales != null && book.scales.level > 0f) Weigh(book.scales);
        if (book.sleeper != null && book.sleeper.top != null && book.sleeper.top.Length > 1) Sleeps(book.sleeper);
        foreach (Seed s in book.seeds ?? new Seed[0]) Sow(s);
        foreach (Spot s in book.panes ?? new Spot[0]) Pane(s);
        if (book.crease != null && book.crease.wide > 0f) Fold(book.crease);
        if (book.tide != null && book.tide.high > 0f) Flood(book.tide, book.box);
        foreach (Bell b in book.bells ?? new Bell[0]) Toll(b);
        foreach (Float f in book.boats ?? new Float[0]) Launch(f);
        foreach (Shutter s in book.sluices ?? new Shutter[0]) Shut(s);
        foreach (Glow g in book.glows ?? new Glow[0]) Picture(RegionKit.Scenery, "lamp_glow", g.x, g.y, 41).sprite = Middle("lamp_glow");
        foreach (Glow p in book.perches ?? new Glow[0]) { Transform t = RegionKit.Child(RegionKit.Root, "Perch " + p.x); t.position = new Vector3(p.x, p.y, 0f); t.gameObject.AddComponent<Perch>(); }
        if (book.eater != null && book.eater.right > 0f) Drown(book.eater);
        if (book.wheels != null && book.wheels.Length > 0) Wind(book);
        if (book.waker != null && book.waker.right > 0f) Crow(book.waker);
        if (book.mother != null && book.mother.right > 0f) Roost(book.mother);
        if (book.desk != null && book.desk.right > 0f) Clerk(book.desk);
        if (book.told != null) Tales(book.told);
        if (book.streams != null && book.streams.Length > 0) Blow(book);
        foreach (Reading l in book.reads ?? new Reading[0]) Write(l);
        foreach (Leaf l in book.papers ?? new Leaf[0]) Across(l);
        if (book.keeper != null && book.keeper.right > 0f) Keep(book.keeper, book.sleeper);
        if (book.heart != null && book.heart.x > 0f) Heart(book.heart);
        foreach (Door d in book.doors) RegionKit.Door(d.name, new Vector2(d.at[0], d.at[1]), d.id, d.to, d.target, new Vector2(d.offset[0], d.offset[1]), new Vector2(d.size[0], d.size[1]));
        foreach (In i in book.ins ?? new In[0]) Enter(i);
        if (book.seal != null && book.seal.high > 0f) Five(book.seal);
        var rests = new List<(string, string)>();
        foreach (Thing t in book.things)
            switch (t.kind) {
                case "foe":
                    // Nobody may wait where he comes in.
                    foreach (Vector2 d in (book.doors ?? new Door[0]).Select(d => new Vector2(d.at[0], d.at[1])).Concat((book.ins ?? new In[0]).Select(i => new Vector2(i.at[0], i.at[1]))))
                        if (Mathf.Abs(d.x - t.x) < 20f && Mathf.Abs(d.y - t.y) < 6f) Debug.LogError($"[PLACE] {t.what} at {t.x}, {t.y} waits right at the door {d}");
                    if (!File.Exists($"Assets/prefabs/{t.what}.prefab")) { Debug.LogWarning("[PLACE] nobody has made a " + t.what); break; }
                    GameObject foe = RegionKit.Enemy(t.what, t.id, t.x, t.y);
                    RegionKit.Zone(foe, t.zone);
                    if (t.feeds) {
                        // What it eats lies 15 dots before its feet, and stays there.
                        SpriteRenderer dead = Picture(RegionKit.Root, "carrion", t.x + 15f / 16f, t.y - 1.2f, -1);
                        dead.name = "Carrion " + t.id;
                        foe.GetComponentInChildren<BasicEnemyAI>(true).gameObject.AddComponent<Feeding>();
                    }
                    break;
                case "money": Money(t.id, t.x, t.y, t.what); break;
                case "prize": { string[] w = t.what.Split('|'); RegionKit.Prize(t.id, t.x, t.y, w[0], w[1]); break; }
                case "rest": RegionKit.Rest(t.id, t.x, t.y, t.free); rests.Add((t.id, t.what)); break;
                case "return": RegionKit.Return(t.id, t.x, t.y, t.zone); break;
                case "smith": Forge(t.x, t.y); break;
                default: Debug.LogError("[PLACE] nobody knows a " + t.kind); break;
            }
        // How far the camera may see. It can be a little more than the place.
        float[] rim = book.edge != null && book.edge.Length == 4 ? book.edge : book.box;
        Rect all = Rect.MinMaxRect(rim[0], rim[1], rim[2], rim[3]);
        if (book.deep != null && book.deep.Length == 4) Deep(Rect.MinMaxRect(book.deep[0], book.deep[1], book.deep[2], book.deep[3]));
        foreach (Room d in book.deeps ?? new Room[0]) Deep(Rect.MinMaxRect(d.at[0], d.at[1], d.at[2], d.at[3]), "The deep " + d.at[0]);
        RegionKit.Cameras(all, book.rooms.Select(r => (r.name, new Rect(r.at[0], r.at[1], r.at[2], r.at[3]))).ToArray());
        foreach (Way t in book.throats ?? new Way[0])
            ThroatBuilder.Set(t.picture, t.above, new Vector2(t.at[0], t.at[1]), new Vector2(t.way[0], t.way[1]), t.id, t.to, t.target, new Vector2(t.enter[0], t.enter[1]), t.reach, t.dark);
        Views(book.rooms);
        if (Own.TryGetValue(name, out var own)) own(made);
        PixelWorldBuilder.View();
        RegionKit.End(new Vector2(book.start[0], book.start[1]), rests.ToArray());
        Debug.Log($"[PLACE] {name}: {book.pieces.Length} pictures, {book.solids.Length} places to stand, {book.bridges.Length} bridges, {book.lifts.Length} lifts");
    }

    private static void Import() {
        AssetDatabase.Refresh();
        foreach (string file in Directory.GetFiles(folder, "*.png")) {
            string path = file.Replace('\\', '/'), name = Path.GetFileName(path);
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            bool sheet = name.StartsWith("back_"), strip = name.StartsWith("strip_");
            TextureWrapMode wrap = sheet || strip ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
            if (importer.spritePixelsPerUnit == Dots && importer.filterMode == FilterMode.Point && importer.wrapMode == wrap && importer.isReadable == strip) continue;
            importer.isReadable = strip;
            PixelWorldBuilder.Sharp(importer, sheet ? SpriteAlignment.Center : SpriteAlignment.BottomLeft, sheet || strip);
        }
    }

    private static Sprite Load(string file) {
        var s = AssetDatabase.LoadAssetAtPath<Sprite>(folder + file + ".png");
        if (s == null) Debug.LogError("[PLACE] no picture " + file);
        return s;
    }

    private static SpriteRenderer Picture(Transform parent, string file, float x, float y, int order) {
        var r = new GameObject(file).AddComponent<SpriteRenderer>();
        r.transform.SetParent(parent, false);
        r.transform.position = new Vector3(x, y, 0f);
        r.sprite = Load(file);
        r.sharedMaterial = plain;
        r.sortingOrder = order;
        made[file] = r.transform;
        return r;
    }

    private static void Air(Transform root, Book book) {
        var so = new SerializedObject(root.gameObject.AddComponent<PixelAir>());
        SerializedProperty list = so.FindProperty("sheets");
        list.arraySize = book.back.Length;
        for (int i = 0; i < book.back.Length; i++) {
            PixelWorldBuilder.Sheet s = book.back[i];
            SpriteRenderer r = Picture(root, s.name, 0f, 0f, -60 + i);
            r.drawMode = SpriteDrawMode.Tiled;
            r.size = new Vector2((Mathf.CeilToInt((40f + s.w / Dots) / (s.w / Dots)) + 1) * s.w / Dots, s.h / Dots);
            SerializedProperty p = list.GetArrayElementAtIndex(i);
            p.FindPropertyRelative("picture").objectReferenceValue = r;
            p.FindPropertyRelative("follow").floatValue = s.follow;
            p.FindPropertyRelative("width").floatValue = s.w / Dots;
            p.FindPropertyRelative("height").floatValue = s.h / Dots;
        }
        so.FindProperty("bottom").floatValue = book.box[1];
        so.FindProperty("top").floatValue = book.box[3];
        so.ApplyModifiedPropertiesWithoutUndo();
        foreach (PixelWorldBuilder.Drift d in book.drift) PixelWorldBuilder.Motes(root, d, plain);
    }

    // WHERE HE CAN STAND

    private static void Stand(Transform parent, Solid s) {
        Transform t = RegionKit.Child(parent, s.name);
        t.gameObject.layer = LayerMask.NameToLayer("Ground");
        var line = new Vector2[s.line.Length / 2];
        for (int i = 0; i < line.Length; i++) line[i] = new Vector2(s.line[i * 2], s.line[i * 2 + 1]);
        Collider2D c;
        if (s.closed) { var p = t.gameObject.AddComponent<PolygonCollider2D>(); p.SetPath(0, line); c = p; } else { var e = t.gameObject.AddComponent<EdgeCollider2D>(); e.points = line; c = e; }
        if (s.through) Through(c);
    }

    // Nothing holds him down here. It costs him some light and puts him back where he last stood.
    private static void Deep(Rect r, string name = "The deep") {
        Transform t = RegionKit.Child(RegionKit.Hazards, name);
        // Deep enough that nobody is through it before it has him.
        r.yMin = Mathf.Min(r.yMin, r.yMax - 40f);
        t.position = r.center;
        t.gameObject.layer = LayerMask.NameToLayer("Spike");
        MireAssets.Box(t.gameObject, Vector2.zero, r.size, true);
        var fall = t.gameObject.AddComponent<Spike>();
        MireAssets.Set(fall, "damageAmount", 10);
        MireAssets.Set(fall, "bottomless", true);
    }

    // From below he comes up through it.
    internal static void Through(Collider2D c) {
        c.usedByEffector = true;
        var e = c.gameObject.AddComponent<PlatformEffector2D>();
        e.useOneWay = true;
        e.surfaceArc = 150f;
        e.useSideFriction = e.useSideBounce = false;
    }

    private static void Hang(Bridge b) {
        Transform t = RegionKit.Child(RegionKit.Root, "Bridge " + b.from[0]);
        t.gameObject.layer = LayerMask.NameToLayer("Ground");
        var r = t.gameObject.AddComponent<SpriteRenderer>();
        r.sharedMaterial = plain;
        r.sortingOrder = b.order;
        Through(t.gameObject.AddComponent<EdgeCollider2D>());
        MireAssets.Set(t.gameObject.AddComponent<SagBridge>(), "from", new Vector2(b.from[0], b.from[1]), "to", new Vector2(b.to[0], b.to[1]), "sag", b.sag, "give", b.give, "landing", b.landing,
            "strip", AssetDatabase.LoadAssetAtPath<Texture2D>(folder + b.strip + ".png"), "foot", b.foot);
        if (b.throws) t.gameObject.AddComponent<ThrowNet>();
    }

    private static void Row(Component on, string field, params Sprite[] with) {
        var so = new SerializedObject(on);
        SerializedProperty list = so.FindProperty(field);
        list.arraySize = with.Length;
        for (int i = 0; i < with.Length; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = with[i];
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Pair(Lift l) {
        Transform t = RegionKit.Child(RegionKit.Root, l.name);
        SpriteRenderer wheel = Centred("wheel_0", l.wheel[0], l.wheel[1], 1);
        // The one he rides is red with a lamp on it: no other basket in the town carries him. All of it is behind him.
        // The weight on the other end is far behind, or it looks like a pot that stands on his bridge.
        const int Far = -9;
        LiftBasket Basket(float x, float y, bool his, out SpriteRenderer rope) {
            rope = Picture(t, his ? "lift_rope" : "rope_far", x, y, his ? -3 : Far);
            if (his) rope.sprite = Held("lift_rope", new Vector2(0.5f, 0f));
            rope.drawMode = SpriteDrawMode.Tiled;
            SpriteRenderer hooks = Centred(his ? "lift_hooks_0" : "basket_hooks_far", 0f, 0f, his ? -3 : Far), body = Centred(his ? "lift_basket" : "right_basket_far", 0f, 0f, his ? -5 : Far);
            if (his) MireAssets.Set(hooks.gameObject.AddComponent<FarLight>(), "target", hooks, "each", 0.15f, "frames", new Object[] { Middle("lift_hooks_0"), Middle("lift_hooks_1"), Middle("lift_hooks_2") });
            var go = new GameObject("Basket") { layer = LayerMask.NameToLayer("Ground") };
            go.transform.SetParent(t, false);
            go.transform.position = new Vector3(x, y, 0f);
            hooks.transform.SetParent(go.transform, false);
            hooks.transform.localPosition = his ? new Vector3(0f, 2.0125f, 0f) : new Vector3(0f, 0.85f, 0f);
            body.transform.SetParent(go.transform, false);
            body.transform.localPosition = new Vector3(0f, his ? -0.8f : -0.45f, 0f);
            var rb = go.AddComponent<Rigidbody2D>();
            rb.bodyType = RigidbodyType2D.Kinematic;
            rb.interpolation = RigidbodyInterpolation2D.Interpolate;
            // The other one only hangs there: behind the bridge he walks on, and no weight of his ever gets into it.
            // Its floor is level with both decks: a twentieth lower, and whoever walked out of it fell through them.
            if (his) Through(MireAssets.Box(go, new Vector2(0f, -0.45f), new Vector2(2.4f, 0.9f), false));
            return go.AddComponent<LiftBasket>();
        }
        LiftBasket a = Basket(l.wheel[0] - l.gap, l.low, true, out SpriteRenderer ra), b = Basket(l.wheel[0] + l.gap, l.high, false, out SpriteRenderer rb2);
        var lift = t.gameObject.AddComponent<BasketLift>();
        MireAssets.Set(lift, "left", a, "right", b, "leftRope", ra, "rightRope", rb2, "wheel", wheel, "high", l.high, "low", l.low, "leftHook", 4.075f);
        var so = new SerializedObject(lift);
        SerializedProperty turns = so.FindProperty("turns");
        turns.arraySize = 4;
        for (int i = 0; i < 4; i++) turns.GetArrayElementAtIndex(i).objectReferenceValue = Middle("wheel_" + i);
        SerializedProperty shards = so.FindProperty("shards");
        shards.arraySize = 3;
        for (int i = 0; i < 3; i++) shards.GetArrayElementAtIndex(i).objectReferenceValue = Middle("shard_" + i);
        so.ApplyModifiedPropertiesWithoutUndo();
        SpriteRenderer jar = Picture(t, "jar_far", l.wheel[0] + l.gap, l.high + 2f, Far), tied = Picture(a.transform, "lift_knot_tied", l.knot[0], l.knot[1], -2), hold = Picture(t, "hold_tight", l.wheel[0] - l.gap + 1.3125f, l.low - 4.05f, -4);
        jar.sprite = Held("jar_far", new Vector2(0.5f, 0f));
        hold.sprite = Middle("hold_tight");
        // It is wound round the post of the basket and goes up with it. It swings from its upper end.
        Sprite Knot(string file) => Held(file, new Vector2(12f / 23f, 1f));
        tied.sprite = Knot("lift_knot_tied");
        tied.gameObject.layer = LayerMask.NameToLayer("Breakable");
        // Whoever stands in the basket hits it, whichever way he looks.
        MireAssets.Box(tied.gameObject, new Vector2(l.wheel[0] - l.gap + 0.9f - l.knot[0], -0.2f), new Vector2(5.8f, 2.4f), true);
        var knot = tied.gameObject.AddComponent<LiftKnot>();
        MireAssets.Set(knot, "lift", lift, "picture", tied, "tied", tied.sprite, "loose", Knot("lift_knot_loose"), "hold", hold, "tight", hold.sprite, "slack", Middle("hold_slack"));
        Row(knot, "strains", Knot("lift_knot_strain_0"), Knot("lift_knot_strain_1"), Knot("lift_knot_strain_2"), Knot("lift_knot_strain_3"), Knot("lift_knot_strain_3b"));
        Row(knot, "shakes", Middle("hold_strain_0"), Middle("hold_strain_1"));
        Row(knot, "fibres", Middle("lift_fibre_0"), Middle("lift_fibre_1"), Middle("lift_fibre_2"));
        // Only the key, right of the basket. It hangs still when the basket goes.
        var sign = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/UI/InteractPrompt.prefab"), t);
        sign.transform.position = new Vector3(82.79f, 15.23f, 0f);
        MireAssets.Set(sign.GetComponent<InteractPrompt>(), "keyName", "LMB");
        MireAssets.Set(knot, "sign", sign.GetComponent<InteractPrompt>());
        // He stops in the basket and has the knot before him: a net closes it behind.
        Picture(t, "lift_fence", 79.7375f, 14.325f, -6);
        SpriteRenderer line = Picture(t, "lift_fence_rope", 80.2375f, 19.2f, -6);
        line.drawMode = SpriteDrawMode.Tiled;
        line.size = new Vector2(2f / 16f, l.high - 19.2f);
        MireAssets.Set(lift, "knot", knot, "jar", jar);

        SpriteRenderer Centred(string file, float x, float y, int order) {
            SpriteRenderer r = Picture(t, file, x, y, order);
            r.sprite = Middle(file);
            return r;
        }
    }

    // The ground of the glass house: her back.
    private static void Sleeps(Her h) {
        var t = new GameObject("Sleeper") { layer = LayerMask.NameToLayer("Ground") };
        t.transform.SetParent(RegionKit.Root, false);
        t.AddComponent<MeshFilter>();
        t.AddComponent<MeshRenderer>().sharedMaterial = plain;
        // As she lies when she has breathed out. For the map, and for whoever looks at the scene.
        t.AddComponent<EdgeCollider2D>().points = h.top.Select((y, i) => new Vector2(h.left + i, y)).ToArray();
        var her = t.AddComponent<Sleeper>();
        MireAssets.Set(her, "left", h.left, "bottom", h.bottom, "chest", h.chest, "picture", AssetDatabase.LoadAssetAtPath<Texture2D>(folder + "body.png"));
        var so = new SerializedObject(her);
        foreach (var (name, values) in new[] { ("top", h.top), ("swell", h.swell) }) {
            SerializedProperty list = so.FindProperty(name);
            list.arraySize = values.Length;
            for (int i = 0; i < values.Length; i++) list.GetArrayElementAtIndex(i).floatValue = values[i];
        }
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // THE WATER. In front of everything, him too: he stands in it up to his chest.

    private static void Flood(Water w, float[] box) {
        // Left of its left edge there is a wall, and behind that he walks in the dry.
        float a = w.left > 0f ? w.left : box[0] - 16f, b = w.right > 0f ? w.right : box[2] + 16f, wide = b - a, middle = (a + b) / 2f;
        var t = new GameObject("Tide") { layer = LayerMask.NameToLayer("Ground") };
        t.transform.SetParent(RegionKit.Root, false);
        var skin = t.AddComponent<EdgeCollider2D>();
        skin.points = new[] { new Vector2(a, 0f), new Vector2(b, 0f) };
        Through(skin);
        Transform water = RegionKit.Child(t.transform, "Water");
        SpriteRenderer body = Picture(water, w.body, middle, 0f, 40);
        body.sprite = Held(w.body, new Vector2(0.5f, 1f));
        body.drawMode = SpriteDrawMode.Tiled;
        body.size = new Vector2(wide, body.sprite.rect.height / Dots);
        var lines = new Object[w.lines.Length];
        var speeds = new float[w.lines.Length];
        for (int i = 0; i < lines.Length; i++) {
            Transform rides = RegionKit.Child(water, "Line " + i);
            SpriteRenderer r = Picture(rides, w.lines[i].name, middle, -w.lines[i].down, 42);
            r.sprite = Held(w.lines[i].name, new Vector2(0.5f, 1f));
            r.drawMode = SpriteDrawMode.Tiled;
            r.maskInteraction = SpriteMaskInteraction.VisibleInsideMask;
            r.size = new Vector2(wide + 16f, r.sprite.rect.height / Dots);
            lines[i] = rides;
            speeds[i] = w.lines[i].speed;
        }
        // The lines drift. This keeps them out of the wall.
        var pane = RegionKit.Child(t.transform, "Where there is water").gameObject.AddComponent<SpriteMask>();
        pane.sprite = MireAssets.Square;
        pane.transform.position = new Vector3(middle, (box[1] + box[3]) / 2f, 0f);
        pane.transform.localScale = new Vector3(wide, box[3] - box[1] + 40f, 1f);
        Transform deep = RegionKit.Child(t.transform, "Under water"), dry = RegionKit.Child(t.transform, "Dry");
        deep.gameObject.layer = LayerMask.NameToLayer("Spike");
        deep.position = new Vector3(middle, 0f, 0f);
        MireAssets.Box(deep.gameObject, new Vector2(0f, -20f), new Vector2(wide, 40f), true);
        var bites = deep.gameObject.AddComponent<Spike>();
        MireAssets.Set(bites, "damageAmount", 10, "points", new Object[] { dry });
        var tide = t.AddComponent<Tide>();
        MireAssets.Set(tide, "high", w.high, "low", w.low, "stays", w.stays, "water", water, "deep", deep, "dry", dry, "slowly", lines);
        var so = new SerializedObject(tide);
        SerializedProperty list = so.FindProperty("speeds");
        list.arraySize = speeds.Length;
        for (int i = 0; i < speeds.Length; i++) list.GetArrayElementAtIndex(i).floatValue = speeds[i];
        so.ApplyModifiedPropertiesWithoutUndo();
        // In the editor it lies where the game begins.
        water.position = new Vector3(0f, w.high, 0f);
    }

    private static void Toll(Bell b) {
        string kind = b.great ? "great_" : "bell_";
        var t = new GameObject(b.great ? "The great bell" : "Bell " + b.x) { layer = LayerMask.NameToLayer("Breakable") };
        t.transform.SetParent(RegionKit.Root, false);
        t.transform.position = new Vector3(b.x, b.y, 0f);
        var swings = new Object[3];
        for (int i = 0; i < 3; i++) swings[i] = Held(kind + i, new Vector2(0.5f, 1f));
        SpriteRenderer look = Picture(t.transform, kind + "0", b.x, b.y, b.over);
        float size = b.great ? 2.1f : 1f;
        // Under the great one hangs its rope: any blow that reaches that will do.
        float rope = b.great ? 1.6f : 0f;
        MireAssets.Box(t, new Vector2(0f, -1.3f * size - rope / 2f), new Vector2(2.2f * size, 2.5f * size + rope), true);
        MireAssets.Set(t.AddComponent<StreetBell>(), "picture", look, "swings", swings, "longer", b.great ? 12f : 0f);
    }

    private static void Shut(Shutter s) {
        var t = new GameObject("Sluice " + s.x) { layer = LayerMask.NameToLayer("Ground") };
        t.transform.SetParent(RegionKit.Root, false);
        t.transform.position = new Vector3(s.x, s.y + s.high / 2f, 0f);
        Picture(t.transform, "gate_low", s.x, t.transform.position.y, 3).sprite = Middle("gate_low");
        var rb = t.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        MireAssets.Box(t, Vector2.zero, new Vector2(1f, s.high), false);
        MireAssets.Set(t.AddComponent<SluiceGate>(), "opens", s.lift, "size", new Vector2(1f, s.high), "playerLayers", (LayerMask)LayerMask.GetMask("Player"));
    }

    private static void Launch(Float f) {
        var t = new GameObject("Boat " + f.x) { layer = LayerMask.NameToLayer("Ground") };
        t.transform.SetParent(RegionKit.Root, false);
        t.transform.position = new Vector3(f.x, f.lies, 0f);
        if (f.mast) Picture(t.transform, "mast", f.x, f.lies, -1).sprite = Held("mast", new Vector2(22f / 50f, 0f));
        Picture(t.transform, "boat", f.x, f.lies, 0).sprite = Held("boat", new Vector2(0.5f, 22f / 30f));
        var rb = t.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        Through(MireAssets.Box(t, new Vector2(0f, -0.2f), new Vector2(f.half * 2f, 0.4f), false));
        MireAssets.Set(t.AddComponent<Boat>(), "lies", f.lies);
    }

    // THE LAMP EATER'S SQUARE: two lock gates, the bell on its chain, the lamps she swallowed, and her.
    private static void Drown(Square s) {
        Transform t = RegionKit.Child(RegionKit.Root, "The square");
        var gates = new Object[2];
        for (int i = 0; i < 2; i++) {
            SpriteRenderer g = Picture(t, "sluice", i == 0 ? s.left : s.right, s.street, 3);
            g.sprite = Held("sluice", new Vector2(0.5f, 0f));
            g.flipX = i == 1;
            g.gameObject.layer = LayerMask.NameToLayer("Ground");
            float high = g.sprite.bounds.size.y;
            MireAssets.Box(g.gameObject, new Vector2(0f, high * 0.5f), new Vector2(1.4f, high), false);
            gates[i] = g.gameObject;
        }
        var lights = new Object[s.lamps.Length];
        for (int i = 0; i < lights.Length; i++) {
            SpriteRenderer l = Picture(RegionKit.Scenery, "lamp_glow", s.lamps[i].x, s.lamps[i].y, 41);
            // Six of them side by side: each one softer, or together they are a fog.
            l.color = new Color(1f, 1f, 1f, 0.45f);
            l.sprite = Middle("lamp_glow");
            // With the light the lamp itself is back.
            Picture(l.transform, "lamppost", s.lamps[i].x, s.street, -1).sprite = Held("lamppost", new Vector2(0.5f, 0f));
            lights[i] = l.gameObject;
        }
        var bell = GameObject.Find(s.bell).AddComponent<ChainBell>();
        SpriteRenderer chain = Picture(bell.transform, "bell_chain", bell.transform.position.x, bell.transform.position.y, -1);
        chain.sprite = Held("bell_chain", new Vector2(0.5f, 0f));
        MireAssets.Set(bell, "bell", bell.transform, "sound", bell.GetComponent<Collider2D>(), "chain", chain);

        // Not under Region, like the Weigher: a blow asks for the root of whoever struck.
        foreach (LampEater old in Object.FindObjectsByType<LampEater>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(old.gameObject);
        var she = ((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(StreetAssets.Boss))).GetComponent<LampEater>();
        she.transform.position = new Vector3(s.at, s.street, 0f);
        Transform Edge(string name, float x) { Transform e = RegionKit.Child(t, name); e.position = new Vector3(x, s.street, 0f); return e; }
        MireAssets.Set(she, "leftEdge", Edge("Left edge", s.left + 0.7f), "rightEdge", Edge("Right edge", s.right - 0.7f), "bell", bell, "street", s.street, "lookHigh", s.y, "lookLow", s.low);
        var wheels = new SerializedObject(she);
        SerializedProperty two = wheels.FindProperty("drains");
        two.arraySize = s.drains.Length;
        for (int i = 0; i < s.drains.Length; i++) {
            Picture(t, "drain_post", s.drains[i], s.street, -1).sprite = Held("drain_post", new Vector2(0.5f, 0f));
            SpriteRenderer wheel = Picture(t, "drain_wheel", s.drains[i], s.street + 2.5f, 0);
            wheel.sprite = Middle("drain_wheel");
            two.GetArrayElementAtIndex(i).objectReferenceValue = wheel.transform;
        }
        wheels.ApplyModifiedPropertiesWithoutUndo();

        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The Lamp Eater");
        room.position = new Vector3(s.at, 20f, 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, new Vector2(s.right - s.left - 12f, 34f), true);
        var meets = room.gameObject.AddComponent<RegionEncounter>();
        // The old name of the lord of this region: seals and saves ask for it.
        MireAssets.Set(meets, "bossId", "MireMother", "boss", she, "music", "BossMother", "stillPicture", true, "middle", new Vector2(s.at, s.y), "wayOn", false);
        var so = new SerializedObject(meets);
        void Fill(string field, params Object[] with) {
            SerializedProperty list = so.FindProperty(field);
            list.arraySize = with.Length;
            for (int i = 0; i < with.Length; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = with[i];
        }
        Fill("gates", gates);
        Fill("gifts", AssetDatabase.LoadAssetAtPath<ActiveAbility>("Assets/Data/Abilities/ProjectileAbility.asset"));
        so.ApplyModifiedPropertiesWithoutUndo();
        var eaten = room.gameObject.AddComponent<EatenLamps>();
        MireAssets.Set(eaten, "encounter", meets, "she", she);
        so = new SerializedObject(eaten);
        Fill("lights", lights);
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // What may be seen from which room.
    private static void Views(Room[] rooms) {
        Room[] told = rooms.Where(r => r.view != null && r.view.Length == 4).ToArray();
        if (told.Length == 0) return;
        var so = new SerializedObject(GameObject.Find("Pixel").AddComponent<PixelRooms>());
        SerializedProperty list = so.FindProperty("rooms");
        list.arraySize = told.Length;
        for (int i = 0; i < told.Length; i++) {
            SerializedProperty p = list.GetArrayElementAtIndex(i);
            p.FindPropertyRelative("area").rectValue = Rect.MinMaxRect(told[i].at[0], told[i].at[1], told[i].at[2], told[i].at[3]);
            p.FindPropertyRelative("view").rectValue = Rect.MinMaxRect(told[i].view[0], told[i].view[1], told[i].view[2], told[i].view[3]);
        }
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Pane(Spot s) {
        var go = new GameObject("Pane " + s.x) { layer = LayerMask.NameToLayer("Ground") };
        go.transform.SetParent(RegionKit.Root, false);
        go.transform.position = new Vector3(s.x, s.y, 0f);
        SpriteRenderer look = Picture(go.transform, "pane_0", s.x, s.y, -4);
        Vector2 hold = new(0.5f, 11f / 14f);
        look.sprite = Held("pane_0", hold);
        Collider2D floor = MireAssets.Box(go, new Vector2(0f, -0.2f), new Vector2(s.wide, 0.4f), false);
        Through(floor);
        MireAssets.Set(go.AddComponent<LoosePane>(), "look", look, "floor", floor, "whole", look.sprite, "cracked", Held("pane_1", hold), "gone", Held("pane_2", hold), "shard", Held("shard", new Vector2(0.5f, 0.5f)));
    }

    private static void Fold(Spot s) {
        var go = new GameObject("Crease") { layer = LayerMask.NameToLayer("Ground") };
        go.transform.SetParent(RegionKit.Root, false);
        go.transform.position = new Vector3(s.x, s.y, 0f);
        SpriteRenderer look = Picture(go.transform, "fold_0", s.x, s.y, -4);
        Vector2 hold = new(0.5f, 40f / 48f);
        look.sprite = Held("fold_0", hold);
        Collider2D floor = MireAssets.Box(go, new Vector2(0f, -0.2f), new Vector2(s.wide, 0.4f), false);
        Through(floor);
        MireAssets.Set(go.AddComponent<Crease>(), "look", look, "floor", floor, "shut", look.sprite, "stirs", Held("fold_1", hold), "open", Held("fold_2", hold));
    }

    private static void Heart(Spot s) {
        Vector2 hold = new(0.5f, 0.5f);
        SpriteRenderer look = Picture(RegionKit.Scenery, "heart_0", s.x, s.y, -4);
        look.sprite = Held("heart_0", hold);
        var h = look.gameObject.AddComponent<HerHeart>();
        MireAssets.Set(h, "look", look);
        var so = new SerializedObject(h);
        SerializedProperty list = so.FindProperty("beats");
        list.arraySize = 5;
        for (int i = 0; i < 5; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = Held("heart_" + i, hold);
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // The step is no child of the seed: both are moved every frame, and one would move the other a second time.
    private static void Sow(Seed s) {
        Transform t = RegionKit.Child(RegionKit.Root, "Seed " + s.x);
        var pod = new GameObject("Pod") { layer = LayerMask.NameToLayer("Breakable") };
        pod.transform.SetParent(t, false);
        pod.transform.position = new Vector3(s.x, s.y, 0f);
        SpriteRenderer look = Picture(pod.transform, "seed", s.x, s.y, 0);
        look.sprite = Held("seed", new Vector2(0.5f, 1f / 31f));
        MireAssets.Box(pod, new Vector2(0f, 0.9f), new Vector2(1.5f, 1.9f), true);

        var cap = new GameObject("Step") { layer = LayerMask.NameToLayer("Ground") };
        cap.transform.SetParent(t, false);
        cap.transform.position = new Vector3(s.x, s.y, 0f);
        SpriteRenderer top = Picture(cap.transform, "cap", s.x, s.y, -2);
        Vector2 hold = new(0.5f, 13f / 16f);
        top.sprite = Held("cap", hold);
        var rb = cap.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        Collider2D step = MireAssets.Box(cap, new Vector2(0f, -0.2f), new Vector2(2.7f, 0.4f), false);
        Through(step);
        SpriteRenderer stalk = Picture(t, "stalk", s.x, s.y, -3);
        stalk.sprite = Held("stalk", new Vector2(0.5f, 1f));
        stalk.drawMode = SpriteDrawMode.Tiled;
        MireAssets.Set(pod.AddComponent<SeedPod>(), "height", s.height, "onHer", !s.still, "pod", look, "cap", cap.AddComponent<LiftBasket>(), "capPicture", top, "stalk", stalk, "step", step,
            "fresh", top.sprite, "tired", Held("cap_dry", hold));
    }

    // His money, as big as he is and nothing he has to jump over. The box of the old regions is a wall.
    private static void Money(string id, float x, float floor, string sparks = "") {
        var box = RegionKit.Money(id, x, floor).GetComponent<BreakableMoneyBox>();
        if (!string.IsNullOrEmpty(sparks)) MireAssets.Set(box.GetComponent<LumenDropper>(), "minDrop", int.Parse(sparks), "maxDrop", int.Parse(sparks));
        Transform t = box.transform;
        t.position = new Vector3(x, floor, 0f);
        t.localScale = Vector3.one;
        var stages = new Object[4];
        for (int i = 0; i < 4; i++) stages[i] = Held("money_" + i, new Vector2(0.5f, 0f));
        var look = box.GetComponentInChildren<SpriteRenderer>(true);
        look.transform.localScale = Vector3.one;
        look.sprite = (Sprite)stages[0];
        look.sharedMaterial = plain;
        look.sortingOrder = 0;
        var touch = box.GetComponent<BoxCollider2D>();
        touch.isTrigger = true;
        touch.offset = new Vector2(0f, 0.85f);
        touch.size = new Vector2(1.8f, 1.7f);
        MireAssets.Set(box, "stages", stages);
    }

    // The Weigher's arena: two pans, the nets that fall on either side, and her.
    private static void Weigh(Arena a) {
        Transform t = RegionKit.Child(RegionKit.Root, "Scales");
        LiftBasket Pan(string name, float x, out SpriteRenderer rope) {
            rope = Picture(t, "rope", x, a.level, -3);
            rope.drawMode = SpriteDrawMode.Tiled;
            var go = new GameObject(name) { layer = LayerMask.NameToLayer("Ground") };
            go.transform.SetParent(t, false);
            go.transform.position = new Vector3(x, a.level, 0f);
            SpriteRenderer ropes = Picture(go.transform, "pan_ropes", 0f, 0f, -3), body = Picture(go.transform, "pan", 0f, 0f, 3);
            ropes.sprite = Held("pan_ropes", new Vector2(0.5f, 0f));
            body.sprite = Held("pan", new Vector2(0.5f, 1f));
            ropes.transform.localPosition = body.transform.localPosition = Vector3.zero;
            var rb = go.AddComponent<Rigidbody2D>();
            rb.bodyType = RigidbodyType2D.Kinematic;
            rb.interpolation = RigidbodyInterpolation2D.Interpolate;
            Through(MireAssets.Box(go, new Vector2(0f, -0.35f), new Vector2(Scales.HalfPan * 2f, 0.7f), false));
            return go.AddComponent<LiftBasket>();
        }
        LiftBasket left = Pan("Left pan", a.left, out SpriteRenderer ra), right = Pan("Right pan", a.right, out SpriteRenderer rb2);
        var scales = t.gameObject.AddComponent<Scales>();
        MireAssets.Set(scales, "left", left, "right", right, "leftRope", ra, "rightRope", rb2, "level", a.level, "ropeTop", a.top);

        var gates = new GameObject[2];
        for (int i = 0; i < 2; i++) {
            SpriteRenderer g = Picture(t, "gate", a.gates[i], a.gate_top, 4);
            g.sprite = Held("gate", new Vector2(0.5f, 1f));
            g.gameObject.layer = LayerMask.NameToLayer("Ground");
            float high = g.sprite.bounds.size.y;
            MireAssets.Box(g.gameObject, new Vector2(0f, -high * 0.5f), new Vector2(1f, high), false);
            gates[i] = g.gameObject;
        }

        // Not under Region: a blow asks for the root of whoever struck, to know from which side it came.
        // The one of the last build stands there too, then, and nobody has swept it away.
        foreach (Weigher old in Object.FindObjectsByType<Weigher>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(old.gameObject);
        var boss = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(TownAssets.Boss));
        boss.transform.position = new Vector3(a.boss[0], a.boss[1], 0f);
        MireAssets.Set(boss.GetComponent<Weigher>(), "scales", scales);

        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The Weigher");
        room.position = new Vector3(a.trigger[0], a.trigger[1], 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, new Vector2(5f, 26f), true);
        var meets = room.gameObject.AddComponent<RegionEncounter>();
        MireAssets.Set(meets, "bossId", "Weigher", "boss", boss.GetComponent<Weigher>(), "music", "BossBird", "stillPicture", true, "middle", new Vector2((a.left + a.right) * 0.5f, a.level + 0.5f));
        var so = new SerializedObject(meets);
        SerializedProperty list = so.FindProperty("gates");
        list.arraySize = 2;
        for (int i = 0; i < 2; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = gates[i];
        list = so.FindProperty("gifts");
        list.arraySize = 1;
        list.GetArrayElementAtIndex(0).objectReferenceValue = AssetDatabase.LoadAssetAtPath<CoreAbilityInfo>("Assets/Data/Abilities/Dash - Core.asset");
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // A door he has to open himself: E in front of it.
    private static void Enter(In i) {
        Transform t = RegionKit.Child(RegionKit.Root, i.name);
        t.position = new Vector3(i.at[0], i.at[1], 0f);
        Transform stands = RegionKit.Child(t, "Entrance");
        stands.localPosition = new Vector3(0f, 1.1f, 0f);
        MireAssets.Set(stands.gameObject.AddComponent<SceneEntrance>(), "entranceId", i.id);
        MireAssets.Box(t.gameObject, new Vector2(0f, 1.5f), new Vector2(2.6f, 3f), true);
        WorldBuilder.Prompt(t, new Vector2(0f, 5.4f));
        bool rope = !string.IsNullOrEmpty(i.remembers);
        SceneDoor door = rope ? t.gameObject.AddComponent<RopeWay>() : t.gameObject.AddComponent<SceneDoor>();
        MireAssets.Set(door, "sceneToLoad", i.to, "targetEntranceId", i.target, "verb", i.verb);
        if (rope) MireAssets.Set(door, "id", i.id, "remembers", i.remembers, "rope", made[i.picture].GetComponent<SpriteRenderer>());
    }

    // The last stair, and the door before it with an eye for every boss.
    private static void Five(Seal s) {
        Transform t = RegionKit.Child(RegionKit.Root, "Seal gate");
        t.position = new Vector3(s.x, s.y, 0f);
        SpriteRenderer door = Picture(t, "seal_gate", s.x, s.y + s.high, 3);
        door.sprite = Held("seal_gate", new Vector2(0.5f, 1f));
        var wall = new GameObject("Wall") { layer = LayerMask.NameToLayer("Ground") };
        wall.transform.SetParent(t, false);
        BoxCollider2D block = MireAssets.Box(wall, new Vector2(0f, 12f), new Vector2(2f, 24f), false);
        var glow = MireAssets.Light(t, "Light", new Vector2(0f, s.eyes), 9f, 0f);
        var seals = new UnityEngine.Object[SealGate.Holders.Length];
        for (int i = 0; i < seals.Length; i++) {
            float a = (90f - i * 72f) * Mathf.Deg2Rad;
            SpriteRenderer eye = Picture(t, "seal_eye", s.x + Mathf.Cos(a) * s.ring, s.y + s.eyes + Mathf.Sin(a) * s.ring, 4);
            eye.sprite = Middle("seal_eye");
            seals[i] = eye;
        }
        MireAssets.Set(t.gameObject.AddComponent<SealGate>(), "door", door, "cutAtGround", true, "blocker", block, "seals", seals, "glow", glow);
    }

    // The chest, the black spear in it, and the heap of feathers beside it.
    private static void Keep(Keeper k, Her her) {
        float Ground(float x) { int i = Mathf.Clamp((int)(x - her.left), 0, her.top.Length - 2); return Mathf.Lerp(her.top[i], her.top[i + 1], x - her.left - i); }
        int solid = LayerMask.NameToLayer("Ground");
        Transform t = RegionKit.Child(RegionKit.Root, "The keeper");

        GameObject Bramble(string file, float x, float y, Vector2 hold, Vector2 full, bool sideways) {
            SpriteRenderer r = Picture(t, file, x, y, 6);
            r.sprite = Held(file, hold);
            r.drawMode = SpriteDrawMode.Tiled;
            r.size = full;
            r.gameObject.layer = solid;
            MireAssets.Box(r.gameObject, sideways ? new Vector2(full.x * 0.5f, 0f) : new Vector2(0f, full.y * 0.5f), sideways ? new Vector2(full.x, 1.4f) : new Vector2(1.8f, full.y), false);
            MireAssets.Set(r.gameObject.AddComponent<Hedge>(), "look", r, "full", full, "sideways", sideways);
            if (!sideways) r.gameObject.AddComponent<OnSleeper>();
            return r.gameObject;
        }
        var gates = new[] { Bramble("hedge", k.gates[0], Ground(k.gates[0]) - 1f, new Vector2(0.5f, 0f), new Vector2(2.75f, 24f), false), Bramble("hedge", k.gates[1], Ground(k.gates[1]) - 1f, new Vector2(0.5f, 0f), new Vector2(2.75f, 24f), false),
            Bramble("hedge_top", k.gates[0], k.top, new Vector2(0f, 0.5f), new Vector2(40f, 2.5f), true) };

        foreach (FirstGardener old in Object.FindObjectsByType<FirstGardener>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(old.gameObject);
        var boss = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(GlassAssets.Boss));
        boss.transform.position = new Vector3(k.at, Ground(k.at), 0f);
        var she = boss.GetComponent<FirstGardener>();
        Transform Edge(string name, float x) { Transform e = RegionKit.Child(t, name); e.position = new Vector3(x, Ground(x), 0f); return e; }
        MireAssets.Set(she, "leftEdge", Edge("Left edge", k.left), "rightEdge", Edge("Right edge", k.right));

        // The way she sits when it is over is the last picture of her.
        SpriteRenderer grave = Picture(t, "spear", k.at, Ground(k.at), 1);
        grave.name = "Grown over";
        grave.sprite = ArtSheetImporter.Load("Assets/Sprites/Pixel/Foes/FirstGardener.png")["dead_4"];
        grave.gameObject.AddComponent<OnSleeper>();

        Transform room = RegionKit.Child(RegionKit.Root, "Encounter The First Gardener");
        room.position = new Vector3(k.middle[0], k.middle[1], 0f);
        MireAssets.Box(room.gameObject, Vector2.zero, Vector2.one, true);
        var meets = room.gameObject.AddComponent<RegionEncounter>();
        MireAssets.Set(meets, "bossId", "FirstGardener", "boss", she, "music", "BossMother", "stillPicture", true, "middle", new Vector2(k.middle[0], k.middle[1]), "onTouch", false, "wayOn", false);
        var so = new SerializedObject(meets);
        SerializedProperty list = so.FindProperty("gates");
        list.arraySize = gates.Length;
        for (int i = 0; i < gates.Length; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = gates[i];
        so.ApplyModifiedPropertiesWithoutUndo();

        var stuck = new GameObject("The spear in her");
        stuck.transform.SetParent(t, false);
        stuck.transform.position = new Vector3(k.spear, Ground(k.spear), 0f);
        SpriteRenderer spear = Picture(stuck.transform, "spear", k.spear, Ground(k.spear), -2);
        spear.sprite = Held("spear", new Vector2(26f / 64f, 4f / 104f));
        stuck.AddComponent<OnSleeper>();
        MireAssets.Box(stuck, new Vector2(0.5f, 1.5f), new Vector2(3.4f, 3f), true);
        MireAssets.Set(she, "wound", stuck.transform);
        WorldBuilder.Prompt(stuck.transform, new Vector2(1f, 7.4f));
        MireAssets.Set(stuck.AddComponent<SpearInHer>(), "weapon", AssetDatabase.LoadAssetAtPath<Weapon>("Assets/Data/Weapons/Lumen Spear.asset"), "encounter", meets, "keeper", she, "spear", spear, "grave", grave.gameObject);
    }

    // Things that turn or ride are held by their middle, others by the point they hang from or stand on.
    private static Sprite Middle(string file) => Held(file, new Vector2(0.5f, 0.5f));

    private static Sprite Held(string file, Vector2 at) {
        string path = folder + file + ".png";
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        var how = new TextureImporterSettings();
        importer.ReadTextureSettings(how);
        if (how.spriteAlignment != (int)SpriteAlignment.Custom || how.spritePivot != at) {
            how.spriteAlignment = (int)SpriteAlignment.Custom;
            how.spritePivot = at;
            importer.SetTextureSettings(how);
            importer.SaveAndReimport();
        }
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }
}

using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.Tilemaps;

// Fills the old regions with small life: plants that bend, jars, birds, candles, statues, and far
// ruins behind it all. It walks the air the player can reach, finds every floor and ceiling, and
// lays things along them. Seeded, so running it again gives the same place back.
//
// Menu: Ashenlum > Fill with life. Everything goes under one object and only that is replaced, so
// nothing placed by hand is touched. Move a piece by hand and the next run moves it back.
public static class LifeDresser {
    private const string Art = "Assets/Sprites/World/Life/Life.png";
    private const string RootName = "Life (auto)", WalkerName = "[Life] Walker ";
    private const int GroundMask = 1 << 3;

    private class Look {
        public string set;
        public Color far, glow;
        public Rect area;
        public string[] ruins, tall, low;
        public bool foes, sparse;
    }

    private static readonly Dictionary<string, Look> Looks = new Dictionary<string, Look> {
        ["Emberfall"] = new Look { set = "ash", glow = new Color(1f, 0.8f, 0.52f), area = Rect.MinMaxRect(-50, -34, 200, 66), sparse = true, low = new[] { "bones", "skull", "rubble" } },
        ["Start"] = new Look { set = "ash", far = new Color(0.25f, 0.33f, 0.44f), glow = new Color(0.62f, 0.9f, 1f), area = Rect.MinMaxRect(-102, -103, 185, 33), foes = true,
            ruins = new[] { "far_arch", "far_ribs", "far_tower", "far_bird" }, tall = new[] { "statue", "pillar", "statue_broken", "graves" }, low = new[] { "bones", "skull", "candles", "graves" } },
        ["Right"] = new Look { set = "moss", far = new Color(0.22f, 0.37f, 0.28f), glow = new Color(0.86f, 1f, 0.5f), area = Rect.MinMaxRect(123, -133, 479, 74), foes = true,
            ruins = new[] { "far_tree", "far_arch", "far_tree", "far_bird", "far_ribs" }, tall = new[] { "pillar", "statue", "statue_broken" }, low = new[] { "skull", "candles", "bones", "rubble" } },
        ["Finish"] = new Look { set = "sky", far = new Color(0.36f, 0.27f, 0.32f), glow = new Color(1f, 0.76f, 0.42f), area = Rect.MinMaxRect(295, -9, 710, 100),
            ruins = new[] { "far_bird", "far_arch", "far_tower" }, tall = new[] { "statue", "pillar", "statue", "statue_broken" }, low = new[] { "candles", "graves", "candles", "skull" } },
        // Drawn dense already: only what answers the player is added.
        ["Mire"] = new Look { set = "moss", glow = new Color(0.86f, 1f, 0.5f), area = Rect.MinMaxRect(-40, -60, 380, 70), sparse = true, low = new[] { "skull", "candles", "bones" } },
        ["CinderWorks"] = new Look { set = "sky", glow = new Color(1f, 0.76f, 0.42f), area = Rect.MinMaxRect(-40, -42, 312, 90), sparse = true, low = new[] { "candles", "rubble", "bones" } },
        ["Spires"] = new Look { set = "sky", glow = new Color(0.75f, 0.95f, 1f), area = Rect.MinMaxRect(-34, -12, 356, 92), sparse = true, low = new[] { "rubble", "bones", "graves" } },
        ["DimArchive"] = new Look { set = "ash", glow = new Color(0.8f, 0.78f, 1f), area = Rect.MinMaxRect(-34, -60, 330, 92), sparse = true, low = new[] { "candles", "skull", "rubble" } },
        ["MirrorLake"] = new Look { set = "ash", glow = new Color(0.85f, 1f, 1f), area = Rect.MinMaxRect(-34, -60, 330, 92), sparse = true, low = new[] { "bones", "graves", "skull" } },
        ["Ascent"] = new Look { set = "sky", glow = new Color(1f, 0.76f, 0.42f), area = Rect.MinMaxRect(-34, -12, 276, 78), sparse = true, low = new[] { "candles", "graves", "skull" } },
    };

    private struct Run { public float a, b, y, room; public bool thin; }

    private static Dictionary<string, Sprite> art;
    private static List<Bounds> taken, standing, arenas;
    private static Transform root;
    private static System.Random dice;
    private static Look look;
    private static string scene;
    private static int jars;

    [MenuItem("Ashenlum/Fill with life/Import the drawings")]
    public static void ImportArt() => ArtSheetImporter.Import(Art, "Tools/art/Life.json", 64f, 1.5f, false, true);

    [MenuItem("Ashenlum/Fill with life/This scene")]
    public static void Here() => Debug.Log(Dress());

    public static string Dress() {
        scene = EditorSceneManager.GetActiveScene().name;
        if (!Looks.TryGetValue(scene, out look)) return "[LifeDresser] no look for " + scene;
        art = ArtSheetImporter.Load(Art);
        GameObject old = GameObject.Find(RootName);
        if (old != null) Object.DestroyImmediate(old);
        foreach (GameObject g in EditorSceneManager.GetActiveScene().GetRootGameObjects()) if (g.name.StartsWith(WalkerName)) Object.DestroyImmediate(g);
        root = new GameObject(RootName).transform;
        dice = new System.Random(scene.Length * 7919 + 17);
        jars = ruin = 0;
        Physics2D.SyncTransforms();

        taken = Taken();
        arenas = Arenas();
        standing = new List<Bounds>();
        List<Run> floors = new List<Run>(), ceilings = new List<Run>();
        Survey(floors, ceilings);

        if (!look.sparse) {
            foreach (Run r in floors) Ruins(r);
            foreach (Run r in floors) Tall(r);
        }
        foreach (Run r in floors) Low(r);
        if (!look.sparse) foreach (Run r in floors) Green(r);
        foreach (Run r in floors) Birds(r);
        if (scene != "Finish" && !look.sparse) foreach (Run r in ceilings) Hang(r);
        if (look.foes) Foes(floors);
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        return $"[LifeDresser] {scene}: {floors.Count} floors, {ceilings.Count} ceilings, {root.childCount} things, {jars} jars, {arenas.Count} arenas";
    }

    // WHERE

    // Doors, benches, spikes, people: whatever is already there keeps its place.
    private static List<Bounds> Taken() {
        var list = new List<Bounds>();
        foreach (Collider2D c in Object.FindObjectsByType<Collider2D>(FindObjectsSortMode.None)) {
            int layer = c.gameObject.layer;
            if (layer == 3 || layer == 6 || layer == 8 || layer == 9 || c.CompareTag("Player")) continue;
            Bounds b = c.bounds;
            // Arena doors, camera zones and other invisible rooms.
            if (layer != 11 && (b.size.x > 14f || b.size.y > 14f)) continue;
            b.Expand(new Vector3(1.4f, 1.4f, 100f));
            list.Add(b);
        }
        foreach (SceneTransition t in Object.FindObjectsByType<SceneTransition>(FindObjectsSortMode.None)) list.Add(new Bounds(t.transform.position, new Vector3(12f, 10f, 100f)));
        foreach (SceneEntrance t in Object.FindObjectsByType<SceneEntrance>(FindObjectsSortMode.None)) list.Add(new Bounds(t.transform.position, new Vector3(5f, 6f, 100f)));
        // Floors that burn, roll, crack or fall: whatever does something is not a shelf.
        foreach (MonoBehaviour m in Object.FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.None)) {
            if (m.GetType().Assembly != typeof(PlayerHealth).Assembly || m is SceneTransition || m is SceneEntrance) continue;
            foreach (Collider2D c in m.GetComponents<Collider2D>()) {
                if (c.gameObject.layer == 7 || c.gameObject.layer == 6 || c.bounds.size.x > 24f || c.bounds.size.y > 8f || c.GetComponent<Tilemap>() != null) continue;
                Bounds b = c.bounds;
                b.Expand(new Vector3(1f, 1.4f, 100f));
                list.Add(b);
            }
        }
        // The hot floors have no collider: they burn by asking.
        foreach (HotFloor m in Object.FindObjectsByType<HotFloor>(FindObjectsSortMode.None))
            foreach (SpriteRenderer sr in m.GetComponentsInChildren<SpriteRenderer>(true)) {
                Bounds b = sr.bounds;
                b.Expand(new Vector3(0.6f, 1.4f, 100f));
                list.Add(b);
            }
        return list;
    }

    // Where a boss fights, nothing may stand in front of his warnings or look like one of them.
    private static List<Bounds> Arenas() {
        var list = new List<Bounds>();
        void Add(Component c) { if (c != null) list.Add(new Bounds(c.transform.position, new Vector3(52f, 30f, 100f))); }
        foreach (string boss in new[] { "King", "MireMother", "ForgeWarden", "SecretaryBird", "HarpyMatriarch", "HollowLibrarian", "MirrorKnight" })
            foreach (MonoBehaviour m in Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                if (m.GetType().Name == boss + "Health" || m.GetType().Name == boss) Add(m);
        return list;
    }

    // Floods the air from where the player stands, so sealed pockets and the outside stay empty.
    private static void Survey(List<Run> floors, List<Run> ceilings) {
        Rect area = look.area;
        int w = Mathf.CeilToInt(area.width), h = Mathf.CeilToInt(area.height);
        var solid = new bool[w, h];
        var air = new bool[w, h];
        var maps = Object.FindObjectsByType<Tilemap>(FindObjectsSortMode.None);
        var hits = new Collider2D[8];
        var filter = new ContactFilter2D { useLayerMask = true, layerMask = GroundMask, useTriggers = false };
        for (int x = 0; x < w; x++)
            for (int y = 0; y < h; y++) {
                var at = new Vector3(area.xMin + x + 0.5f, area.yMin + y + 0.5f, 0f);
                foreach (Tilemap m in maps) if (m.gameObject.layer == 3 && m.HasTile(m.WorldToCell(at))) solid[x, y] = true;
                if (!solid[x, y]) solid[x, y] = Physics2D.OverlapPoint(at, filter, hits) > 0;
            }

        Vector3 p = GameObject.FindGameObjectWithTag("Player").transform.position;
        var queue = new Queue<Vector2Int>();
        var first = new List<Vector2> { p };
        foreach (SceneEntrance e in Object.FindObjectsByType<SceneEntrance>(FindObjectsSortMode.None)) first.Add(e.transform.position);
        foreach (Vector2 f in first) {
            var c = new Vector2Int(Mathf.FloorToInt(f.x - area.xMin), Mathf.FloorToInt(f.y - area.yMin));
            if (c.x >= 0 && c.y >= 0 && c.x < w && c.y < h && !solid[c.x, c.y] && !air[c.x, c.y]) { air[c.x, c.y] = true; queue.Enqueue(c); }
        }
        var steps = new[] { Vector2Int.left, Vector2Int.right, Vector2Int.up, Vector2Int.down };
        while (queue.Count > 0) {
            Vector2Int c = queue.Dequeue();
            foreach (Vector2Int s in steps) {
                Vector2Int n = c + s;
                if (n.x < 0 || n.y < 0 || n.x >= w || n.y >= h || solid[n.x, n.y] || air[n.x, n.y]) continue;
                air[n.x, n.y] = true;
                queue.Enqueue(n);
            }
        }

        float Room(int x, int y, int d) { int n = 0; while (y >= 0 && y < h && air[x, y]) { n++; y += d; } return n; }
        for (int y = 0; y < h; y++)
            foreach (int d in new[] { 1, -1 }) {
                int from = -1;
                float room = 0f;
                bool thin = false;
                for (int x = 0; x <= w; x++) {
                    bool edge = x < w && y - d >= 0 && y - d < h && air[x, y] && solid[x, y - d] && Room(x, y, d) >= 4;
                    if (edge && from < 0) { from = x; room = 999f; thin = false; }
                    if (edge) { room = Mathf.Min(room, Room(x, y, d)); for (int k = 2; k < 5; k++) thin |= y - d * k >= 0 && y - d * k < h && !solid[x, y - d * k]; }
                    if (edge || from < 0) continue;
                    if (x - from >= 3) {
                        float at = area.yMin + (d > 0 ? y : y + 1), mid = area.xMin + (from + x) * 0.5f;
                        // The exact face: not every block sits on the grid.
                        RaycastHit2D hit = Physics2D.Raycast(new Vector2(mid, at + d * 0.9f), Vector2.down * d, 2f, GroundMask);
                        if (hit.collider != null && !hit.collider.isTrigger && hit.distance > 0f) at = hit.point.y;
                        (d > 0 ? floors : ceilings).Add(new Run { a = area.xMin + from, b = area.xMin + x, y = at, room = room, thin = thin });
                    }
                    from = -1;
                }
            }
    }

    private static float R(float a, float b) => a + (float)dice.NextDouble() * (b - a);
    private static bool Chance(float p) => dice.NextDouble() < p;
    private static string Pick(string[] from) => from[dice.Next(from.Length)];

    private static bool Free(List<Bounds> list, float x, float y, float w, float h) {
        var b = new Bounds(new Vector3(x, y + h * 0.5f, 0f), new Vector3(w, h, 1f));
        foreach (Bounds t in list) if (t.Intersects(b)) return false;
        return true;
    }

    private static void Stand(float x, float y, float w, float h) => standing.Add(new Bounds(new Vector3(x, y + h * 0.5f, 0f), new Vector3(w, h, 1f)));

    // WHAT

    private static SpriteRenderer Put(string name, float x, float y, int order, float scale = 1f, float z = 0f, bool flip = false) {
        var go = new GameObject(name);
        go.transform.SetParent(root, false);
        go.transform.position = new Vector3(x, y, z);
        go.transform.localScale = new Vector3(scale, scale, 1f);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = art[name.StartsWith("far_") ? name : look.set + "_" + name];
        sr.sortingOrder = order;
        sr.flipX = flip;
        return sr;
    }

    private static Vector2 Size(string name) => art[name.StartsWith("far_") ? name : look.set + "_" + name].rect.size / 96f;

    private static Light2D Glow(Transform parent, float up, float radius, float intensity) {
        Light2D l = MireAssets.Light(parent, "Glow", new Vector2(0f, up), radius, intensity);
        l.color = look.glow;
        return l;
    }

    private static int ruin;
    private static void Ruins(Run r) {
        if (r.room < 9f || r.b - r.a < 12f || r.thin) return;
        for (float x = r.a + R(6f, 12f); x < r.b - 5f; x += R(24f, 38f)) {
            string name = look.ruins[ruin++ % look.ruins.Length];
            Vector2 s = Size(name);
            // Its foot stays on rock: hanging over a ledge it looks pasted on.
            float half = s.x * 0.4f;
            if (r.b - r.a < half * 2f + 1f) continue;
            float at = Mathf.Clamp(x, r.a + half, r.b - half);
            // Sunk behind the floor, or the camera's angle shows its feet in the air.
            float scale = Mathf.Clamp((r.room + 4f) / s.y, 0.75f, Mathf.Clamp((r.b - r.a) / s.x, 0.8f, 1.5f)) * R(0.9f, 1f);
            SpriteRenderer sr = Put(name, at, r.y - 1.6f, -5, scale, 2.5f, Chance(0.5f));
            sr.color = look.far * R(0.85f, 1.1f);
            sr.color = new Color(sr.color.r, sr.color.g, sr.color.b, 1f);
        }
    }

    private static void Tall(Run r) {
        if (r.room < 7f) return;
        for (float x = r.a + R(3f, 8f); x < r.b - 2.5f; x += R(13f, 21f)) {
            string name = Pick(look.tall);
            Vector2 s = Size(name);
            float scale = R(0.95f, 1.2f);
            if (s.y * scale > r.room - 1f || !Free(arenas, x, r.y, 1f, 1f) || !Free(taken, x, r.y, s.x * scale, s.y * scale)) continue;
            Put(name, x, r.y - 0.12f, -2, scale, 0f, Chance(0.5f));
            Stand(x, r.y, s.x * scale, s.y * scale);
        }
    }

    private static void Low(Run r) {
        for (float x = r.a + R(2f, 6f); x < r.b - 2f; x += R(6f, 11f)) {
            bool pots = Chance(0.34f);
            string name = pots ? "jar_a" : Pick(look.low);
            Vector2 s = Size(name);
            if (!Free(arenas, x, r.y, 1f, 1f) || !Free(taken, x, r.y, s.x, s.y) || !Free(standing, x, r.y, s.x, s.y)) continue;
            Stand(x, r.y, pots ? 2.4f : s.x, s.y);
            if (pots) { int n = dice.Next(1, 4); for (int i = 0; i < n; i++) Jar(x + (i - (n - 1) * 0.5f) * 0.85f, r.y); continue; }
            SpriteRenderer sr = Put(name, x, r.y - 0.08f, -1, name == "bones" ? R(1f, 1.5f) : 1f, 0f, name != "candles" && Chance(0.5f));
            if (name == "candles") Candles(sr);
        }
    }

    private static void Jar(float x, float y) {
        if (Physics2D.Raycast(new Vector2(x, y + 0.5f), Vector2.down, 1f, GroundMask).collider == null) return;
        string kind = Chance(0.6f) ? "jar_a" : "jar_b";
        SpriteRenderer sr = Put(kind, x, y - 0.04f, 0, R(0.95f, 1.15f), 0f, Chance(0.5f));
        GameObject go = sr.gameObject;
        go.layer = LayerMask.NameToLayer("Breakable");
        MireAssets.Box(go, new Vector2(0f, Size(kind).y * 0.5f), Size(kind), true);
        MireAssets.Set(go.AddComponent<PersistentObject>(), "id", $"jar_{scene}_{jars++}", "persistenceType", (int)PersistenceType.Temporary);
        LumenDropper drop = MireAssets.Dropper(go.transform, 1, 2);
        MireAssets.Set(go.AddComponent<LifeJar>(), "shard", art[look.set + "_shard"], "lumens", drop);
    }

    private static void Candles(SpriteRenderer sr) {
        // The four wicks of the drawing, from its middle and its foot, in units.
        var wicks = new[] { new Vector2(-0.56f, 0.6f), new Vector2(-0.15f, 0.96f), new Vector2(0.22f, 0.73f), new Vector2(0.6f, 0.47f) };
        var flames = new Object[wicks.Length];
        for (int i = 0; i < wicks.Length; i++) {
            SpriteRenderer f = Put("flame", 0f, 0f, 0);
            f.transform.SetParent(sr.transform, false);
            f.transform.localPosition = wicks[i];
            f.sharedMaterial = MireAssets.Unlit;
            flames[i] = f.transform;
        }
        MireAssets.Set(sr.gameObject.AddComponent<LifeCandles>(), "flames", flames, "glow", Glow(sr.transform, 1.2f, 6f, 1f));
    }

    private static void Green(Run r) {
        for (float x = r.a + R(0.7f, 1.6f); x < r.b - 0.7f; x += R(0.9f, 2.7f)) {
            double k = dice.NextDouble();
            string name = k < 0.4 ? "grass_a" : k < 0.64 ? "grass_b" : k < 0.76 ? "fern" : k < 0.87 ? "stalk" : k < 0.93 ? "rubble" : null;
            if (name == "stalk" && !Free(arenas, x, r.y, 1f, 1f)) name = "grass_a";
            if (name == null) { x += R(1f, 3f); continue; }
            Vector2 s = Size(name);
            if (x - s.x * 0.5f < r.a || x + s.x * 0.5f > r.b || !Free(taken, x, r.y, s.x, s.y)) continue;
            bool front = name.StartsWith("grass") && Chance(0.35f);
            SpriteRenderer sr = Put(name, x, r.y - 0.1f, front ? 3 : 0, R(0.8f, 1.2f), 0f, Chance(0.5f));
            if (name == "rubble") { sr.sortingOrder = -1; continue; }
            Sway(sr, 2.5f, 22f, false, true);
            if (name != "stalk") continue;
            SpriteRenderer bloom = Put("bloom", 0f, 0f, 1);
            bloom.transform.SetParent(sr.transform, false);
            bloom.transform.localPosition = new Vector3(0f, s.y - 0.4f, 0f);
            bloom.sharedMaterial = MireAssets.Unlit;
            MireAssets.Set(bloom.gameObject.AddComponent<LifeBloom>(), "glow", Glow(bloom.transform, 0.2f, 4.5f, 0.25f));
        }
    }

    private static void Sway(SpriteRenderer sr, float wind, float push, bool hangs, bool cut) =>
        MireAssets.Set(sr.gameObject.AddComponent<LifeSway>(), "wind", wind, "push", push, "hangs", hangs, "cuttable", cut);

    private static void Birds(Run r) {
        for (float x = r.a + R(6f, 16f); x < r.b - 5f; x += R(20f, 34f)) {
            int n = dice.Next(2, 5);
            for (int i = 0; i < n; i++) {
                float at = x + i * R(0.9f, 1.5f);
                if (at > r.b - 1f || !Free(arenas, at, r.y, 1f, 1f) || !Free(taken, at, r.y, 0.9f, 0.9f)) continue;
                SpriteRenderer sr = Put("bird_0", at, r.y - 0.02f, 2, R(0.9f, 1.1f), 0f, Chance(0.5f));
                MireAssets.Set(sr.gameObject.AddComponent<LifeBird>(), "frames", new Object[] { art[look.set + "_bird_0"], art[look.set + "_bird_1"], art[look.set + "_bird_2"] });
            }
        }
    }

    private static void Hang(Run r) {
        for (float x = r.a + R(1f, 4f); x < r.b - 1f; x += R(3f, 8f)) {
            bool big = r.room >= 9f && Chance(0.2f);
            string name = big ? (Chance(0.5f) ? "cage" : "banner") : r.room >= 10f && Chance(0.5f) ? "vine_b" : "vine_a";
            Vector2 s = Size(name);
            if (s.y > r.room - 2.6f || !Free(taken, x, r.y - s.y, s.x, s.y)) continue;
            // Behind him, with a few vines in front for depth.
            SpriteRenderer sr = Put(name, x, r.y + 0.15f, !big && Chance(0.25f) ? 3 : -1, big ? 1.15f : R(0.85f, 1.15f), 0f, Chance(0.5f));
            Sway(sr, big ? 1.5f : 2.5f, big ? 7f : 16f, true, false);
        }
    }

    // Long floors with nobody on them get a walker. Doors, benches and the first steps stay quiet.
    private static void Foes(List<Run> floors) {
        var there = new List<Vector2>();
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) there.Add(e.transform.position);
        var quiet = new List<Vector2> { GameObject.FindGameObjectWithTag("Player").transform.position };
        foreach (SceneTransition t in Object.FindObjectsByType<SceneTransition>(FindObjectsSortMode.None)) quiet.Add(t.transform.position);
        foreach (Interactable t in Object.FindObjectsByType<Interactable>(FindObjectsSortMode.None)) quiet.Add(t.transform.position);

        int n = 0;
        foreach (Run r in floors) {
            if (r.b - r.a < 12f || r.room < 5f) continue;
            for (float x = r.a + 6f; x < r.b - 5f; x += 5f) {
                var at = new Vector2(x, r.y);
                bool ok = Free(taken, x, r.y, 4f, 2f) && Free(arenas, x, r.y, 1f, 1f);
                foreach (Vector2 e in there) ok &= Vector2.Distance(e, at) > 18f;
                foreach (Vector2 q in quiet) ok &= Vector2.Distance(q, at) > 14f;
                if (!ok) continue;
                there.Add(at);
                Kiwi(n++, x, r.y, Mathf.Max(r.a + 1.5f, x - 6f), Mathf.Min(r.b - 1.5f, x + 6f), r.a + 1f, r.b - 1f);
            }
        }
        Debug.Log($"[LifeDresser] {n} walkers");
    }

    // At the top of the hierarchy on purpose: hits push away from the root's position.
    private static void Kiwi(int n, float x, float floor, float a, float b, float floorA, float floorB) {
        var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Kiwi/Kiwi.prefab"));
        go.name = $"{WalkerName}{n}";
        Transform body = go.GetComponentInChildren<EnemyHealth>(true).transform;
        Physics2D.SyncTransforms();
        Bounds box = new Bounds(body.position, Vector3.zero);
        foreach (Collider2D c in body.GetComponents<Collider2D>()) if (!c.isTrigger) box = c.bounds;
        go.transform.position += new Vector3(x - body.position.x, floor + 0.05f - box.min.y, 0f);
        foreach (string zone in new[] { "PatrolPoints", "CombatZonePoints" }) {
            float more = zone == "PatrolPoints" ? 0f : 4f;
            go.transform.Find(zone + "/PointA").position = new Vector3(Mathf.Max(floorA, a - more), body.position.y, 0f);
            go.transform.Find(zone + "/PointB").position = new Vector3(Mathf.Min(floorB, b + more), body.position.y, 0f);
        }
        MireAssets.Set(body.GetComponent<PersistentObject>(), "id", $"walker_{scene}_{n}", "persistenceType", (int)PersistenceType.Temporary);
    }
}

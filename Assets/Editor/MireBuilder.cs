using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

// Lays out the Witch's Mire from the plan in Docs/MIRE.md. The whole level is numbers here, so a
// step that turns out too high is one edit and one click, not an afternoon of repainting.
// Rebuilding replaces everything it made and nothing else; hand-placed objects should go in
// their own root object, not under "Mire".
public static class MireBuilder {
    private const string ScenePath = "Assets/Scenes/Mire.unity";
    private static readonly Color Grass = new Color(0.62f, 0.78f, 0.95f);

    private static Tilemap map;
    private static TileBase tile;
    private static Transform root, scenery, hazards;
    private static Dictionary<string, Sprite> art;
    private static Scene scene;
    private static readonly List<(int a, int b, int top)> platforms = new();

    [MenuItem("Ashenlum/Mire/2 Build the scene")]
    public static void Build() {
        scene = EditorSceneManager.OpenScene(ScenePath);
        art = MireAssets.Scenery;
        foreach (GameObject go in scene.GetRootGameObjects())
            if (go.name == "Mire" || go.name == "MireContent" || go.name.StartsWith("[Mire]")) Object.DestroyImmediate(go);
        Transform grid = GameObject.Find("Grid").transform;
        foreach (string old in new[] { "WorldArt (auto)", "Decor", "BlackSides" }) {
            Transform t = grid.Find(old);
            if (t != null) Object.DestroyImmediate(t.gameObject);
        }
        Transform bg = grid.Find("Background");
        for (int i = bg.childCount - 1; i >= 0; i--) Object.DestroyImmediate(bg.GetChild(i).gameObject);

        root = new GameObject("Mire").transform;
        scenery = Child(root, "Scenery");
        hazards = Child(root, "Water");
        platforms.Clear();

        Terrain();
        Backdrop(bg);
        Dress();
        Populate();
        Cameras();

        GameObject.Find("Player").transform.position = new Vector3(6f, 1.25f, 0f);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[MireBuilder] built and saved");
    }

    // THE GROUND

    private static void Terrain() {
        map = GameObject.Find("Grid/Tilemap").GetComponent<Tilemap>();
        tile = AssetDatabase.LoadAssetAtPath<TileBase>("Assets/Sprites/Tilemap/Square.asset");
        map.transform.position = Vector3.zero;
        map.ClearAllTiles();
        Fill(-60, -80, 400, 90);

        // 1 The way in: low, quiet, one lamp.
        Carve(-14, 0, 22, 5); Carve(3, 6, 22, 8);
        // Under it, the road up from Ashfall. It joins before the gate, so nobody misses the first view.
        Carve(-14, -12, 10, -8); Carve(11, -12, 18, -1);
        // 2 The Dash gate: no room to jump, so the pit has to be dashed.
        Carve(23, 0, 45, 2); Carve(31, -3, 36, -1);

        // 3 The Sunken Basin: the view, the hut, three ways on.
        Carve(46, -20, 120, 18); Carve(58, 19, 112, 26);
        Fill(46, -4, 58, -1);
        Carve(68, -23, 87, -21); Fill(89, -20, 95, -18); Carve(97, -23, 103, -21);
        Fill(111, -20, 120, -5);
        Carve(121, -4, 132, 1);
        // A nook behind thorns, for whoever comes back with the Light Bolt.
        Carve(36, 11, 45, 16); Fill(46, 7, 56, 10);

        // 4 The Warrens: the low road, tight and full of Gulpers.
        Carve(48, -38, 55, -21);
        Carve(48, -38, 76, -33); Carve(62, -32, 72, -30);
        Carve(73, -32, 94, -28); Carve(77, -34, 94, -33); Carve(82, -37, 89, -35);
        Carve(95, -38, 121, -29); Carve(122, -38, 132, -33);
        // The secret goes the other way from everything else.
        Carve(44, -38, 47, -36); Carve(32, -38, 43, -32);

        // 5 The Climb.
        Carve(133, -38, 153, 36);
        Carve(120, 31, 132, 36);

        // 6 The Reed Walk: open sky after the tight climb.
        Carve(154, 26, 226, 46); Carve(168, 47, 206, 52);
        Carve(168, 23, 183, 25); Fill(184, 26, 192, 28); Carve(193, 23, 203, 25);

        // 7 The Drop, 8 the quiet room, and the short way home.
        Carve(227, 1, 240, 34);
        Carve(241, 1, 262, 9);
        Carve(154, 1, 226, 5); Carve(178, 6, 198, 9);

        // 9 The nest, 10 what she was guarding.
        Carve(263, 1, 267, 6);
        Carve(268, 1, 310, 19);
        Carve(311, 1, 323, 6); Carve(324, 1, 338, 10);

        // The grass follows the rock only. Loose platforms wear their own roots.
        map.CompressBounds();
        TilemapDresser.Dress(map, new BoundsInt(-13, -50, 0, 356, 110, 1), Grass, "WorldArt (auto)");

        // Basin, upper route left to right, then the ladder back and the high path to the nook.
        // A ledge directly above another needs ten units between them, or the jump ends at its roots.
        Ledge(60, 66, -5); Ledge(72, 78, -10); Ledge(84, 90, -6); Ledge(94, 100, -10); Ledge(105, 108, -6);
        Ledge(65, 69, -15); Ledge(81, 86, -14); Ledge(101, 104, -15);
        Ledge(93, 98, -1); Ledge(84, 89, 4); Ledge(74, 80, 8); Ledge(63, 69, 11);
        // The Ashfall road.
        Ledge(16, 18, -8); Ledge(11, 12, -4);
        // Warrens.
        Ledge(48, 50, -33); Ledge(53, 55, -28); Ledge(48, 50, -23);
        Ledge(104, 109, -33);
        // The Climb: no two rungs alike. The rung two above cuts a jump short at 5.3, so where the gap is wide the step is low.
        Ledge(145, 153, -33); Ledge(135, 142, -28); Ledge(143, 148, -23); Ledge(133, 139, -18); Ledge(142, 146, -13);
        Ledge(146, 153, -8); Ledge(133, 142, -5); Ledge(142, 147, 1); Ledge(134, 139, 6); Ledge(143, 149, 11);
        Ledge(135, 140, 16); Ledge(143, 148, 21); Ledge(133, 138, 26);
        // The Drop.
        Ledge(235, 240, 21); Ledge(227, 231, 16); Ledge(235, 240, 11); Ledge(227, 231, 6);

        TilemapDresser.RebuildCollision(map);
        foreach ((int a, int b, int top) in platforms) PlatformArt(a, b, top);
    }

    private static void Fill(int x1, int y1, int x2, int y2) => Paint(x1, y1, x2, y2, tile);
    private static void Carve(int x1, int y1, int x2, int y2) => Paint(x1, y1, x2, y2, null);
    private static void Paint(int x1, int y1, int x2, int y2, TileBase t) {
        var area = new BoundsInt(x1, y1, 0, x2 - x1 + 1, y2 - y1 + 1, 1);
        var tiles = new TileBase[area.size.x * area.size.y];
        for (int i = 0; i < tiles.Length; i++) tiles[i] = t;
        map.SetTilesBlock(area, tiles);
    }

    // Walkable at 'top'. Its own collider rather than tiles: tiles are square and black, and
    // would show under the roots.
    private static void Ledge(int a, int b, int top) => platforms.Add((a, b, top));

    private static void PlatformArt(int a, int b, int top) {
        int w = b - a + 1, best = 5;
        foreach (int n in new[] { 5, 6, 7, 8, 10 }) if (Mathf.Abs(n - w) < Mathf.Abs(best - w)) best = n;
        SpriteRenderer sr = Prop($"platform_{best}", (a + b + 1) * 0.5f, top, 4, 1f, false, (a + top) % 2 == 0);
        sr.transform.localScale = new Vector3((float)w / best, Mathf.Clamp((float)w / best, 0.75f, 1.1f), 1f);
        sr.name = $"Platform {a}-{b} at {top}";
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        var box = sr.gameObject.AddComponent<BoxCollider2D>();
        Vector3 s = sr.transform.localScale;
        box.size = new Vector2(w / s.x, 1.5f / s.y);
        box.offset = new Vector2(0f, -0.75f / s.y);
    }

    // BEHIND EVERYTHING

    private static void Backdrop(Transform bg) {
        var sky = GameObject.Find("BackgroundForLight").GetComponent<SpriteRenderer>();
        sky.color = new Color(0.17f, 0.23f, 0.36f);
        sky.transform.position = new Vector3(165f, 5f, sky.transform.position.z);
        // Bigger than the region plus a screen on every side, whatever size the picture is.
        Vector2 size = sky.sprite.bounds.size;
        sky.transform.localScale = new Vector3(480f / size.x, 200f / size.y, 1f);

        Dictionary<string, Sprite> far = MireAssets.Far;
        var middle = new Vector2(165f, 5f);
        Transform moon = Layer(bg, "Moon", middle, new Vector2(0.94f, 0.95f), new Vector2(9f, 6.5f));
        Picture(moon, far["moon"], Vector2.zero, -950, new Color(0.8f, 0.87f, 1f, 0.9f), 1.1f);

        // Far is pale and blue, near is dark: distance is only ever told by value.
        Hills(bg, far["far_1"], middle, 0.82f, -900, new Color(0.23f, 0.31f, 0.47f), 1.5f, -2.5f, 2);
        Hills(bg, far["far_2"], middle, 0.64f, -880, new Color(0.155f, 0.21f, 0.34f), 1.4f, -4f, 3);
        Hills(bg, far["far_3"], middle, 0.42f, -860, new Color(0.095f, 0.13f, 0.225f), 1.3f, -5.5f, 4);

        // Under the ground there is no horizon, only wet rock.
        foreach (Rect r in new[] { new Rect(-60, -17, 106, 28), new Rect(30, -42, 103, 21), new Rect(132.5f, -42, 22, 66), new Rect(118, 28, 16, 12), new Rect(154, -2, 71, 12), new Rect(242, -2, 25, 12), new Rect(34, 9, 12.5f, 10), new Rect(310.5f, -2, 34, 16) }) {
            // Laid down in widening, faint sheets, so the dark gathers instead of starting at a line.
            for (int i = 0; i < 9; i++) {
                float grow = i * 0.9f;
                SpriteRenderer wall = Picture(scenery, MireAssets.Square, r.center, -20, new Color(0.075f, 0.1f, 0.175f, i == 0 ? 1f : 0.2f), 1f);
                wall.name = "Cave wall";
                wall.transform.localScale = new Vector3(r.width + grow * 2f, r.height + grow * 2f, 1f);
            }
        }
    }
    private static Transform Layer(Transform parent, string name, Vector2 anchor, Vector2 follow, Vector2 offset) {
        Transform t = Child(parent, name);
        t.position = anchor + offset;
        MireAssets.Set(t.gameObject.AddComponent<ParallaxLayer>(), "follow", follow, "anchor", anchor);
        return t;
    }

    private static void Hills(Transform bg, Sprite sprite, Vector2 anchor, float follow, int order, Color color, float scale, float down, int copies) {
        Transform t = Layer(bg, sprite.name, anchor, new Vector2(follow, 0.88f), new Vector2(0f, down));
        float w = sprite.bounds.size.x * scale;
        for (int i = -copies; i <= copies; i++) Picture(t, sprite, new Vector2(i * w, 0f), order, color, scale);
        // The land goes on below the drawing.
        SpriteRenderer land = Picture(t, MireAssets.Square, new Vector2(0f, -sprite.bounds.extents.y * scale - 14.9f), order, color, 1f);
        land.transform.localScale = new Vector3(w * (copies * 2 + 1), 30f, 1f);
    }

    private static SpriteRenderer Picture(Transform parent, Sprite sprite, Vector2 at, int order, Color color, float scale) {
        var go = new GameObject(sprite.name);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = at;
        go.transform.localScale = new Vector3(scale, scale, 1f);
        SpriteRenderer sr = MireAssets.Renderer(go, sprite, order, null);
        sr.color = color;
        return sr;
    }

    // SCENERY

    private static void Dress() {
        // The landmark. Every road in the basin passes in front of its windows.
        SpriteRenderer hut = Prop("hut", 92f, -17f, -6, 1.35f);
        foreach (Vector2 w in new[] { new Vector2(-1.55f, 8.2f), new Vector2(1.35f, 8.3f) }) MireAssets.Light(hut.transform, "Window", w / 1.35f, 5f, 1.3f);

        Prop("tree_a", 56f, -20f, -4, 1.25f); Prop("tree_b", 109f, -20f, -5, 1f, false, true); Prop("tree_b", 116f, -4f, -5, 1.1f);
        Prop("tree_a", 163f, 26f, -4, 1.3f, false, true); Prop("tree_b", 189f, 29f, -5, 1.15f); Prop("tree_a", 213f, 26f, -4, 1.45f); Prop("tree_b", 222f, 26f, -6, 1f, false, true);
        Prop("tree_b", 258f, 1f, -5, 0.75f); Prop("tree_a", 331f, 1f, -5, 0.75f, false, true);
        Prop("tree_a", 275f, 1f, -6, 1.35f); Prop("tree_b", 304f, 1f, -6, 1.5f, false, true);

        // Lamps mark the way on, never a dead end.
        foreach (Vector2 l in new[] { new Vector2(8, 0), new Vector2(7, -12), new Vector2(41, 0), new Vector2(57, 0), new Vector2(113, -4), new Vector2(129, -4), new Vector2(157, 26), new Vector2(188, 29), new Vector2(206, 26), new Vector2(225, 26), new Vector2(243, 1), new Vector2(261, 1), new Vector2(75, -38), new Vector2(97, -38), new Vector2(130, -38), new Vector2(316, 1) }) Lamp(l.x, l.y);
        // And one that marks a secret, by standing where no road goes.
        Lamp(49.5f, -38f, true);

        var r = new System.Random(7);
        // Reeds crowd the water and thin out on dry ground.
        float[][] beds = { new[] { 47f, 66f, -20f, 7 }, new[] { 104f, 110f, -20f, 3 }, new[] { 89f, 95f, -17f, 2 }, new[] { 112f, 120f, -4f, 3 }, new[] { 6.5f, 10.5f, 0f, 1 }, new[] { -8f, 8f, -12f, 3 }, new[] { 156f, 167f, 26f, 6 }, new[] { 185f, 192f, 29f, 3 }, new[] { 204f, 225f, 26f, 8 }, new[] { 180f, 197f, 1f, 7 }, new[] { 56f, 76f, -38f, 4 }, new[] { 91f, 94f, -34f, 2 }, new[] { 98f, 121f, -38f, 5 }, new[] { 228f, 240f, 1f, 2 }, new[] { 268f, 279f, 1f, 5 }, new[] { 299f, 310f, 1f, 5 }, new[] { 326f, 337f, 1f, 4 } };
        foreach (float[] b in beds)
            for (int i = 0; i < b[3]; i++)
                Swaying(Prop(i % 4 == 0 ? "reeds_c" : new[] { "reeds_a", "reeds_b", "reeds_c" }[r.Next(3)], Mathf.Lerp(b[0] + 0.8f, b[1] - 0.8f, (i + (float)r.NextDouble() * 0.8f) / b[3]), b[2] - 0.05f,
                    // Whatever stands in front of the player stays below his knees.
                    i % 4 == 0 ? 6 : -2, i % 4 == 0 ? 0.42f : 0.75f + (float)r.NextDouble() * 0.45f, false, r.Next(2) == 0), 1.6f);

        // Roots through the ceilings.
        foreach (float[] h in new[] { new[] { 8f, 9f, 1 }, new[] { 18f, 9f, 1 }, new[] { 50f, 19f, 0 }, new[] { 66f, 27f, 2 }, new[] { 80f, 27f, 0 }, new[] { 101f, 27f, 2 }, new[] { 116f, 19f, 0 }, new[] { 58f, -32f, 1 }, new[] { 67f, -29f, 0 }, new[] { 86f, -27f, 0 }, new[] { 101f, -28f, 1 }, new[] { 115f, -28f, 0 }, new[] { 138f, 37f, 0 }, new[] { 149f, 37f, 2 }, new[] { 126f, 37f, 1 }, new[] { 160f, 47f, 2 }, new[] { 180f, 53f, 2 }, new[] { 199f, 53f, 0 }, new[] { 218f, 47f, 2 }, new[] { 188f, 10f, 2 }, new[] { 165f, 6f, 1 }, new[] { 210f, 6f, 1 }, new[] { 251f, 10f, 0 }, new[] { 276f, 20f, 2 }, new[] { 290f, 20f, 0 }, new[] { 303f, 20f, 2 }, new[] { 331f, 11f, 0 }, new[] { 52f, -5f, 1 }, new[] { 41f, 17f, 1 } })
            Swaying(Prop(new[] { "hang_a", "hang_b", "hang_c" }[(int)h[2]], h[0], h[1] + 0.1f, 2, 1f, false, r.Next(2) == 0), 0.7f);

        Prop("nest", 289.5f, 0.9f, -3, 1.7f);
        foreach (float x in new[] { 72f, 77f, 84f, 99f, 172f, 196f, 200f }) Swaying(Prop("lily", x, x > 150 ? 25.05f : -20.95f, 9, 1f), 0f, new Vector2(0.25f, 0.05f));

        // Black shapes between the player and the screen: they frame a view and never cover a jump.
        Near("fore_tree", 47f, -21f, 1.5f);
        Near("fore_tree", 224f, 23f, 1.6f);

        // The way back runs off into the dark instead of ending at a wall.
        for (int i = 0; i < 6; i++) {
            SpriteRenderer d = Picture(scenery, MireAssets.Square, new Vector2(-25f + i * 0.9f, 2f), 20, new Color(0f, 0f, 0f, i == 0 ? 1f : 0.3f), 1f);
            d.transform.localScale = new Vector3(40f, 60f, 1f);
        }
    }

    private static void Lamp(float x, float y, bool flip = false) {
        SpriteRenderer sr = Prop("lamp", x, y, -1, 1f, false, flip);
        MireAssets.Light(sr.transform, "Light", new Vector2(flip ? -0.62f : 0.62f, 2.9f), 6.5f, 1.25f);
    }

    private static void Near(string name, float x, float y, float scale) {
        SpriteRenderer sr = Prop(name, x, y, 40, scale);
        MireAssets.Set(sr.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(-0.22f, -0.12f), "anchor", new Vector2(x, y + 9f));
    }

    private static void Swaying(SpriteRenderer sr, float angle, Vector2 drift = default) =>
        MireAssets.Set(sr.gameObject.AddComponent<Sway>(), "angle", angle, "drift", drift, "speed", 0.7f + Mathf.Abs(sr.transform.position.x * 0.13f) % 0.5f);

    private static SpriteRenderer Prop(string name, float x, float y, int order, float scale, bool unlit = false, bool flip = false) {
        SpriteRenderer sr = Picture(scenery, art[name], new Vector2(x, y), order, Color.white, scale);
        sr.flipX = flip;
        return sr;
    }

    // LIFE

    private static void Populate() {
        // The gate still throws you back: poison you can stand in would be a way past the Dash.
        Water("Gate", 31, 37, 0, 28.5f, 39.5f, 2);
        Poison("Basin left", 68, 88, -20); Poison("Basin right", 97, 104, -20);
        Poison("Warrens", 82, 90, -34);
        Poison("Reeds left", 168, 184, 26); Poison("Reeds right", 193, 204, 26);

        Door("DoorToRight", new Vector2(6f, 1.25f), "Mire_1", "Right", "Right_3", new Vector2(-12f, 1.5f), new Vector2(2f, 6f));
        Door("DoorToAshfall", new Vector2(4f, -10.75f), "Mire_2", "Start", "Start_2", new Vector2(-10f, 1.2f), new Vector2(2f, 5f));

        Rest("mire_checkpoint", 51.5f, 0); Rest("mire_coven_checkpoint", 251f, 1);

        // Each kind is met alone, in the open, before it is met with company.
        Enemy("Gulper", "mire_gulper_1", 107.5f, -20f); Enemy("Gloommoth", "mire_moth_1", 80f, 0f);
        Enemy("Gulper", "mire_gulper_2", 67f, -38f); Enemy("Gulper", "mire_gulper_3", 102f, -38f); Enemy("Gulper", "mire_gulper_4", 116f, -38f);
        Enemy("Gloommoth", "mire_moth_2", 144f, -17f); Enemy("Gloommoth", "mire_moth_3", 140f, 12f);
        Enemy("Gloommoth", "mire_moth_4", 176f, 34f); Enemy("Gulper", "mire_gulper_5", 214f, 26f); Enemy("Gloommoth", "mire_moth_5", 218f, 33f);
        Enemy("Gulper", "mire_gulper_6", 188f, 1f);
        Witch("mire_witch_1", 118f, -4f, 113.5f, 118f); Witch("mire_witch_2", 162f, 26f, 160f, 165.5f);

        for (int i = 0; i < 3; i++) Prefab("Assets/prefabs/Builds/pogohit.prefab", $"[Mire] pogohit {i + 1}").transform.position = new Vector3(171.5f + i * 4.5f, 29.4f, 0f);

        Money("mire_money_1", 36f, -38f); Money("mire_money_2", 123f, 31f); Money("mire_money_3", 39f, 11f); Money("mire_money_4", 333f, 1f);

        GameObject wall = Prefab("Assets/prefabs/Builds/BreakableWall.prefab", "[Mire] Cracked wall");
        Transform w = wall.transform.Find("Wall");
        w.localScale = new Vector3(1.5f, 1.32f, 1f);
        wall.transform.position += new Vector3(47.4f, -36.6f, 0f) - w.position;
        MireAssets.Set(w.GetComponent<BreakableWall>(), "wallID", "mire_warrens_wall");

        Vines("mire_nook_vines", 45.2f, 11f); Vines("mire_far_vines", 323.5f, 1f);
        Shortcut();
        Boss();
    }

    // Its bright edge is always visible, whichever kind it is.
    private static SpriteRenderer Bog(string name, int a, int b, int bank, int depth, string layer) {
        float w = b - a, surface = bank - 0.95f;
        SpriteRenderer sr = Picture(hazards, art["bog"], new Vector2((a + b) * 0.5f, surface), 8, new Color(1f, 1f, 1f, 0.6f), 1f); // Thin enough to see yourself standing in it.
        sr.name = "Bog " + name;
        sr.gameObject.layer = LayerMask.NameToLayer(layer);
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(w, depth);
        var box = sr.gameObject.AddComponent<BoxCollider2D>();
        box.isTrigger = true;
        box.size = new Vector2(w - 0.3f, depth - 0.45f);
        box.offset = new Vector2(0f, -depth * 0.5f - 0.2f);
        for (float x = a + 3f; x < b; x += 7f) MireAssets.Light(sr.transform, "Glow", new Vector2(x - (a + b) * 0.5f, 0.3f), 4f, 0.55f);
        return sr;
    }

    private static void Poison(string name, int a, int b, int bank) => Bog(name, a, b, bank, 2, "Water").gameObject.AddComponent<PoisonWater>();

    // Strikes once and puts the player back on the bank he came from.
    private static void Water(string name, int a, int b, int bank, float backLeft, float backRight, int depth) {
        SpriteRenderer sr = Bog(name, a, b, bank, depth, "Spike");
        var points = new Object[2];
        for (int i = 0; i < 2; i++) {
            Transform p = Child(sr.transform, i == 0 ? "Back left" : "Back right");
            p.position = new Vector3(i == 0 ? backLeft : backRight, bank + 1.25f, 0f);
            points[i] = p;
        }
        MireAssets.Set(sr.gameObject.AddComponent<Spike>(), "damageAmount", 15, "points", points);
    }

    private static void Door(string name, Vector2 at, string id, string to, string target, Vector2 offset, Vector2 size) {
        var go = new GameObject(name);
        go.transform.SetParent(root, false);
        go.transform.position = at;
        MireAssets.Set(go.AddComponent<SceneEntrance>(), "entranceId", id);
        MireAssets.Set(go.AddComponent<SceneTransition>(), "sceneToLoad", to, "targetEntranceId", target);
        var box = go.AddComponent<BoxCollider2D>();
        box.isTrigger = true;
        box.offset = offset;
        box.size = size;
    }

    private static GameObject Prefab(string path, string name) {
        var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path), scene);
        go.name = name;
        return go;
    }

    // At the top of the hierarchy on purpose: hits push away from the root's position.
    private static void Enemy(string kind, string id, float x, float y) {
        GameObject go = Prefab($"{MireAssets.Prefabs}{kind}.prefab", "[Mire] " + id);
        go.transform.position = new Vector3(x, y + 0.03f, 0f);
        MireAssets.Set(go.GetComponent<PersistentObject>(), "id", id, "persistenceType", (int)PersistenceType.Temporary);
    }

    private static void Witch(string id, float x, float floor, float a, float b) {
        GameObject go = Prefab("Assets/prefabs/Enemies/Witch/Witch.prefab", "[Mire] " + id);
        Transform body = go.transform.Find("Witch");
        go.transform.position += new Vector3(x, floor + 2.8f, 0f) - body.position;
        go.transform.Find("Point1").position = new Vector3(a, body.position.y, 0f);
        go.transform.Find("Point2").position = new Vector3(b, body.position.y, 0f);
        MireAssets.Set(body.GetComponent<PersistentObject>(), "id", id);
        // The Light Bolt is the Mother's to give.
        MireAssets.Set(body.GetComponent<WitchAI>(), "drops", null);
    }

    private static void Money(string id, float x, float floor) {
        GameObject go = Prefab("Assets/prefabs/Builds/MoneyBox.prefab", "[Mire] " + id);
        var box = go.GetComponent<BoxCollider2D>();
        go.transform.position = new Vector3(x, floor - box.offset.y + box.size.y * 0.5f, 0f);
        MireAssets.Set(go.GetComponent<PersistentObject>(), "id", id);
    }

    private static void Rest(string id, float x, float floor) {
        GameObject go = Prefab("Assets/prefabs/CheckpointRelated/Checkpoint.prefab", "[Mire] " + id);
        go.transform.position = new Vector3(x, floor + 4.25f, 0f);
        MireAssets.Set(go.GetComponent<CheckPoint>(), "checkpointEntranceId", id);
    }

    private static void Vines(string id, float x, float floor) {
        GameObject go = Prefab(MireAssets.Prefabs + "Vine Gate.prefab", "[Mire] " + id);
        go.transform.position = new Vector3(x, floor, 0f);
        MireAssets.Set(go.GetComponent<VineGate>(), "gateId", id);
    }

    // Opens from the quiet room only, and turns the far end of the region into its middle.
    private static void Shortcut() {
        var go = new GameObject("[Mire] Shortcut door");
        go.transform.position = new Vector3(222f, 1f, 0f);
        var range = go.AddComponent<BoxCollider2D>();
        range.isTrigger = true;
        range.size = new Vector2(6f, 5f);
        range.offset = new Vector2(0f, 2.5f);

        var pic = new GameObject("Door");
        pic.transform.SetParent(go.transform, false);
        pic.transform.localScale = new Vector3(1f, 0.84f, 1f);
        SpriteRenderer sr = MireAssets.Renderer(pic, art["door"], 5, null);
        var block = new GameObject("Blocker") { layer = LayerMask.NameToLayer("Ground") };
        block.transform.SetParent(go.transform, false);
        var solid = block.AddComponent<BoxCollider2D>();
        solid.size = new Vector2(1.4f, 5.2f);
        solid.offset = new Vector2(0f, 2.6f);

        var prompt = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/UI/InteractPrompt.prefab"), scene);
        prompt.transform.SetParent(go.transform, false);
        prompt.transform.localPosition = new Vector3(0f, 6.4f, 0f);
        MireAssets.Set(go.AddComponent<ShortcutDoor>(), "doorId", "mire_shortcut", "blocker", solid, "visual", sr, "opensFromRight", true);
    }

    private static void Boss() {
        var arena = new GameObject("[Mire] Nest");
        Transform left = Child(arena.transform, "Left edge"), right = Child(arena.transform, "Right edge");
        left.position = new Vector3(268f, 1f, 0f);
        right.position = new Vector3(311f, 1f, 0f);

        GameObject boss = Prefab(MireAssets.Prefabs + "Mire Mother.prefab", "[Mire] Mire Mother");
        boss.transform.position = new Vector3(289.5f, 1f, 0f);
        MireAssets.Set(boss.GetComponent<MireMother>(), "leftEdge", left, "rightEdge", right);

        var gates = new Object[2];
        for (int i = 0; i < 2; i++) {
            var g = new GameObject(i == 0 ? "Gate in" : "Gate out") { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(arena.transform, false);
            g.transform.position = new Vector3(i == 0 ? 266.5f : 312.5f, 1f, 0f);
            MireAssets.Renderer(g, art["gate"], 7, null);
            var b = g.AddComponent<BoxCollider2D>();
            b.size = new Vector2(1.6f, 6f);
            b.offset = new Vector2(0f, 3f);
            gates[i] = g;
        }
        var start = arena.AddComponent<BoxCollider2D>();
        start.isTrigger = true;
        start.size = new Vector2(2f, 18f);
        start.offset = new Vector2(275f, 10f);
        MireAssets.Set(arena.AddComponent<MireEncounter>(), "boss", boss.GetComponent<MireMother>(), "gates", gates,
            "reward", AssetDatabase.LoadAssetAtPath<ActiveAbility>("Assets/Data/Abilities/ProjectileAbility.asset"));
    }

    // CAMERA

    private static void Cameras() {
        Transform rooms = GameObject.Find("RoomBounds").transform;
        Transform first = rooms.childCount > 0 ? rooms.GetChild(0) : null;
        for (int i = rooms.childCount - 1; i > 0; i--) Object.DestroyImmediate(rooms.GetChild(i).gameObject);
        // One box per room: the camera needs few of them, the map screen draws every one.
        var list = new (string name, Rect area)[] {
            ("The Way In", new Rect(-14, 0, 37, 9)), ("Ashfall Road", new Rect(-14, -12, 33, 11.3f)), ("Dash Gate", new Rect(23, -3, 23, 6)),
            ("Sunken Basin", new Rect(46, -23, 87, 50)), ("Thorn Nook", new Rect(32, 11, 14, 6)), ("Warrens", new Rect(32, -38, 101, 14.3f)),
            ("The Climb", new Rect(133, -38, 21, 75)), ("Hanging Ledge", new Rect(120, 31, 13, 6)), ("Reed Walk", new Rect(154, 23, 73, 30)),
            ("The Drop", new Rect(227, 10, 14, 25)), ("Quiet Room", new Rect(154, 1, 113, 9)), ("Nest", new Rect(267, 1, 45, 19)), ("Beyond", new Rect(312, 1, 27, 10)) };
        for (int i = 0; i < list.Length; i++) {
            Transform t = i == 0 ? first : Object.Instantiate(first.gameObject, rooms).transform;
            t.name = list[i].name;
            Rect r = list[i].area;
            bool nest = t.name == "Nest";
            // Held a little apart, so a player in a doorway is in one room and not in two.
            // The nest stops short of its walls, so the whole floor she fights on stays in view.
            Room(t, new Rect(r.x + 0.55f, r.y, r.width - 1.1f, r.height), nest ? 5.5f : 3f, nest, nest ? 284f : 0f, nest ? 295f : 0f);
        }

        GameObject bounds = GameObject.Find("Camera/Camera Bounds");
        bounds.GetComponent<PolygonCollider2D>().SetPath(0, new[] { new Vector2(-40, -60), new Vector2(380, -60), new Vector2(380, 70), new Vector2(-40, 70) });
        foreach (string n in new[] { "VCam_Gameplay", "Camera" }) {
            Transform c = GameObject.Find("Camera/" + n).transform;
            c.position = new Vector3(6f, 4f, c.position.z);
        }
    }

    private static void Room(Transform t, Rect area, float up, bool lockX, float min, float max) {
        t.position = area.center;
        var b = t.GetComponent<BoxCollider2D>();
        b.offset = Vector2.zero;
        b.size = area.size;
        MireAssets.Set(t.GetComponent<CameraRoomBounds>(), "trackedYOffset", up, "lockX", lockX, "minX", min, "maxX", max, "lockY", false);
    }

    private static Transform Child(Transform parent, string name) {
        Transform t = new GameObject(name).transform;
        t.SetParent(parent, false);
        return t;
    }
}

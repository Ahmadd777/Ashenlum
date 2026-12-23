using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

// Lays out the Witch's Mire from the plan in Docs/regions/Mire-v2.md. The whole level is numbers here, so a
// step that turns out too high is one edit and one click, not an afternoon of repainting.
// Rebuilding replaces everything it made and nothing else; hand-placed objects should go in
// their own root object, not under "Mire".
public static class MireBuilder {
    private const string ScenePath = "Assets/Scenes/Mire.unity";

    private static Tilemap map;
    private static TileBase tile;
    private static Transform root, scenery, hazards;
    private static Dictionary<string, Sprite> art;
    private static Scene scene;
    private static readonly List<(int a, int b, int top, string skin)> platforms = new();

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
        Caves();
        TerrainDresser.Finish();
        Populate();
        TerrainDresser.Strew(Child(root, "Growth"), map, 5, p => {
            foreach (SpriteRenderer sr in hazards.GetComponentsInChildren<SpriteRenderer>())
                if (Mathf.Abs(p.x - sr.transform.position.x) < sr.size.x * 0.5f + 0.5f && p.y < sr.transform.position.y + 0.3f && p.y > sr.transform.position.y - sr.size.y - 1.5f) return true;
            return false;
        });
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

        // 1 The way in: low, quiet, one lamp. 2 Under it, the road up from Ashfall.
        // Halls at the gates: each stands thirteen units tall.
        Carve(-14, 0, 22, 5); Carve(3, 6, 22, 8); Carve(-14, 6, 8, 14);
        Carve(-14, -12, 7, -4); Carve(8, -12, 10, -8); Carve(11, -12, 18, -1);
        // 3 The Dash gate: no room to jump, so the pit has to be dashed.
        Carve(23, 0, 45, 2); Carve(31, -3, 36, -1);

        // 4 The Sitting Hut, and the nook behind thorns.
        Carve(46, -20, 120, 18); Carve(58, 19, 99, 24); Fill(100, 10, 120, 18);
        Fill(46, -4, 58, -1); Fill(46, -7, 52, -5);
        Carve(66, -23, 80, -21); Fill(81, -20, 83, -19); Fill(84, -20, 102, -17); Fill(103, -20, 104, -19);
        Carve(105, -23, 110, -21); Fill(111, -20, 120, -5);
        Carve(36, 11, 45, 16); Fill(46, 7, 56, 10);

        // 5 The Larder, 6 the Lamp Well, 7 the Cellar.
        Carve(48, -38, 55, -21); Carve(30, -38, 47, -30); Carve(34, -29, 43, -27);
        Carve(4, -44, 29, -34); Fill(26, -44, 29, -42); Carve(10, -47, 19, -45);
        // Behind the well: water that comes from somewhere else.
        Carve(-12, -44, 3, -36); Carve(-32, -44, -13, -31);
        Carve(20, -33, 26, -8); Carve(19, -12, 19, -8);
        Carve(4, -33, 6, -25); Carve(-8, -30, 3, -25);
        Carve(56, -38, 58, -36); Carve(59, -38, 79, -30); Carve(63, -41, 74, -39);

        // 8 The Canopy, and the long fall out of it.
        Carve(60, 25, 68, 30); Carve(58, 31, 149, 48); Carve(74, 49, 132, 54);
        Carve(81, 28, 100, 30); Fill(101, 31, 103, 31); Fill(104, 31, 116, 35);
        Carve(119, 28, 132, 30); Fill(117, 31, 118, 31); Fill(133, 31, 149, 39);
        Carve(150, 9, 156, 48); Carve(140, 13, 149, 17);

        // 9 The Crossroads, 10 the Drowned Street.
        Carve(121, -4, 133, 1); Carve(134, -4, 158, 8);
        Carve(159, -4, 159, 8); Carve(160, -4, 226, 18); Carve(165, 19, 215, 23); Carve(164, -7, 212, -5); Carve(227, -4, 233, 0);

        // 11 Under the House, 12 the Root Gallery, 13 the Broken Causeway, 14 the Spore Hall.
        Carve(90, -25, 95, -17); Carve(84, -34, 118, -26);
        Carve(119, -34, 162, -12); Carve(127, -37, 148, -35); Fill(151, -34, 156, -30); Fill(157, -34, 162, -26);
        Carve(163, -22, 200, -11); Carve(169, -25, 194, -23);
        Carve(201, -26, 233, -12); Carve(234, -26, 241, 9);

        // 15 Last Rest, 16 the nest, 17 what she was guarding.
        Carve(242, 1, 262, 9); Carve(263, 1, 267, 6); Carve(268, 1, 310, 19);
        Carve(311, 1, 323, 6); Carve(324, 1, 350, 15);

        // Under two cracked floors: a drop from the street to the causeway, and a vault in the canopy's rock.
        Carve(215, -11, 219, -5); Carve(103, 25, 112, 30); Carve(107, 31, 112, 35); Fill(111, 25, 112, 29);

        // The grass follows the rock only. Loose platforms wear their own roots.
        map.CompressBounds();

        // A ledge directly above another needs ten units between them, or the jump ends at its roots.
        Ledge(16, 18, -8); Ledge(11, 12, -4);
        Ledge(59, 63, -5); Ledge(65, 69, -10); Ledge(60, 64, -15); Ledge(75, 80, -6);
        Ledge(104, 107, -12, "plank"); Ledge(108, 110, -8, "plank");
        Ledge(48, 50, -23); Ledge(53, 55, -28); Ledge(48, 50, -33);
        Ledge(104, 111, 49);
        Ledge(168, 174, 0, "roof"); Ledge(179, 185, 3, "roof"); Ledge(190, 193, 7, "roof"); Ledge(197, 203, 3, "roof"); Ledge(207, 210, 0, "roof");
        Ledge(94, 95, -20); Ledge(90, 91, -24); Ledge(94, 98, -29);
        Ledge(129, 133, -30); Ledge(137, 142, -27); Ledge(145, 148, -30);
        Ledge(216, 220, -16);

        TilemapDresser.RebuildCollision(map);
        // Every district has its own stone: a player should know where he is with the map closed.
        TerrainDresser.Skin(map,
            (new Rect(30, -38, 26, 15), new Color(1.25f, 0.98f, 0.86f)), (new Rect(-8, -47, 38, 35), new Color(0.8f, 1.12f, 1.12f)), (new Rect(-32, -44, 24, 14), new Color(0.95f, 1.15f, 1.2f)), (new Rect(56, -41, 24, 12), new Color(1.2f, 0.95f, 0.95f)),
            (new Rect(58, 27, 100, 28), new Color(0.98f, 1.1f, 0.95f)), (new Rect(84, -34, 35, 10), new Color(1.12f, 0.9f, 1.15f)), (new Rect(119, -37, 44, 26), new Color(1.1f, 0.88f, 1.2f)),
            (new Rect(163, -25, 38, 15), new Color(0.85f, 1f, 1.2f)), (new Rect(201, -26, 41, 18), new Color(0.78f, 1.2f, 1.05f)), (new Rect(267, 1, 45, 19), new Color(1.2f, 0.88f, 1.02f)));
        foreach ((int a, int b, int top, string skin) in platforms) PlatformArt(a, b, top, skin);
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
    private static void Ledge(int a, int b, int top, string skin = "platform") => platforms.Add((a, b, top, skin));

    private static void PlatformArt(int a, int b, int top, string skin) {
        int[] sizes = skin == "roof" ? new[] { 4, 7 } : skin == "plank" ? new[] { 4 } : new[] { 5, 6, 7, 8, 10 };
        int w = b - a + 1, best = sizes[0];
        foreach (int n in sizes) if (Mathf.Abs(n - w) < Mathf.Abs(best - w)) best = n;
        // A roof has its house under it. Everything else is held up by something you can see.
        if (skin != "roof") { Hold(a, a - 1, a + 0.8f, top); if (w > 2) Hold(b, b + 1, b + 0.2f, top); }
        SpriteRenderer sr = Prop($"{skin}_{best}", (a + b + 1) * 0.5f, top, 4, 1f, false, (a + top) % 2 == 0);
        sr.transform.localScale = new Vector3((float)w / best, Mathf.Clamp((float)w / best, 0.75f, 1.1f), 1f);
        sr.name = $"Platform {a}-{b} at {top}";
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        var box = sr.gameObject.AddComponent<BoxCollider2D>();
        Vector3 s = sr.transform.localScale;
        box.size = new Vector2(w / s.x, 1.5f / s.y);
        box.offset = new Vector2(0f, -0.75f / s.y);
    }

    private static bool Solid(int x, int y) => map.HasTile(new Vector3Int(x, y, 0));

    // A post down to the floor if there is one near, or a rope up to the roof. Neither where the
    // end already grows out of a wall.
    private static void Hold(int cell, int beside, float x, int top) {
        if (Solid(beside, top - 1)) return;
        int y = top - 1;
        while (y > top - 18 && !Solid(cell, y)) y--;
        if (Solid(cell, y)) { Pole("post", x, y + 1, top - 0.6f, -3); return; }
        y = top;
        while (y < top + 40 && !Solid(cell, y)) y++;
        if (Solid(cell, y)) Pole("rope", x, top - 0.5f, y + 0.2f, -3);
    }

    private static SpriteRenderer Pole(string kind, float x, float bottom, float up, int order) {
        SpriteRenderer sr = Prop(kind, x, (bottom + up) * 0.5f, order, 1f);
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(sr.sprite.bounds.size.x, up - bottom);
        return sr;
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

        // Another house, going somewhere. Nobody will believe the player who says he saw it.
        Transform far2 = Layer(bg, "Far hut", middle, new Vector2(0.7f, 0.88f), new Vector2(0f, -3f));
        SpriteRenderer walker = Picture(far2, art["hut"], Vector2.zero, -870, new Color(0.1f, 0.14f, 0.25f), 0.42f);
        MireAssets.Set(walker.gameObject.AddComponent<Wanderer>(), "speed", 0.5f, "distance", 90f);

        // Under the ground there is no horizon, only wet rock.
        foreach (Rect r in new[] { new Rect(-60, -17, 106, 28), new Rect(-10, -49, 90, 25), new Rect(82, -39, 161, 29), new Rect(120, -6, 39, 16), new Rect(138, 10, 22, 22), new Rect(233, -12, 34, 23), new Rect(34, 9, 12.5f, 10), new Rect(310.5f, -2, 34, 16) }) {
            // Laid down in widening, faint sheets, so the dark gathers instead of starting at a line.
            for (int i = 0; i < 9; i++) {
                float grow = i * 0.9f;
                SpriteRenderer wall = Picture(scenery, MireAssets.Square, r.center, -20, new Color(0.075f, 0.1f, 0.175f, i == 0 ? 1f : 0.2f), 1f);
                wall.name = "Cave wall";
                wall.transform.localScale = new Vector3(r.width + grow * 2f, r.height + grow * 2f, 1f);
            }
        }
    }
    private static void Caves() {
        Transform air = Child(root, "Air");
        // Behind the treetops there are more treetops.
        foreach (float[] t in new[] { new[] { 66f, 26f, 1.9f, 0 }, new[] { 82f, 24f, 2.3f, 1 }, new[] { 97f, 25f, 2f, 0 }, new[] { 113f, 24f, 2.4f, 1 }, new[] { 129f, 26f, 2.1f, 0 }, new[] { 146f, 27f, 2f, 1 } })
            for (int back = 0; back < 2; back++) {
                SpriteRenderer sr = Prop(t[3] == back ? "tree_a" : "tree_b", t[0] + back * 8f, t[1], -30 + back * 4, t[2] * (1.15f - back * 0.2f), false, back == 1);
                sr.color = back == 0 ? new Color(0.95f, 1.05f, 1.15f) : new Color(0.62f, 0.7f, 0.82f);
                MireAssets.Set(sr.gameObject.AddComponent<ParallaxLayer>(), "follow", back == 0 ? new Vector2(0.3f, 0.12f) : new Vector2(0.16f, 0.06f), "anchor", new Vector2(t[0], 40f));
            }
        TerrainDresser.Cave(air, new Rect(-14, 0, 37, 15), new Color(0.22f, 0.30f, 0.48f), 1, 2, false);
        TerrainDresser.Cave(air, new Rect(-14, -12, 33, 11), new Color(0.25f, 0.26f, 0.42f), 2, 0, false);
        TerrainDresser.Cave(air, new Rect(23, -3, 23, 6), new Color(0.20f, 0.29f, 0.45f), 3, 0, false);
        TerrainDresser.Cave(air, new Rect(36, 11, 10, 6), new Color(0.19f, 0.32f, 0.39f), 4, 1, false);
        TerrainDresser.Cave(air, new Rect(30, -38, 26, 14), new Color(0.33f, 0.26f, 0.35f), 5, 1, false, ("ribs", 43f, -38.5f, 0.95f));
        TerrainDresser.Cave(air, new Rect(-8, -47, 38, 34), new Color(0.17f, 0.35f, 0.46f), 6, 3, false, ("arch", 13f, -45f, 2.1f));
        TerrainDresser.Cave(air, new Rect(-32, -44, 24, 14), new Color(0.24f, 0.36f, 0.44f), 18, 2, false);
        TerrainDresser.Cave(air, new Rect(56, -41, 24, 12), new Color(0.32f, 0.25f, 0.35f), 7, 0, false, ("skull", 69f, -39.5f, 1.3f));
        TerrainDresser.Cave(air, new Rect(84, -34, 35, 10), new Color(0.29f, 0.23f, 0.43f), 8, 0, false, ("arch", 101f, -34.5f, 0.95f));
        TerrainDresser.Cave(air, new Rect(119, -37, 44, 26), new Color(0.30f, 0.25f, 0.49f), 9, 3, false, ("skull", 141f, -36f, 3.1f));
        TerrainDresser.Cave(air, new Rect(163, -25, 38, 15), new Color(0.19f, 0.29f, 0.51f), 10, 2, false, ("arch", 182f, -25f, 1.3f));
        TerrainDresser.Cave(air, new Rect(201, -26, 41, 18), new Color(0.16f, 0.36f, 0.42f), 11, 3, false, ("ribs", 222f, -26.5f, 1.35f));
        TerrainDresser.Cave(air, new Rect(121, -4, 38, 13), new Color(0.22f, 0.29f, 0.48f), 12, 2, false);
        TerrainDresser.Cave(air, new Rect(140, 10, 18, 17), new Color(0.20f, 0.32f, 0.46f), 13, 1, false);
        TerrainDresser.Cave(air, new Rect(234, -7, 33, 17), new Color(0.25f, 0.29f, 0.48f), 14, 2, false, ("skull", 247f, 0f, 1.5f));
        TerrainDresser.Cave(air, new Rect(267, 1, 45, 19), new Color(0.24f, 0.24f, 0.42f), 16, 2, true, ("ribs", 290f, 0f, 1.9f));
        TerrainDresser.Cave(air, new Rect(46, -23, 75, 24), new Color(0.17f, 0.24f, 0.38f), 17, 4, true, ("skull", 66f, -21f, 2.3f));
        TerrainDresser.Cave(air, new Rect(312, 1, 39, 15), new Color(0.28f, 0.29f, 0.46f), 15, 1, false);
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
        // Dead giants behind the tall rooms: the air is never just air.
        foreach (float[] t in new[] { new[] { 72f, -23f, 25f, 1.5f }, new[] { 113f, -5f, 10f, 1f }, new[] { 13f, -47f, -33f, 1.1f }, new[] { 76f, 31f, 55f, 1.3f }, new[] { 124f, 28f, 55f, 1.7f }, new[] { 155f, -12f, 9f, 1.1f }, new[] { 113f, -34f, -25f, 1f }, new[] { 134f, -37f, -11f, 1.4f }, new[] { 158f, -26f, -11f, 0.9f }, new[] { 181f, -25f, -10f, 1.2f }, new[] { 224f, -26f, -11f, 1.3f }, new[] { 256f, 1f, 10f, 0.8f } }) {
            SpriteRenderer sr = Prop("trunk", t[0], t[1] - 0.5f, -15, 1f);
            sr.transform.localScale = new Vector3(t[3], (t[2] - t[1] + 1f) / sr.sprite.bounds.size.y, 1f);
            sr.color = new Color(0.72f, 0.78f, 1f);
        }

        // The branch in the first cavern belongs to a tree.
        Prop("tree_a", 78f, -23f, -4, 1.7f); Prop("tree_b", 115f, -4f, -5, 1.1f); Prop("tree_b", 153f, -4f, -5, 0.95f, false, true);
        Prop("tree_a", 72f, 31f, -4, 1.3f, false, true); Prop("tree_b", 103.6f, 32f, -5, 1f); Prop("tree_a", 136f, 40f, -4, 0.62f);
        Prop("tree_b", 222.5f, -4f, -5, 1.2f); Prop("tree_b", 258f, 1f, -5, 0.75f); Prop("tree_a", 331f, 1f, -5, 0.75f, false, true);
        Prop("tree_a", 275f, 1f, -6, 1.35f); Prop("tree_b", 304f, 1f, -6, 1.5f, false, true);

        // The drowned street. Every roof the player runs on is the top of a home.
        foreach ((float x, float top, string kind) in new[] { (171.5f, 0f, "house_7"), (182.5f, 3f, "house_10"), (192f, 7f, "house_14"), (200.5f, 3f, "house_10"), (209f, 0f, "house_4") }) Prop(kind, x, top - 0.4f, -2, 1f, false, x > 190f);

        // Lit lamps mark the way on, never a dead end. Dead ones ask a question.
        foreach (Vector2 l in new[] { new Vector2(20, 0), new Vector2(7, -12), new Vector2(41, 0), new Vector2(46.3f, -38), new Vector2(129, -4), new Vector2(118, -4), new Vector2(161, -4), new Vector2(160, -26), new Vector2(199, -22), new Vector2(204, -26), new Vector2(244, 1), new Vector2(261, 1), new Vector2(316, 1) }) Lamp(l.x, l.y);
        foreach (Vector2 l in new[] { new Vector2(8, 0), new Vector2(13, 0), new Vector2(98, -34), new Vector2(103, -34), new Vector2(108, -34) }) Prop("lamp", l.x, l.y, -1, 1f).color = new Color(0.32f, 0.34f, 0.45f);

        Prop("sign", 134f, -4f, -1, 1f);
        foreach (Vector3 c in new[] { new Vector3(36, -26.4f, 2.5f), new Vector3(41, -26.4f, 4f), new Vector3(100, -25.4f, 2f), new Vector3(108, -25.4f, 3.5f), new Vector3(214, 23.6f, 6f), new Vector3(148, 8.6f, 2f) }) Cage(c.x, c.y, c.z);
        foreach (float x in new[] { 87f, 101f, 112f }) Prop("shells", x, -34f, -1, 0.9f);
        Prop("nest", 77f, -38f, -3, 0.5f);

        foreach (Vector2 e in new[] { new Vector2(15, 3), new Vector2(54, -17), new Vector2(83, 14), new Vector2(97, 21), new Vector2(9, -36), new Vector2(-6, -27), new Vector2(77, -34), new Vector2(122, 46), new Vector2(66, 44), new Vector2(143, 15), new Vector2(156, 5), new Vector2(86, -29), new Vector2(116, -28), new Vector2(152, -16), new Vector2(174, -14), new Vector2(206, -15), new Vector2(230, -22), new Vector2(168, 15), new Vector2(222, 10), new Vector2(334, 6) })
            Prop("eyes", e.x, e.y, -10, 0.55f + e.x % 3 * 0.12f).gameObject.AddComponent<WatchingEyes>();

        var r = new System.Random(7);
        // Reeds crowd the water and thin out on dry ground.
        float[][] beds = { new[] { 53f, 66f, -20f, 6 }, new[] { 84f, 89f, -16f, 3 }, new[] { 97f, 103f, -16f, 2 }, new[] { 112f, 128f, -4f, 5 }, new[] { 6.5f, 10.5f, 0f, 1 }, new[] { -8f, 8f, -12f, 3 }, new[] { 31f, 45f, -38f, 4 }, new[] { 20f, 26f, -44f, 2 }, new[] { 5f, 9f, -44f, 2 }, new[] { 59f, 62f, -38f, 2 }, new[] { 70f, 81f, 31f, 5 }, new[] { 105f, 116f, 36f, 4 }, new[] { 134f, 149f, 40f, 5 }, new[] { 136f, 163f, -4f, 8 }, new[] { 213f, 227f, -4f, 6 }, new[] { 112f, 126f, -34f, 4 }, new[] { 163f, 168f, -22f, 3 }, new[] { 195f, 200f, -22f, 2 }, new[] { 206f, 233f, -26f, 8 }, new[] { 268f, 279f, 1f, 5 }, new[] { 299f, 310f, 1f, 5 }, new[] { 326f, 337f, 1f, 4 } };
        foreach (float[] b in beds)
            for (int i = 0; i < b[3]; i++)
                Swaying(Prop(i % 4 == 0 ? "reeds_c" : new[] { "reeds_a", "reeds_b", "reeds_c" }[r.Next(3)], Mathf.Lerp(b[0] + 0.8f, b[1] - 0.8f, (i + (float)r.NextDouble() * 0.8f) / b[3]), b[2] - 0.05f,
                    // Whatever stands in front of the player stays below his knees.
                    i % 4 == 0 ? 6 : -2, i % 4 == 0 ? 0.42f : 0.75f + (float)r.NextDouble() * 0.45f, false, r.Next(2) == 0), 1.6f);

        // Roots through the ceilings.
        foreach (float[] h in new[] { new[] { 5f, 15f, 1 }, new[] { 18f, 9f, 1 }, new[] { 50f, 19f, 0 }, new[] { 74f, 25f, 2 }, new[] { 86f, 25f, 0 }, new[] { 96f, 25f, 2 }, new[] { 110f, 10f, 0 }, new[] { 52f, -7f, 1 }, new[] { 41f, 17f, 1 }, new[] { 33f, -29f, 1 }, new[] { 45f, -29f, 0 }, new[] { 12f, -33f, 0 }, new[] { 24f, -7f, 1 }, new[] { -3f, -24f, 1 }, new[] { 64f, -29f, 0 }, new[] { 74f, -29f, 1 },
            new[] { 80f, 55f, 2 }, new[] { 94f, 55f, 0 }, new[] { 112f, 55f, 2 }, new[] { 127f, 55f, 0 }, new[] { 142f, 49f, 2 }, new[] { 65f, 49f, 0 }, new[] { 125f, 2f, 1 }, new[] { 141f, 9f, 0 }, new[] { 175f, 24f, 2 }, new[] { 190f, 24f, 0 }, new[] { 205f, 24f, 2 }, new[] { 162f, 19f, 1 }, new[] { 221f, 19f, 0 },
            new[] { 88f, -25f, 1 }, new[] { 104f, -25f, 0 }, new[] { 115f, -25f, 1 }, new[] { 126f, -11f, 2 }, new[] { 141f, -11f, 0 }, new[] { 155f, -11f, 2 }, new[] { 168f, -10f, 0 }, new[] { 182f, -10f, 2 }, new[] { 195f, -10f, 0 }, new[] { 208f, -11f, 2 }, new[] { 222f, -11f, 0 }, new[] { 251f, 10f, 0 }, new[] { 276f, 20f, 2 }, new[] { 290f, 20f, 0 }, new[] { 303f, 20f, 2 }, new[] { 331f, 16f, 0 } })
            Swaying(Prop(new[] { "hang_a", "hang_b", "hang_c" }[(int)h[2]], h[0], h[1] + 0.1f, 2, 1f, false, r.Next(2) == 0), 0.7f);

        Prop("nest", 289.5f, 0.9f, -3, 1.7f);
        foreach (Vector2 l in new[] { new Vector2(70, -20.95f), new Vector2(76, -20.95f), new Vector2(107, -20.95f), new Vector2(14, -44.95f), new Vector2(68, -38.95f), new Vector2(86, 30.05f), new Vector2(95, 30.05f), new Vector2(124, 30.05f), new Vector2(177, -4.95f), new Vector2(188, -4.95f), new Vector2(205, -4.95f), new Vector2(135, -34.95f), new Vector2(144, -34.95f), new Vector2(180, -22.95f) }) Swaying(Prop("lily", l.x, l.y, 9, 1f), 0f, new Vector2(0.25f, 0.05f));


        // Sparks of marsh light, drifting. One cloud per open room.
        foreach (Rect m in new[] { new Rect(46, -20, 74, 44), new Rect(4, -44, 25, 14), new Rect(30, -38, 25, 12), new Rect(58, 31, 91, 20), new Rect(121, -4, 37, 11), new Rect(164, -5, 62, 24), new Rect(84, -34, 34, 8), new Rect(119, -34, 43, 22), new Rect(163, -22, 37, 11), new Rect(201, -26, 32, 14), new Rect(268, 1, 42, 17), new Rect(-14, 0, 36, 7) }) Motes(m);
    }

    private static void Lamp(float x, float y, bool flip = false) {
        SpriteRenderer sr = Prop("lamp", x, y, -1, 1f, false, flip);
        MireAssets.Light(sr.transform, "Light", new Vector2(flip ? -0.62f : 0.62f, 2.9f), 6.5f, 1.25f);
    }

    private static void Cage(float x, float roof, float drop) {
        Transform hook = Child(scenery, "Cage");
        hook.position = new Vector3(x, roof, 0f);
        SpriteRenderer line = Pole("rope", x, roof - drop, roof, -3), c = Prop("cage", x, roof - drop + 0.1f, -3, 1f);
        line.transform.SetParent(hook, true); c.transform.SetParent(hook, true);
        MireAssets.Set(hook.gameObject.AddComponent<Sway>(), "angle", 2.5f, "speed", 0.8f);
    }

    private static void Motes(Rect area) {
        Transform t = Child(scenery, "Motes");
        t.position = area.center;
        var ps = t.gameObject.AddComponent<ParticleSystem>();
        ParticleSystem.MainModule main = ps.main;
        main.startLifetime = new ParticleSystem.MinMaxCurve(5f, 9f);
        main.startSpeed = 0f;
        main.startSize = new ParticleSystem.MinMaxCurve(0.05f, 0.14f);
        main.startColor = new ParticleSystem.MinMaxGradient(new Color(0.85f, 0.96f, 0.42f, 0.7f), new Color(0.6f, 0.75f, 1f, 0.45f));
        main.maxParticles = 120;
        main.prewarm = true;
        ParticleSystem.EmissionModule emission = ps.emission;
        emission.rateOverTime = Mathf.Clamp(area.width * area.height / 120f, 1.5f, 14f);
        ParticleSystem.ShapeModule shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Box;
        shape.scale = new Vector3(area.width, area.height, 0.1f);
        ParticleSystem.NoiseModule noise = ps.noise;
        noise.enabled = true;
        noise.strength = 0.6f;
        noise.frequency = 0.25f;
        ParticleSystem.ColorOverLifetimeModule fade = ps.colorOverLifetime;
        fade.enabled = true;
        var g = new Gradient();
        g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.3f), new GradientAlphaKey(0.2f, 0.6f), new GradientAlphaKey(1f, 0.8f), new GradientAlphaKey(0f, 1f) });
        fade.color = g;
        var look = t.GetComponent<ParticleSystemRenderer>();
        look.sharedMaterial = MireAssets.Unlit;
        look.sortingOrder = 7;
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
        Poison("Hut left", 66, 81, -20); Poison("Hut right", 105, 111, -20);
        Poison("Well", 10, 20, -44); Poison("Cellar", 63, 75, -38);
        Poison("Lantern line", 81, 101, 31); Poison("Rotten boughs", 119, 133, 31);
        Poison("Roots", 127, 149, -34); Poison("Causeway", 169, 195, -22);
        // The third lamp gives the street back.
        SpriteRenderer street = Bog("Street", 164, 213, -4, 2, "Water");
        street.gameObject.AddComponent<PoisonWater>();
        MireAssets.Set(street.gameObject.AddComponent<LampSleeper>(), "lampId", "mire_lamp_street", "givesWay", true, "sink", new Vector2(0f, -3f), "time", 2f);

        Door("DoorToRight", new Vector2(6f, 1.25f), "Mire_1", "Right", "Right_3", new Vector2(-12f, 1.5f), new Vector2(2f, 6f));
        Door("DoorToAshfall", new Vector2(4f, -10.75f), "Mire_2", "Start", "Start_2", new Vector2(-10f, 1.2f), new Vector2(2f, 5f));

        Door("DoorToCinder", new Vector2(337f, 2.25f), "Mire_3", "CinderWorks", "Cinder_1", new Vector2(9f, 1.5f), new Vector2(2f, 6f));

        Door("DoorToLake", new Vector2(-17f, -42.75f), "Mire_4", "MirrorLake", "Lake_3", new Vector2(-13.5f, 1.5f), new Vector2(2f, 6f));

        Rest("mire_checkpoint", 51.5f, 0); Rest("mire_coven_checkpoint", 251f, 1);

        // The first lamp stands two steps from a rest, so the lesson costs nothing.
        Hungry("mire_lamp_shore", 57f, 0f); Hungry("mire_lamp_well", 6f, -44f); Hungry("mire_lamp_canopy", 146f, 40f); Hungry("mire_lamp_street", 224f, -4f);
        LilyPad("mire_lamp_shore", 67, 72, 5, -23f); Cap("mire_lamp_shore", 64.5f, 9f, 1f, 70f, -20f);
        Cap("mire_lamp_well", 23.6f, -42.5f, 0.85f, 80f, -44f);
        Reeds("mire_lamp_well", 20.5f, -12f, 5f); Reeds("mire_lamp_canopy", 148.5f, 40f, 9f);
        Cap(null, 208.5f, -24.5f, 1f, 42f, -26f); Cap(null, 237.8f, -24.5f, 1f, 80f, -26f);
        Hut();

        Rail(5.5f, -41f, 5.5f, -28f); Rail(132f, 46f, 113f, 51f); Rail(204f, 10.5f, 168f, 10.5f); Rail(121f, -28f, 160f, -19.5f);
        foreach (float x in new[] { 120f, 126f }) Rotten(x + 1.5f, x < 125f ? 37f : 39f);
        foreach (float x in new[] { 171f, 177f, 183f, 189f }) Rotten(x + 1.5f, -19f);

        // Each kind is met alone, in the open, before it is met with company.
        Enemy("Gulper", "mire_gulper_1", 39f, -38f); Enemy("Gulper", "mire_gulper_2", 141f, -4f); Enemy("Gulper", "mire_gulper_3", 220f, -4f);
        Enemy("Gulper", "mire_gulper_4", 117f, -34f); Enemy("Gulper", "mire_gulper_5", 224f, -26f);
        Enemy("Gloommoth", "mire_moth_1", 88f, 2f); Enemy("Gloommoth", "mire_moth_2", 15f, -36f); Enemy("Gloommoth", "mire_moth_3", 68f, -33f);
        Enemy("Gloommoth", "mire_moth_4", 110f, 42f); Enemy("Gloommoth", "mire_moth_5", 126f, 46f); Enemy("Gloommoth", "mire_moth_6", 183f, 12f);
        Enemy("Gloommoth", "mire_moth_7", 140f, -20f); Enemy("Gloommoth", "mire_moth_8", 182f, -14f);
        Witch("mire_witch_1", 140f, 40f, 137f, 144f); Witch("mire_witch_2", 200f, 3f, 198f, 202f); Witch("mire_witch_3", 224f, -26f, 217f, 228f);

        // Lanterns on ropes over the water, to be struck and bounced off.
        foreach (float x in new[] { 84.5f, 89f, 93.5f, 98f }) {
            Prefab("Assets/prefabs/Builds/pogohit.prefab", $"[Mire] hook lantern {x}").transform.position = new Vector3(x, 34.5f, 0f);
            Pole("rope", x - 0.25f, 35.4f, 55f, -3);
        }

        Money("mire_money_3", 39f, 11f); Money("mire_money_4", 328f, 1f); Money("mire_money_5", -3f, -30f); Money("mire_money_6", 78f, -38f);
        Money("mire_money_7", 142f, 13f); Money("mire_money_8", 187f, -7f); Money("mire_money_9", 205f, -7f); Money("mire_money_10", 85.5f, -34f); Money("mire_money_11", 218f, -16f);
        Cracked("mire_floor_street", 215, 219, -4); Cracked("mire_floor_vault", 107, 112, 36);
        Prize("mire_vault_setting", 104.5f, 25f, "good", "Assets/Data/Talismen/Talisman Slot.asset", null);
        Money("mire_money_12", 108.5f, 25f);
        Prize("mire_light_dive", 334f, 1f, "coreAbility", "Assets/Data/Abilities/Dive - Core.asset", null);
        Prize("mire_perch_strength", 107.5f, 49f, "strength", "Assets/Data/Strengths/StrengthUpgrade.asset", null);

        GameObject wall = Prefab("Assets/prefabs/Builds/BreakableWall.prefab", "[Mire] Cracked wall");
        Transform w = wall.transform.Find("Wall");
        w.localScale = new Vector3(1.5f, 1.32f, 1f);
        wall.transform.position += new Vector3(57.2f, -36.6f, 0f) - w.position;
        MireAssets.Set(w.GetComponent<BreakableWall>(), "wallID", "mire_cellar_wall");

        Vines("mire_nook_vines", 45.2f, 11f); Vines("mire_far_vines", 323.5f, 1f);
        Shortcut();
        Boss();
    }

    // LAMPS, AND WHAT THEY WAKE

    private static void Hungry(string id, float x, float floor) {
        SpriteRenderer sr = Prop("lamp", x, floor, -1, 1.35f);
        sr.name = "Hungry lamp " + id;
        Light2D glow = MireAssets.Light(sr.transform, "Light", new Vector2(0.62f, 2.9f), 10f, 0f);
        var range = sr.gameObject.AddComponent<BoxCollider2D>();
        range.isTrigger = true;
        range.size = new Vector2(3f, 3f);
        range.offset = new Vector2(0f, 1.5f);
        Prompt(sr.transform, 5.2f);
        MireAssets.Set(sr.gameObject.AddComponent<HungryLamp>(), "lampId", id, "sprite", sr, "glow", glow);
    }

    private static void Prompt(Transform parent, float up) {
        var prompt = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/UI/InteractPrompt.prefab"), scene);
        prompt.transform.SetParent(parent, false);
        prompt.transform.localPosition = new Vector3(0f, up, 0f);
    }

    private static void Stem(float x, float bottom, float top) => Pole("post", x, bottom, top, -3).color = new Color(0.55f, 0.95f, 0.6f);

    private static void LilyPad(string lamp, int a, int b, float top, float ground) {
        Stem((a + b + 1) * 0.5f, ground, top - 5f);
        SpriteRenderer sr = Prop("lilypad", (a + b + 1) * 0.5f, top, 4, 1f);
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        MireAssets.Light(sr.transform, "Glow", new Vector2(0f, 0.6f), 5f, 0.8f);
        var box = sr.gameObject.AddComponent<BoxCollider2D>();
        box.size = new Vector2(b - a + 1, 0.9f);
        box.offset = new Vector2(0f, -0.45f);
        MireAssets.Set(sr.gameObject.AddComponent<LampSleeper>(), "lampId", lamp);
    }

    // The old mushroom in the Mire's colours. 'top' is where feet land; the throw is the launch speed.
    private static void Cap(string lamp, float x, float top, float size, float speed, float ground) {
        Transform holder = Child(root, "Spore cap");
        holder.position = new Vector3(x, top - 1.6f, 0f);
        GameObject go = Prefab("Assets/prefabs/Builds/Mushroom.prefab", "Cap");
        go.transform.SetParent(holder, false);
        go.transform.localScale = new Vector3(size, size, 1f);
        var box = go.GetComponent<BoxCollider2D>();
        go.transform.position = new Vector3(x - box.offset.x * size, top - (box.offset.y + box.size.y * 0.5f) * size, 0f);
        foreach (Light2D l in go.GetComponentsInChildren<Light2D>()) l.color = MireAssets.MarshLight;
        MireAssets.Set(go.GetComponent<PogoTarget>(), "touchBounceForce", speed, "touchSideForce", 0f);
        if (top - ground > 3f) Stem(x, ground, top - 2f);
        if (lamp != null) MireAssets.Set(holder.gameObject.AddComponent<LampSleeper>(), "lampId", lamp);
    }

    // Reeds too thick to push through, until the lamp they shade is lit.
    private static void Reeds(string lamp, float x, float floor, float height) {
        Transform t = Child(root, "Reed wall");
        t.gameObject.layer = LayerMask.NameToLayer("Ground");
        t.position = new Vector3(x, floor, 0f);
        var box = t.gameObject.AddComponent<BoxCollider2D>();
        box.size = new Vector2(1.4f, height);
        box.offset = new Vector2(0f, height * 0.5f);
        for (int i = 0; i < 5; i++) {
            SpriteRenderer sr = Prop(i % 2 == 0 ? "reeds_b" : "reeds_a", x + (i - 2) * 0.4f, floor - 0.05f, 5, 1f, false, i % 2 == 0);
            sr.transform.localScale = new Vector3(0.7f, height * 1.15f / sr.sprite.bounds.size.y, 1f);
            sr.transform.SetParent(t, true);
        }
        MireAssets.Set(t.gameObject.AddComponent<LampSleeper>(), "lampId", lamp, "givesWay", true, "time", 0.7f);
    }

    // Sitting, its porch is the floor over the only road down. Standing, it is the landmark.
    private static void Hut() {
        var go = new GameObject("[Mire] Standing hut") { layer = LayerMask.NameToLayer("Ground") };
        go.transform.position = new Vector3(93f, -16f, 0f);
        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        var porch = go.AddComponent<BoxCollider2D>();
        porch.size = new Vector2(11f, 0.9f);
        porch.offset = new Vector2(0f, -0.45f);

        SpriteRenderer body = Prop("hut", 93f, -22.1f, -6, 1.35f);
        body.transform.SetParent(go.transform, true);
        var windows = new Object[3];
        // Where the drawing has its two windows and its lantern, in pixels from the feet.
        Vector3[] at = { new Vector3(-74.4f, 388.8f, 1f), new Vector3(62f, 396f, 0.8f), new Vector3(186f, 352f, 0.4f) };
        for (int i = 0; i < 3; i++) {
            SpriteRenderer pane = Picture(body.transform, art["pane"], new Vector2(at[i].x, at[i].y) / 64f, -5, Color.white, at[i].z);
            MireAssets.Light(pane.transform, "Light", Vector2.zero, 5f, 1.5f);
            windows[i] = pane.gameObject;
        }
        // Something sits in the doorway, once there is a doorway.
        Prize("mire_hut_kindling", 93f, -16f, "talisman", "Assets/Data/Talismen/Kindling.asset", go.transform);
        MireAssets.Set(go.AddComponent<StandingHut>(), "body", body.transform, "windows", windows, "inside", go.transform.Find("[Mire] mire_hut_kindling").gameObject);
        var so = new SerializedObject(go.GetComponent<StandingHut>());
        SerializedProperty ids = so.FindProperty("lampIds");
        string[] great = { "mire_lamp_well", "mire_lamp_canopy", "mire_lamp_street" };
        ids.arraySize = great.Length;
        for (int i = 0; i < great.Length; i++) ids.GetArrayElementAtIndex(i).stringValue = great[i];
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Rail(float ax, float ay, float bx, float by) {
        var go = new GameObject("Light rail");
        go.transform.SetParent(root, false);
        go.transform.position = new Vector3(ax, ay, 0f);
        MireAssets.Set(go.AddComponent<LightRail>(), "end", new Vector2(bx - ax, by - ay));
    }

    // Only a Light Dive goes through. Its light shows from the first visit, long before he can.
    private static void Cracked(string id, int a, int b, int top) {
        float w = b - a + 1;
        SpriteRenderer sr = Prop("cracked", (a + b + 1) * 0.5f, top, 5, 1f);
        sr.name = "Cracked floor " + id;
        sr.transform.localScale = new Vector3(w / 5f, 1f, 1f);
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        MireAssets.Light(sr.transform, "Light", new Vector2(0f, -0.8f), 4f, 0.9f);
        var box = sr.gameObject.AddComponent<BoxCollider2D>();
        box.size = new Vector2(5f, 1.6f);
        box.offset = new Vector2(0f, -0.8f);
        MireAssets.Set(sr.gameObject.AddComponent<CrackedFloor>(), "floorId", id);
        // What grows on it goes with it.
        for (int i = scenery.childCount - 1; i >= 0; i--) {
            Transform t = scenery.GetChild(i);
            if (t != sr.transform && t.name.StartsWith("reeds") && t.position.x > a - 0.5f && t.position.x < b + 1.5f && Mathf.Abs(t.position.y - top) < 0.5f) t.SetParent(sr.transform, true);
        }
    }

    private static void Rotten(float x, float top) {
        GameObject go = Prefab("Assets/prefabs/Builds/BreakablePlatform.prefab", $"[Mire] rotten bough {x}");
        go.transform.position = new Vector3(x, top - 1f, 0f);
        foreach (SpriteRenderer sr in go.GetComponentsInChildren<SpriteRenderer>()) sr.color *= new Color(0.45f, 0.55f, 0.75f);
    }

    private static void Prize(string id, float x, float floor, string field, string asset, Transform parent) {
        GameObject go = Prefab("Assets/prefabs/Award.prefab", "[Mire] " + id);
        go.transform.position = new Vector3(x, floor + 2.16f, 0f);
        if (parent != null) go.transform.SetParent(parent, true);
        MireAssets.Set(go.GetComponent<Reward>(), "rewardId", id, field, AssetDatabase.LoadAssetAtPath<Object>(asset));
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

    // Opens from the boss's side only, and turns the far end of the region into its middle.
    private static void Shortcut() {
        var go = new GameObject("[Mire] Shortcut door");
        go.transform.position = new Vector3(229.5f, -4f, 0f);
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
        MireAssets.Set(go.AddComponent<ShortcutDoor>(), "doorId", "mire_street_door", "blocker", solid, "visual", sr, "opensFromRight", true);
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
            ("The Way In", new Rect(-14, 0, 37, 15.5f)), ("Ashfall Road", new Rect(-14, -12, 33, 11.3f)), ("Dash Gate", new Rect(23, -3, 23, 6)),
            ("The Sitting Hut", new Rect(46, -23, 75, 49.5f)), ("Thorn Nook", new Rect(36, 11, 10, 6)), ("Larder", new Rect(30, -38, 26, 14.4f)), ("Lamp Well", new Rect(-8, -47, 38, 34.4f)), ("Cellar", new Rect(56, -41, 24, 12)), ("Behind the Well", new Rect(-32, -44, 24, 14)),
            ("Canopy", new Rect(58, 27.5f, 100, 27.5f)), ("The Long Fall", new Rect(140, 9.8f, 18, 17.2f)), ("Crossroads", new Rect(121, -4, 38, 13.3f)), ("Drowned Street", new Rect(159, -7, 75, 31)),
            ("Under the House", new Rect(84, -34, 35, 10.4f)), ("Root Gallery", new Rect(119, -37, 44, 26)), ("Broken Causeway", new Rect(163, -25, 38, 15)), ("Spore Hall", new Rect(201, -26, 41, 18.4f)),
            ("Last Rest", new Rect(234, -7.2f, 33, 17.2f)), ("Nest", new Rect(267, 1, 45, 19)), ("Beyond", new Rect(312, 1, 36, 15.5f)) };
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

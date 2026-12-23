using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

// Lays out the Cinder Works from the plan in Docs/regions/CinderWorks.md, the way MireBuilder does the
// Mire. Rebuilding replaces everything it made; hand-placed objects go in a root of their own.
public static class CinderBuilder {
    private const string ScenePath = "Assets/Scenes/CinderWorks.unity", Art = "Assets/Sprites/Cinder/";
    private const string First = "cinder_igniter_first", West = "cinder_igniter_grub", East = "cinder_igniter_bat";
    private const int PlayerMask = 1 << 7;
    private static readonly Color Fire = new Color(1f, 0.62f, 0.26f), Slagstone = new Color(1.25f, 0.82f, 0.68f);

    private static Tilemap map;
    private static TileBase tile;
    private static Transform root, scenery, hazards;
    private static Dictionary<string, Sprite> art, far;
    private static Scene scene;
    private static readonly List<(int a, int b, int top)> platforms = new();

    [MenuItem("Ashenlum/Cinder Works/2 Import scenery and build the scene")]
    public static void Build() {
        ArtSheetImporter.Import(Art + "WorksScenery.png", "Tools/art/WorksScenery.json", 64f, 1.5f);
        ArtSheetImporter.Import(Art + "WorksFar.png", "Tools/art/WorksFar.json", 40f, 1f, false, true);

        // The Mire's scene already has the player, the cameras and the managers wired up.
        if (AssetDatabase.LoadAssetAtPath<SceneAsset>(ScenePath) == null) AssetDatabase.CopyAsset("Assets/Scenes/Mire.unity", ScenePath);
        scene = EditorSceneManager.OpenScene(ScenePath);
        art = ArtSheetImporter.Load(Art + "WorksScenery.png");
        far = ArtSheetImporter.Load(Art + "WorksFar.png");
        foreach (GameObject go in scene.GetRootGameObjects())
            if (go.name == "Mire" || go.name == "Cinder" || go.name.StartsWith("[Mire]") || go.name.StartsWith("[Cinder]")) Object.DestroyImmediate(go);
        Transform bg = GameObject.Find("Grid").transform.Find("Background");
        for (int i = bg.childCount - 1; i >= 0; i--) Object.DestroyImmediate(bg.GetChild(i).gameObject);

        root = new GameObject("Cinder").transform;
        scenery = Child(root, "Scenery");
        hazards = Child(root, "Slag");
        platforms.Clear();

        Terrain();
        Backdrop(bg);
        Air();
        TerrainDresser.Finish();
        Dress();
        Populate();
        TerrainDresser.Strew(Child(root, "Stones"), map, 9, p => {
            foreach (SpriteRenderer sr in hazards.GetComponentsInChildren<SpriteRenderer>())
                if (Mathf.Abs(p.x - sr.transform.position.x) < sr.size.x * 0.5f + 0.5f && Mathf.Abs(p.y - sr.transform.position.y) < 4f) return true;
            return false;
        }, Slagstone);
        Cameras();

        GameObject.Find("Player").transform.position = new Vector3(-3f, 1.25f, 0f);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Register();
        Debug.Log("[CinderBuilder] built and saved");
    }

    // The game only finds a scene that is on these lists.
    private static void Register() {
        var scenes = new List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
        if (!scenes.Exists(s => s.path == ScenePath)) {
            scenes.Add(new EditorBuildSettingsScene(ScenePath, true));
            EditorBuildSettings.scenes = scenes.ToArray();
        }
        var so = new SerializedObject(AssetDatabase.LoadAssetAtPath<CheckpointDirectory>("Assets/Data/Checkpoint Directory.asset"));
        SerializedProperty list = so.FindProperty("entries");
        foreach ((string id, string title) in new[] { ("cinder_checkpoint", "Cinder Works"), ("cinder_door_checkpoint", "Warden's Door") }) {
            bool known = false;
            for (int i = 0; i < list.arraySize; i++) known |= list.GetArrayElementAtIndex(i).FindPropertyRelative("id").stringValue == id;
            if (known) continue;
            SerializedProperty e = list.GetArrayElementAtIndex(list.arraySize++);
            e.FindPropertyRelative("id").stringValue = id;
            e.FindPropertyRelative("displayName").stringValue = title;
            e.FindPropertyRelative("scene").stringValue = "CinderWorks";
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.SaveAssets();
    }

    // THE GROUND

    private static void Terrain() {
        map = GameObject.Find("Grid/Tilemap").GetComponent<Tilemap>();
        tile = AssetDatabase.LoadAssetAtPath<TileBase>("Assets/Sprites/Tilemap/Square.asset");
        map.transform.position = Vector3.zero;
        map.ClearAllTiles();
        Fill(-50, -50, 318, 98);

        // 1 The Cold Gate, 2 the Slag Walk with the way up from the tunnels in its floor, 3 the First Vent.
        Carve(-24, 0, -3, 14); Carve(-2, 0, 30, 7); Carve(6, 8, 20, 9);
        Carve(31, 0, 70, 12); Carve(46, 13, 60, 15);
        Carve(71, 0, 86, 26); Carve(87, 18, 89, 23);

        // 4 The Boiler. A balcony on the left, a taller one on the right, the tunnels under both.
        Carve(90, -14, 150, 40); Carve(100, 41, 140, 45);
        Fill(90, -6, 101, 17); Fill(132, 6, 150, 29);
        Carve(132, 12, 150, 17);

        // 5 The Grub Tunnels and the igniter at their end.
        Carve(40, -14, 89, -7); Carve(60, -6, 72, -4);
        Carve(18, -20, 39, -5); Carve(33, -4, 37, -1);
        // Behind the igniter, the grave of the one who wore the Cinder Fists.
        Carve(-8, -20, 17, -10);

        // 6 The Bat Flue, the shaft at its end, and the hot flue home.
        Carve(151, -14, 160, -5); Carve(161, -14, 190, 7); Carve(166, -18, 189, -15);
        Carve(191, -14, 200, 20); Carve(151, 12, 190, 17);

        // 7 Bellows Bridge, 8 Last Rest.
        Carve(151, 30, 195, 43); Carve(163, 26, 169, 29); Carve(179, 26, 184, 29);
        Carve(196, 30, 216, 37);

        // The Warden's Forge, and behind it a shaft only his gift can climb.
        Carve(217, 30, 223, 34); Carve(224, 30, 265, 45); Carve(236, 46, 254, 48);
        Carve(266, 30, 272, 34); Carve(273, 30, 277, 58); Carve(278, 53, 296, 67);
        // The same shaft goes on, up into the open air and the Spires.
        Carve(273, 59, 277, 85); Carve(278, 71, 304, 86);

        // 9 The Ember Vault, 10 the Slag Vault under the cracked floor.
        Carve(58, 30, 89, 35);
        Carve(106, -26, 119, -18); Carve(112, -17, 116, -15);
        map.CompressBounds();

        // Up the left side of the Boiler, five or six at a time, never one right above another.
        Ledge(102, 105, 13); Ledge(109, 112, 8); Ledge(102, 105, 3); Ledge(109, 112, -2); Ledge(102, 105, -8);
        Ledge(96, 99, 24); // To the Ember Vault.
        Ledge(169, 172, -12); Ledge(176, 179, -10); Ledge(183, 186, -12);

        TilemapDresser.RebuildCollision(map);
        var skin = new SerializedObject(map.GetComponent<TerrainSkin>());
        skin.FindProperty("surface").colorValue = new Color(0.62f, 0.45f, 0.42f);
        skin.FindProperty("deep").colorValue = new Color(0.085f, 0.052f, 0.06f);
        skin.ApplyModifiedPropertiesWithoutUndo();
        TerrainDresser.Skin(map, "EdgesAsh",
            (new Rect(-24, 0, 55, 9), new Color(0.78f, 0.86f, 1.05f)), (new Rect(18, -20, 71, 17), new Color(1.12f, 0.86f, 0.76f)),
            (new Rect(151, -18, 50, 38), new Color(0.95f, 0.85f, 1.05f)), (new Rect(58, 30, 31, 6), new Color(1.35f, 0.85f, 0.6f)), (new Rect(106, -26, 14, 9), new Color(1.2f, 0.75f, 0.7f)));
        foreach ((int a, int b, int top) in platforms) Platform(a, b, top);
    }

    private static void Fill(int x1, int y1, int x2, int y2) => Paint(x1, y1, x2, y2, tile);
    private static void Carve(int x1, int y1, int x2, int y2) => Paint(x1, y1, x2, y2, null);
    private static void Paint(int x1, int y1, int x2, int y2, TileBase t) {
        var area = new BoundsInt(x1, y1, 0, x2 - x1 + 1, y2 - y1 + 1, 1);
        var tiles = new TileBase[area.size.x * area.size.y];
        for (int i = 0; i < tiles.Length; i++) tiles[i] = t;
        map.SetTilesBlock(area, tiles);
    }

    private static void Ledge(int a, int b, int top) => platforms.Add((a, b, top));
    private static bool Solid(int x, int y) => map.HasTile(new Vector3Int(x, y, 0));

    private static void Platform(int a, int b, int top) {
        int w = b - a + 1, best = w < 5 ? 4 : w < 8 ? 6 : 9;
        if (!Solid(a - 1, top - 1)) Hold(a, a + 0.6f, top);
        if (!Solid(b + 1, top - 1)) Hold(b, b + 0.4f, top);
        SpriteRenderer sr = Prop("iron_" + best, (a + b + 1) * 0.5f, top, 4);
        sr.name = $"Platform {a}-{b} at {top}";
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        sr.transform.localScale = new Vector3((float)w / best, 1f, 1f);
        MireAssets.Box(sr.gameObject, new Vector2(0f, -0.65f), new Vector2(best, 1.3f), false);
    }

    // A girder down to the floor if it is near, or a chain up to the roof: nothing floats.
    private static void Hold(int cell, float x, int top) {
        int y = top - 1;
        while (y > top - 8 && !Solid(cell, y)) y--;
        if (Solid(cell, y)) { Pole("girder", x, y + 1, top - 0.6f, -3); return; }
        y = top;
        while (y < top + 60 && !Solid(cell, y)) y++;
        if (Solid(cell, y)) Pole("chain", x, top - 0.4f, y + 0.2f, -3);
    }

    private static SpriteRenderer Pole(string kind, float x, float bottom, float up, int order) {
        SpriteRenderer sr = Prop(kind, x, (bottom + up) * 0.5f, order);
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(sr.sprite.bounds.size.x, up - bottom);
        return sr;
    }

    // BEHIND EVERYTHING

    private static void Backdrop(Transform bg) {
        var sky = GameObject.Find("BackgroundForLight").GetComponent<SpriteRenderer>();
        sky.color = new Color(0.36f, 0.19f, 0.17f);
        sky.transform.position = new Vector3(95f, 10f, sky.transform.position.z);
        foreach (Light2D l in Object.FindObjectsByType<Light2D>(FindObjectsSortMode.None))
            if (l.lightType == Light2D.LightType.Global) l.color = new Color(1f, 0.9f, 0.86f);

        var middle = new Vector2(95f, 10f);
        Stacks(bg, "stacks_1", middle, 0.82f, -900, new Color(0.30f, 0.155f, 0.145f), 1.6f, 9f);
        Stacks(bg, "stacks_2", middle, 0.64f, -880, new Color(0.215f, 0.115f, 0.115f), 1.6f, 5f);
        Stacks(bg, "stacks_3", middle, 0.42f, -860, new Color(0.135f, 0.078f, 0.085f), 1.6f, 0f);
    }

    private static void Stacks(Transform bg, string name, Vector2 anchor, float follow, int order, Color color, float scale, float down) {
        Transform t = Child(bg, name);
        t.position = anchor + new Vector2(0f, down);
        MireAssets.Set(t.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(follow, 0.88f), "anchor", anchor);
        float w = far[name].bounds.size.x * scale;
        for (int i = -3; i <= 3; i++) Picture(t, far[name], new Vector2(i * w, 0f), order, color, scale);
        Picture(t, MireAssets.Square, new Vector2(0f, -far[name].bounds.extents.y * scale - 14.9f), order, color, 1f).transform.localScale = new Vector3(w * 7f, 30f, 1f);
    }

    private static void Air() {
        Transform air = Child(root, "Air");
        TerrainDresser.Cave(air, new Rect(-24, 0, 55, 15), new Color(0.35f, 0.33f, 0.40f), 1, 2, false);
        TerrainDresser.Cave(air, new Rect(31, 0, 40, 16), new Color(0.52f, 0.34f, 0.31f), 2, 2, false);
        TerrainDresser.Cave(air, new Rect(71, 0, 19, 27), new Color(0.49f, 0.33f, 0.35f), 3, 1, false);
        TerrainDresser.Cave(air, new Rect(18, -20, 22, 16), new Color(0.57f, 0.31f, 0.25f), 4, 1, false);
        TerrainDresser.Cave(air, new Rect(40, -14, 50, 11), new Color(0.49f, 0.30f, 0.26f), 5, 0, false);
        TerrainDresser.Cave(air, new Rect(90, -14, 61, 60), new Color(0.35f, 0.22f, 0.23f), 6, 3, true);
        TerrainDresser.Cave(air, new Rect(151, -18, 50, 26), new Color(0.40f, 0.29f, 0.40f), 7, 2, false);
        TerrainDresser.Cave(air, new Rect(132, 12, 69, 9), new Color(0.55f, 0.31f, 0.23f), 8, 0, false);
        TerrainDresser.Cave(air, new Rect(151, 26, 45, 18), new Color(0.38f, 0.23f, 0.25f), 9, 2, true);
        TerrainDresser.Cave(air, new Rect(196, 30, 21, 8), new Color(0.43f, 0.31f, 0.35f), 10, 1, false);
        TerrainDresser.Cave(air, new Rect(217, 30, 49, 19), new Color(0.44f, 0.24f, 0.2f), 13, 3, false);
        TerrainDresser.Cave(air, new Rect(266, 30, 12, 57), new Color(0.36f, 0.3f, 0.36f), 14, 1, false);
        TerrainDresser.Cave(air, new Rect(278, 71, 27, 16), new Color(0.36f, 0.42f, 0.5f), 16, 1, false);
        TerrainDresser.Cave(air, new Rect(-8, -20, 26, 11), new Color(0.5f, 0.27f, 0.23f), 17, 1, false);
        TerrainDresser.Cave(air, new Rect(278, 53, 19, 15), new Color(0.33f, 0.31f, 0.4f), 15, 1, false);
        TerrainDresser.Cave(air, new Rect(58, 30, 32, 6), new Color(0.65f, 0.33f, 0.20f), 11, 0, false);
        TerrainDresser.Cave(air, new Rect(106, -26, 14, 13), new Color(0.59f, 0.27f, 0.25f), 12, 0, false);
    }

    // SCENERY

    private static void Dress() {
        // The furnace is seen from every height of the Boiler, and it answers when both arms burn.
        SpriteRenderer body = Prop("furnace", 118f, -14.2f, -8, 1.35f), fire = Prop("fire", 118f, -14.2f, -7, 1.35f);
        Light2D glow = Light(fire.transform, new Vector2(0f, 5f), 22f, 0f);
        MireAssets.Set(fire.gameObject.AddComponent<FurnaceFire>(), "igniters", West + " " + East, "sprite", fire, "glow", glow);
        body.color = new Color(0.86f, 0.82f, 0.88f);

        // Pipes run where the steam runs, so a player can follow one from an igniter to its vent.
        foreach (float[] p in new[] { new[] { 28f, 0f, 8f }, new[] { 66f, 0f, 13f }, new[] { 73f, 0f, 27f }, new[] { 30f, -20f, -4f }, new[] { 85f, -14f, -6f }, new[] { 148f, -14f, 6f }, new[] { 93f, 18f, 41f }, new[] { 136f, 30f, 46f }, new[] { 193f, -14f, 21f }, new[] { 153f, 30f, 44f }, new[] { 212f, 30f, 38f }, new[] { 163f, -14f, 8f } })
            Pole("pipe", p[0], p[1], p[2], -9).color = new Color(0.8f, 0.76f, 0.84f);

        foreach (Vector4 g in new[] { new Vector4(56f, 9f, 1.2f, 20f), new Vector4(62.5f, 11.8f, 0.7f, -34f), new Vector4(77f, 20f, 1.3f, 15f), new Vector4(100f, 31f, 1.9f, 9f), new Vector4(109f, 36f, 1.1f, -16f), new Vector4(66f, -8f, 1f, 22f), new Vector4(26f, -11f, 1.4f, -14f), new Vector4(176f, 0f, 1.7f, 11f), new Vector4(186f, 4f, 0.9f, -21f), new Vector4(174f, 38f, 1.5f, 13f), new Vector4(142f, 36f, 1.2f, -18f), new Vector4(236f, 39f, 1.6f, 12f), new Vector4(254f, 40f, 1.9f, -9f) }) {
            SpriteRenderer sr = Prop("gear", g.x, g.y, -11, g.z);
            sr.color = new Color(1.25f, 1.1f, 1.15f);
            // Turns once the furnace does: a machine nobody started should stand still.
            MireAssets.Set(sr.gameObject.AddComponent<FurnaceGear>(), "igniters", g.x < 92f ? g.y < 0f ? West : First : West + " " + East, "speed", g.w);
        }

        foreach (Vector2 l in new[] { new Vector2(4, 0), new Vector2(24, 0), new Vector2(49.5f, 0), new Vector2(91.5f, 18), new Vector2(100.5f, 18), new Vector2(87, -14), new Vector2(60, -14), new Vector2(104, -14), new Vector2(156, -14), new Vector2(191.5f, -14), new Vector2(146, 30), new Vector2(161, 30), new Vector2(187, 30), new Vector2(199, 30), new Vector2(210, 30), new Vector2(155, 12), new Vector2(221, 30), new Vector2(270, 30), new Vector2(280, 53), new Vector2(290, 53), new Vector2(282, 71), new Vector2(-5.5f, -20), new Vector2(13, -20) }) Lamp(l.x, l.y);
        foreach (Vector3 h in new[] { new Vector3(12, 10, 2.5f), new Vector3(36, 13, 4), new Vector3(68, 13, 3), new Vector3(46, -6, 1.5f), new Vector3(80, -6, 1.5f), new Vector3(112, 46, 9), new Vector3(126, 46, 14), new Vector3(168, 8, 5), new Vector3(181, 8, 3), new Vector3(166, 44, 6), new Vector3(182, 44, 8), new Vector3(202, 38, 2) }) Hook(h.x, h.y, h.z);
        foreach (Vector3 h in new[] { new Vector3(14, 0, 0), new Vector3(38.5f, 0, 1), new Vector3(75.5f, 0, 0), new Vector3(69, -14, 1), new Vector3(43, -14, 0), new Vector3(27, -20, 1), new Vector3(134, -14, 1), new Vector3(144, -14, 0), new Vector3(158, -14, 0), new Vector3(157, 30, 1), new Vector3(191, 30, 0), new Vector3(117, -26, 1), new Vector3(60, 30, 0) })
            Prop(h.z > 0f ? "heap_b" : "heap_a", h.x, h.y - 0.05f, -2, 0.9f);
        foreach (Vector2 a in new[] { new Vector2(18, 0), new Vector2(98, 18), new Vector2(141, -14), new Vector2(207.5f, 30) }) Prop("anvil", a.x, a.y - 0.03f, -2);
        Prop("warden", 214.2f, 30f, -2, 1f);

        foreach (Rect m in new[] { new Rect(-12, 0, 43, 8), new Rect(31, 0, 40, 13), new Rect(71, 0, 16, 26), new Rect(90, -14, 61, 54), new Rect(40, -14, 50, 8), new Rect(18, -20, 22, 15), new Rect(151, -14, 50, 21), new Rect(151, 26, 45, 17), new Rect(58, 30, 31, 6) }) Sparks(m);

        // The forge itself: tools on chains, machines in the wall, and nothing on the floor he fights on.
        foreach (Vector3 h in new[] { new Vector3(229, 46, 5), new Vector3(239, 49, 6), new Vector3(251, 49, 7), new Vector3(261, 46, 4) }) Hook(h.x, h.y, h.z);
        foreach (float x in new[] { 226.5f, 263.5f }) Pole("pipe", x, 30f, 46f, -9).color = new Color(0.8f, 0.76f, 0.84f);
        Sparks(new Rect(224, 30, 42, 16));
    }

    private static void Lamp(float x, float y) => Light(Prop("lamp", x, y - 0.03f, -1).transform, new Vector2(0f, 3f), 7.5f, 1.3f);

    private static void Hook(float x, float roof, float drop) {
        Transform t = Child(scenery, "Hook");
        t.position = new Vector3(x, roof, 0f);
        Pole("chain", x, roof - drop, roof + 0.2f, -4).transform.SetParent(t, true);
        Prop("hook", x, roof - drop + 0.2f, -4).transform.SetParent(t, true);
        MireAssets.Set(t.gameObject.AddComponent<Sway>(), "angle", 2f, "speed", 0.6f + x % 1.7f * 0.2f);
    }

    private static Light2D Light(Transform parent, Vector2 at, float radius, float intensity) {
        Light2D l = MireAssets.Light(parent, "Light", at, radius, intensity);
        l.color = Fire;
        return l;
    }

    private static ParticleSystem Particles(Transform parent, string name, Vector3 at, Vector3 area, Color a, Color b, Vector2 size, Vector2 life, float rate, int order) {
        Transform t = Child(parent, name);
        t.position = at;
        var ps = t.gameObject.AddComponent<ParticleSystem>();
        ParticleSystem.MainModule main = ps.main;
        main.startLifetime = new ParticleSystem.MinMaxCurve(life.x, life.y);
        main.startSpeed = 0f;
        main.startSize = new ParticleSystem.MinMaxCurve(size.x, size.y);
        main.startColor = new ParticleSystem.MinMaxGradient(a, b);
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.maxParticles = 160;
        ParticleSystem.EmissionModule emission = ps.emission;
        emission.rateOverTime = rate;
        ParticleSystem.ShapeModule shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Box;
        shape.scale = area;
        ParticleSystem.ColorOverLifetimeModule fade = ps.colorOverLifetime;
        fade.enabled = true;
        var g = new Gradient();
        g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.15f), new GradientAlphaKey(0.6f, 0.7f), new GradientAlphaKey(0f, 1f) });
        fade.color = g;
        var look = t.GetComponent<ParticleSystemRenderer>();
        look.sharedMaterial = MireAssets.Unlit;
        look.sortingOrder = order;
        return ps;
    }

    private static void Rise(ParticleSystem ps, float a, float b, float drift) {
        ParticleSystem.VelocityOverLifetimeModule v = ps.velocityOverLifetime;
        v.enabled = true;
        v.space = ParticleSystemSimulationSpace.World;
        v.x = new ParticleSystem.MinMaxCurve(-drift, drift);
        v.y = new ParticleSystem.MinMaxCurve(a, b);
        v.z = new ParticleSystem.MinMaxCurve(0f, 0f);
    }

    private static void Sparks(Rect r) {
        ParticleSystem ps = Particles(scenery, "Sparks", r.center, new Vector3(r.width, r.height, 0.1f), new Color(1f, 0.72f, 0.3f, 0.85f), new Color(0.95f, 0.36f, 0.14f, 0.6f), new Vector2(0.05f, 0.14f), new Vector2(3f, 6f), Mathf.Clamp(r.width * r.height / 90f, 2f, 16f), 7);
        ParticleSystem.MainModule main = ps.main;
        main.prewarm = true;
        Rise(ps, 0.4f, 1.6f, 0.5f);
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

    private static SpriteRenderer Prop(string name, float x, float y, int order, float scale = 1f) => Picture(scenery, art[name], new Vector2(x, y), order, Color.white, scale);

    // LIFE

    private static void Populate() {
        Door("DoorToMire", new Vector2(-6f, 1.25f), "Cinder_1", "Mire", "Mire_3", new Vector2(-12f, 1.5f), new Vector2(2f, 6f));
        Rest("cinder_checkpoint", 96f, 18f); Rest("cinder_door_checkpoint", 204f, 30f);

        // Teach: short, and a jump clears both. Later ones ask for timing, and two never cool at all.
        Hot(41, 46, 0, 0f, false); Hot(53, 61, 0, 2.3f, false);
        Hot(50, 57, -14, 0f, false); Hot(74, 81, -14, 1.5f, false);
        Hot(160, 178, 12, 0f, true); Hot(65, 88, 30, 0f, true);

        Eye(First, 85f, 0f); Eye(West, 20.5f, -20f); Eye(East, 199f, -14f);
        Vent(80f, 0f, 3f, 17f, First, 0f); Vent(35.5f, -20f, 3f, 20f, West, 0f); Vent(195f, -14f, 3f, 25f, East, 0f);
        Vent(128f, -14f, 5f, 42f, West + " " + East, 0f); Vent(114.5f, -26f, 3f, 12.5f, "", 2.6f);
        Plate(West, 33, 37, 0);

        Slag("Flue", 166, 190, -14, 164f, 192.5f, 4); Slag("Bridge left", 163, 170, 30, 161f, 172.5f, 4); Slag("Bridge right", 179, 185, 30, 176.5f, 187f, 4);

        // Each kind is met alone before it is met with company.
        Enemy("Furnace Grub", "cinder_grub_1", 66f, -14f); Enemy("Furnace Grub", "cinder_grub_2", 47f, -14f); Enemy("Furnace Grub", "cinder_grub_3", 142f, -14f);
        for (int i = 0; i < 3; i++) { Enemy("Spark Bat", "cinder_bat_a" + i, 173f + i * 3.5f, -2f + i % 2); Enemy("Spark Bat", "cinder_bat_b" + i, 142f + i * 2.5f, 37f + i % 2); }
        Enemy("Bellows Golem", "cinder_golem_1", 175f, 30f);

        Money("cinder_money_1", 74f, 0f); Money("cinder_money_2", 24f, -20f); Money("cinder_money_3", 157f, 12f); Money("cinder_money_4", 106.8f, -26f); Money("cinder_money_5", 117.5f, -26f); Money("cinder_money_6", 188f, 12f);
        Prize("cinder_vault_strength", 61.5f, 30f, "strength", "Assets/Data/Strengths/StrengthUpgrade.asset");
        Cracked("cinder_floor_vault", 112, 116, -14);
        Money("cinder_money_7", 282f, 53f);
        Door("DoorToAshfall", new Vector2(286f, 54.25f), "Cinder_2", "Start", "Start_2", new Vector2(9f, 1.5f), new Vector2(2f, 7f));
        Door("DoorToSpires", new Vector2(293f, 72.25f), "Cinder_3", "Spires", "Spires_1", new Vector2(10f, 1.5f), new Vector2(2f, 7f));
        Boss();
    }

    private static void Boss() {
        const float left = 224f, right = 266f, floor = 30f, wide = right - left;
        var arena = new GameObject("[Cinder] Forge");
        Transform l = Child(arena.transform, "Left edge"), r = Child(arena.transform, "Right edge");
        l.position = new Vector3(left, floor, 0f);
        r.position = new Vector3(right, floor, 0f);

        Transform ground = Child(arena.transform, "Forge floor");
        ground.position = new Vector3((left + right) * 0.5f, floor, 0f);
        SpriteRenderer belt = Picture(ground, art["belt_0"], new Vector2(0f, 0.04f), 4, new Color(0.8f, 0.76f, 0.8f), 1f);
        belt.drawMode = SpriteDrawMode.Tiled;
        belt.size = new Vector2(wide, belt.sprite.bounds.size.y);
        const int n = 10;
        var plates = new Object[n];
        var lights = new Object[n];
        for (int i = 0; i < n; i++) {
            SpriteRenderer p = Picture(ground, art["hot_on"], new Vector2((i + 0.5f - n * 0.5f) * wide / n, 0.05f), 5, Color.white, 1f);
            p.drawMode = SpriteDrawMode.Tiled;
            p.size = new Vector2(wide / n, p.sprite.bounds.size.y);
            p.sharedMaterial = MireAssets.Unlit;
            plates[i] = p;
            lights[i] = Light(p.transform, new Vector2(0f, 0.6f), 4.5f, 0f);
        }
        MireAssets.Set(ground.gameObject.AddComponent<WardenFloor>(), "width", wide, "playerLayers", PlayerMask, "belt", belt,
            "frames", new Object[] { art["belt_0"], art["belt_1"], art["belt_2"], art["belt_3"] }, "plates", plates, "lights", lights);

        GameObject boss = Prefab("Assets/prefabs/Cinder/Forge Warden.prefab", "Forge Warden");
        boss.transform.position = new Vector3(250f, floor, 0f);
        MireAssets.Set(boss.GetComponent<ForgeWarden>(), "leftEdge", l, "rightEdge", r, "ground", ground.GetComponent<WardenFloor>());

        var gates = new Object[2];
        for (int i = 0; i < 2; i++) {
            var g = new GameObject(i == 0 ? "Gate in" : "Gate out") { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(arena.transform, false);
            g.transform.position = new Vector3(i == 0 ? left - 1f : right + 1f, floor, 0f);
            MireAssets.Renderer(g, art["gate"], 7, null);
            MireAssets.Box(g, new Vector2(0f, 2.6f), new Vector2(1.7f, 5.2f), false);
            gates[i] = g;
        }
        var start = arena.AddComponent<BoxCollider2D>();
        start.isTrigger = true;
        start.size = new Vector2(2f, 16f);
        start.offset = new Vector2(left + 5f, floor + 8f);
        MireAssets.Set(arena.AddComponent<ForgeEncounter>(), "boss", boss.GetComponent<ForgeWarden>(), "gates", gates,
            "instead", AssetDatabase.LoadAssetAtPath<Object>("Assets/Data/Strengths/StrengthUpgrade.asset"));
    }

    private static void Hot(int a, int b, int top, float offset, bool always) {
        float w = b - a + 1;
        Transform t = Child(hazards, "Hot floor " + a);
        t.position = new Vector3((a + b + 1) * 0.5f, top, 0f);
        SpriteRenderer[] look = new SpriteRenderer[2];
        for (int i = 0; i < 2; i++) {
            look[i] = Picture(t, art[i == 0 ? "hot_off" : "hot_on"], new Vector2(0f, 0.04f), 4 + i, Color.white, 1f);
            look[i].drawMode = SpriteDrawMode.Tiled;
            look[i].size = new Vector2(w, look[i].sprite.bounds.size.y);
        }
        look[1].sharedMaterial = MireAssets.Unlit;
        int n = Mathf.Max(1, Mathf.RoundToInt(w / 6f));
        var lights = new Object[n];
        for (int i = 0; i < n; i++) lights[i] = Light(t, new Vector2(-w * 0.5f + (i + 0.5f) * w / n, 0.6f), 5.5f, 0f);
        MireAssets.Set(t.gameObject.AddComponent<HotFloor>(), "size", new Vector2(w - 0.4f, 0.5f), "playerLayers", PlayerMask, "offset", offset, "glowing", look[1], "lights", lights);
        if (always) MireAssets.Set(t.GetComponent<HotFloor>(), "coolTime", 0f);
    }

    private static void Eye(string id, float x, float floor) {
        SpriteRenderer sr = Prop("igniter_cold", x, floor + 1.95f, -1);
        // On the Enemy layer because that is what the Light Bolt looks for.
        sr.gameObject.layer = LayerMask.NameToLayer("Enemy");
        sr.name = "Igniter " + id;
        MireAssets.Box(sr.gameObject, new Vector2(0f, -0.3f), new Vector2(2f, 3f), true);
        Light2D hint = Light(sr.transform, Vector2.zero, 3.5f, 0.8f);
        hint.color = new Color(0.75f, 0.68f, 1f);
        MireAssets.Set(sr.gameObject.AddComponent<Igniter>(), "igniterId", id, "sprite", sr, "burning", art["igniter_lit"], "glow", Light(sr.transform, Vector2.zero, 9f, 0f));
    }

    private static void Vent(float x, float floor, float wide, float tall, string igniters, float rest) {
        SpriteRenderer sr = Prop("vent", x, floor + 0.05f, 4);
        sr.transform.localScale = new Vector3((wide + 0.6f) / sr.sprite.bounds.size.x, 1f, 1f);
        Transform t = Child(root, "Steam vent " + x);
        t.position = new Vector3(x, floor, 0f);
        const float speed = 24f;
        ParticleSystem ps = Particles(t, "Steam", new Vector3(x, floor + 0.3f, 0f), new Vector3(wide * 0.75f, 0.1f, 0.1f), new Color(1f, 0.94f, 0.88f, 0.2f), new Color(1f, 0.82f, 0.68f, 0.1f), new Vector2(wide * 0.6f, wide * 1.15f), new Vector2(tall / speed * 0.8f, tall / speed * 1.15f), 95f, 8);
        // Thin and many, so it reads as one breath and not as bubbles.
        ParticleSystem.MainModule main = ps.main;
        main.maxParticles = 220;
        Rise(ps, speed * 0.85f, speed * 1.1f, 1.2f);
        ParticleSystem.TextureSheetAnimationModule puff = ps.textureSheetAnimation;
        puff.enabled = true;
        puff.mode = ParticleSystemAnimationMode.Sprites;
        puff.AddSprite(art["puff"]);
        MireAssets.Set(t.gameObject.AddComponent<SteamVent>(), "igniters", igniters, "size", new Vector2(wide, tall), "playerLayers", PlayerMask, "restTime", rest, "steam", ps);
    }

    private static void Plate(string igniters, int a, int b, int top) {
        SpriteRenderer sr = Prop("plate", (a + b + 1) * 0.5f, top + 0.02f, 2);
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        sr.transform.localScale = new Vector3((b - a + 1f) / 5f, 1f, 1f);
        MireAssets.Box(sr.gameObject, new Vector2(0f, -0.42f), new Vector2(5f, 0.8f), false);
        MireAssets.Set(sr.gameObject.AddComponent<FurnaceGate>(), "igniters", igniters);
    }

    // Strikes once and puts the player back on the bank he came from.
    private static void Slag(string name, int a, int b, int bank, float backLeft, float backRight, int depth) {
        float w = b - a;
        SpriteRenderer sr = Picture(hazards, art["slag"], new Vector2((a + b) * 0.5f, bank - depth + 2f), -1, Color.white, 1f);
        sr.name = "Slag " + name;
        sr.gameObject.layer = LayerMask.NameToLayer("Spike");
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(w, 2f); // One picture tall, or its bright edge repeats further down.
        sr.sharedMaterial = MireAssets.Unlit;
        MireAssets.Box(sr.gameObject, new Vector2(0f, -1.1f), new Vector2(w - 0.3f, 1.6f), true);
        for (float x = 3f; x < w; x += 7f) Light(sr.transform, new Vector2(x - w * 0.5f, 0.8f), 7f, 1f);
        var points = new Object[2];
        for (int i = 0; i < 2; i++) {
            Transform p = Child(sr.transform, i == 0 ? "Back left" : "Back right");
            p.position = new Vector3(i == 0 ? backLeft : backRight, bank + 1.25f, 0f);
            points[i] = p;
        }
        MireAssets.Set(sr.gameObject.AddComponent<Spike>(), "damageAmount", 15, "points", points);
    }

    private static void Cracked(string id, int a, int b, int top) {
        SpriteRenderer sr = Picture(scenery, MireAssets.Scenery["cracked"], new Vector2((a + b + 1) * 0.5f, top), 5, Color.white, 1f);
        sr.name = "Cracked floor " + id;
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        MireAssets.Box(sr.gameObject, new Vector2(0f, -0.8f), new Vector2(5f, 1.6f), false);
        MireAssets.Set(sr.gameObject.AddComponent<CrackedFloor>(), "floorId", id);
    }

    private static void Prize(string id, float x, float floor, string field, string asset) {
        GameObject go = Prefab("Assets/prefabs/Award.prefab", id);
        go.transform.position = new Vector3(x, floor + 2.16f, 0f);
        MireAssets.Set(go.GetComponent<Reward>(), "rewardId", id, field, AssetDatabase.LoadAssetAtPath<Object>(asset));
    }

    private static void Door(string name, Vector2 at, string id, string to, string target, Vector2 offset, Vector2 size) {
        Transform t = Child(root, name);
        t.position = at;
        MireAssets.Set(t.gameObject.AddComponent<SceneEntrance>(), "entranceId", id);
        MireAssets.Set(t.gameObject.AddComponent<SceneTransition>(), "sceneToLoad", to, "targetEntranceId", target);
        MireAssets.Box(t.gameObject, offset, size, true);
    }

    private static GameObject Prefab(string path, string id) {
        var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path), scene);
        go.name = "[Cinder] " + id;
        return go;
    }

    // At the top of the hierarchy on purpose: hits push away from the root's position.
    private static void Enemy(string kind, string id, float x, float y) {
        GameObject go = Prefab($"Assets/prefabs/Cinder/{kind}.prefab", id);
        go.transform.position = new Vector3(x, y + 0.03f, 0f);
        MireAssets.Set(go.GetComponent<PersistentObject>(), "id", id, "persistenceType", (int)PersistenceType.Temporary);
    }

    private static void Money(string id, float x, float floor) {
        GameObject go = Prefab("Assets/prefabs/Builds/MoneyBox.prefab", id);
        var box = go.GetComponent<BoxCollider2D>();
        go.transform.position = new Vector3(x, floor - box.offset.y + box.size.y * 0.5f, 0f);
        MireAssets.Set(go.GetComponent<PersistentObject>(), "id", id);
    }

    private static void Rest(string id, float x, float floor) {
        GameObject go = Prefab("Assets/prefabs/CheckpointRelated/Checkpoint.prefab", id);
        go.transform.position = new Vector3(x, floor + 4.25f, 0f);
        MireAssets.Set(go.GetComponent<CheckPoint>(), "checkpointEntranceId", id);
    }

    // CAMERA

    private static void Cameras() {
        Transform rooms = GameObject.Find("RoomBounds").transform, first = rooms.GetChild(0);
        for (int i = rooms.childCount - 1; i > 0; i--) Object.DestroyImmediate(rooms.GetChild(i).gameObject);
        var list = new (string name, Rect area)[] {
            ("Cold Gate", new Rect(-24, 0, 55, 15.5f)), ("Slag Walk", new Rect(31, -4, 40, 20)), ("First Vent", new Rect(71, 0, 19, 27)), ("The Boiler", new Rect(90, -14, 61, 60)),
            ("Igniter Room", new Rect(18, -20, 22, 15.4f)), ("Grub Tunnels", new Rect(40, -14, 50, 9.4f)), ("Bat Flue", new Rect(151, -18, 50, 26)), ("Hot Flue", new Rect(151, 8.6f, 50, 12.4f)),
            ("Bellows Bridge", new Rect(151, 26, 45, 18)), ("Last Rest", new Rect(196, 30, 21, 8)), ("The Forge", new Rect(217, 30, 49, 19)), ("The Climb", new Rect(266, 30, 12, 57)), ("Spire Foot", new Rect(278, 71, 27, 15.5f)), ("Grave of the Fists", new Rect(-8, -20, 26, 11)), ("Ashfall Lift", new Rect(278, 53, 19, 15.5f)), ("Ember Vault", new Rect(58, 30, 32, 6)), ("Slag Vault", new Rect(106, -26, 14, 11.4f)) };
        for (int i = 0; i < list.Length; i++) {
            Transform t = i == 0 ? first : Object.Instantiate(first.gameObject, rooms).transform;
            t.name = list[i].name;
            Rect r = list[i].area;
            t.position = r.center;
            var b = t.GetComponent<BoxCollider2D>();
            b.offset = Vector2.zero;
            // Held a little apart, so a player in a doorway is in one room and not in two.
            b.size = new Vector2(r.width - 1.1f, r.height);
            MireAssets.Set(t.GetComponent<CameraRoomBounds>(), "trackedYOffset", 3f, "lockX", false, "lockY", false);
        }
        GameObject.Find("Camera/Camera Bounds").GetComponent<PolygonCollider2D>().SetPath(0, new[] { new Vector2(-40, -42), new Vector2(305, -42), new Vector2(312, 90), new Vector2(-40, 90) });
        foreach (string n in new[] { "VCam_Gameplay", "Camera" }) {
            Transform c = GameObject.Find("Camera/" + n).transform;
            c.position = new Vector3(-3f, 4f, c.position.z);
        }
    }

    private static Transform Child(Transform parent, string name) {
        Transform t = new GameObject(name).transform;
        t.SetParent(parent, false);
        return t;
    }
}

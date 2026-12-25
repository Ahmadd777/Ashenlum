using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using static RegionKit;

// Emberfall, the first ten minutes (Docs/REDESIGN.md). He falls, sees the tree he must climb, gives
// for the first time, gives to open a road, and gives to a bird. Under it all a way back to the first room.
public static class EmberBuilder {
    private static readonly Color Ember = new Color(1f, 0.74f, 0.42f);

    [MenuItem("Ashenlum/Emberfall/Import the art")]
    public static void Import() {
        ArtSheetImporter.Import("Assets/Sprites/Emberfall/EmberfallFar.png", "Tools/art/EmberfallFar.json", 40f, 1f, false, true);
        ArtSheetImporter.Import("Assets/Sprites/Emberfall/EmberfallScenery.png", "Tools/art/EmberfallScenery.json", 64f, 1.5f);
    }

    [MenuItem("Ashenlum/Emberfall/Build the scene")]
    public static void Build() {
        Begin("Emberfall", "Assets/Sprites/Emberfall/Emberfall", Ember, new Rect(-70, -60, 300, 140));

        // 1 The Landing, the chimney he fell through, and a nook only seen by looking left.
        Carve(-22, 0, 26, 34); Carve(-3, 35, 5, 62); Fill(19, 0, 26, 4); Carve(-40, 12, -23, 20);
        // 2 The Low Road, 3 the First Hearth.
        Carve(27, 5, 52, 15); Carve(53, 5, 86, 24);
        // 4 The Broken Bough: down, across the thorns, or through the hole to the Under-root.
        Carve(87, -6, 131, 20); Fill(87, -6, 91, 4); Carve(104, -9, 110, -7);
        // 5 The Sleeper, 6 the drop to the old road.
        Carve(132, -6, 163, 10); Carve(164, -6, 188, 9); Carve(176, -28, 183, -7);
        // 7 The Under-root and the climb home.
        Carve(94, -24, 99, -7); Carve(61, -24, 99, -11); Carve(-9, -24, 60, -14); Carve(-22, -24, -10, -1);
        // The way up into the first room is a hole beside the nook, not a missing floor.
        Fill(-22, -1, -20, -1);
        Fill(20, -24, 27, -20); Fill(42, -24, 47, -21);

        Ledge(-9, -5, 5); Ledge(-17, -12, 10);
        Ledge(105, 109, -3); Ledge(118, 123, -1); Ledge(112, 116, 4);
        Ledge(-22, -18, -19); Ledge(-14, -10, -14); Ledge(-22, -17, -9); Ledge(-12, -10, -5);
        Ledge(30, 35, -20);
        Skin("EdgesFrost", new Color(0.36f, 0.27f, 0.26f), new Color(0.008f, 0.005f, 0.008f), 2.6f,
            (new Rect(-70, -10, 300, 90), new Color(0.62f, 0.5f, 0.45f)), (new Rect(-70, -60, 300, 50), new Color(0.55f, 0.42f, 0.4f)));

        var middle = new Vector2(30f, 14f);
        Heaven(new Color(0.15f, 0.085f, 0.095f), middle, new Color(1f, 0.95f, 0.9f));
        // The place the whole game climbs to. It hardly moves, so it is there in every open room.
        Transform tree = Child(Sky, "The tree");
        tree.position = new Vector3(18f, -16f, 0f);
        MireAssets.Set(tree.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(0.9f, 0.8f), "anchor", new Vector2(4f, 9f));
        Picture(tree, Far["tree"], Vector2.zero, -905, new Color(0.5f, 0.27f, 0.21f), 1.5f);
        SpriteRenderer crown = Picture(tree, Far["crown"], new Vector2(0.5f, 33.4f), -904, Color.white, 1.1f);
        crown.sharedMaterial = MireAssets.Unlit;
        Strip("ridge_1", middle, 0.72f, -890, new Color(0.19f, 0.11f, 0.115f), 1.6f, -7f);
        Strip("ridge_2", middle, 0.5f, -870, new Color(0.1f, 0.06f, 0.068f), 1.6f, -13f);
        Frame();

        Transform air = Child(Root, "Air");
        TerrainDresser.Cave(air, new Rect(-3, 0, 30, 35), new Color(0.216f, 0.139f, 0.141f), 1, 0, true);
        TerrainDresser.Cave(air, new Rect(-3, 35, 9, 28), new Color(0.180f, 0.116f, 0.118f), 2, 1, false);
        TerrainDresser.Cave(air, new Rect(-40, 12, 18, 9), new Color(0.158f, 0.099f, 0.106f), 3, 0, false);
        TerrainDresser.Cave(air, new Rect(27, 5, 26, 11), new Color(0.245f, 0.157f, 0.157f), 4, 1, false);
        TerrainDresser.Cave(air, new Rect(53, 5, 34, 20), new Color(0.252f, 0.160f, 0.160f), 5, 2, false);
        TerrainDresser.Cave(air, new Rect(101, -9, 31, 30), new Color(0.216f, 0.139f, 0.141f), 6, 0, true);
        TerrainDresser.Cave(air, new Rect(132, -6, 32, 17), new Color(0.252f, 0.154f, 0.150f), 7, 2, false);
        TerrainDresser.Cave(air, new Rect(164, -28, 25, 38), new Color(0.187f, 0.133f, 0.166f), 8, 1, false);
        TerrainDresser.Cave(air, new Rect(61, -24, 32, 14), new Color(0.238f, 0.136f, 0.141f), 9, 1, false);
        TerrainDresser.Cave(air, new Rect(-9, -24, 70, 11), new Color(0.223f, 0.128f, 0.138f), 10, 0, false);
        TerrainDresser.Cave(air, new Rect(-22, -24, 5, 19), new Color(0.223f, 0.133f, 0.141f), 11, 1, false);
        TerrainDresser.Finish();

        Dress();
        Populate();
        TerrainDresser.Strew(Child(Root, "Stones"), Map, 5, q => q.x > 174f && q.x < 185f, new Color(0.3f, 0.23f, 0.22f));
        Cameras(new Rect(-46, -36, 245, 102),
            ("The Landing", new Rect(-22, 0, 49, 62)), ("The Nook", new Rect(-46, 9, 24, 14)), ("The Low Road", new Rect(27, 4, 26, 13)), ("The First Hearth", new Rect(53, 4, 34, 21)),
            ("The Broken Bough", new Rect(87, -10, 45, 31)), ("The Sleeper", new Rect(132, -7, 32, 18)), ("The Old Road", new Rect(164, -32, 30, 42)),
            ("The Hollow Root", new Rect(61, -28, 39, 18)), ("The Under-root", new Rect(-9, -28, 70, 15)), ("The Climb", new Rect(-22, -28, 13, 28)));
        Hints();
        End(new Vector2(1f, 30f), ("ember_checkpoint", "Emberfall"));
    }

    // What the eye needs and a room does not: light behind him, dark at the edge of the glass, and
    // black shapes in front that slide faster than the ground.
    private static void Frame() {
        Transform t = Child(Root, "Frame");
        SpriteRenderer pool = Picture(t, Far["pool"], Vector2.zero, -19, new Color(0.95f, 0.5f, 0.3f, 0.62f), 2f);
        // Just in front of the back wall, so every spire is a shape against the light.
        pool.transform.localPosition = new Vector3(0f, 0f, -0.2f);
        pool.sharedMaterial = MireAssets.Unlit;
        pool.gameObject.AddComponent<HeroGlow>();
        SpriteRenderer dark = Picture(t, Far["dark"], Vector2.zero, 60, Color.white, 2.9f);
        dark.sharedMaterial = MireAssets.Unlit;
        MireAssets.Set(dark.gameObject.AddComponent<ParallaxLayer>(), "follow", Vector2.one, "anchor", Vector2.zero);
        foreach (var (x, y) in new[] { (15f, 0f), (40f, 5f), (72f, 5f), (120f, -6f), (148f, -6f), (76f, -24f), (30f, -24f) }) Near("mounds", x, y - 1.15f);
        foreach (var (x, y) in new[] { (40f, 16f), (148f, 11f), (76f, -10f), (30f, -13f) }) Near("drape", x, y + 1.5f);

        void Near(string shape, float x, float y) {
            Transform n = Child(t, "Near " + shape);
            n.position = new Vector3(x, y, 0f);
            MireAssets.Set(n.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(-0.16f, 0f), "anchor", new Vector2(x, y));
            Picture(n, Far[shape], Vector2.zero, 50, Color.white, 0.8f).sharedMaterial = MireAssets.Unlit;
        }
    }

    private static void Dress() {
        Prop("shell", 1f, -0.1f, -3, 1.1f).color = new Color(0.62f, 0.5f, 0.46f);
        foreach (Vector3 s in new[] { new Vector3(14, 0, 1), new Vector3(47, 5, 0.8f), new Vector3(82, 5, 0), new Vector3(126, -6, 1), new Vector3(70, -24, 1), new Vector3(8, -24, 0.9f), new Vector3(172, -6, 0.8f) })
            if (s.z > 0f) Prop("stump", s.x, s.y - 0.05f, -4, s.z, s.x % 2f > 0.5f);
        Prop("branch", -18f, -0.1f, -5, 1.3f); Prop("branch", 128f, -6.1f, -5, 1.4f, true); Prop("branch", 55f, 4.9f, -5, 1.1f); Prop("branch", 54f, -24.1f, -5, 1.1f, true);
        foreach (Vector2 s in new[] { new Vector2(9, 0), new Vector2(24, 5), new Vector2(34, 5), new Vector2(66, 5), new Vector2(101, -6), new Vector2(137, -6), new Vector2(-30, 12), new Vector2(76, -24), new Vector2(34, -24), new Vector2(3, -24), new Vector2(-16, -24) }) {
            SpriteRenderer sprout = Prop("sprout", s.x, s.y - 0.04f, 2, 0.9f + s.x % 0.3f);
            Light(sprout.transform, new Vector2(0f, 1.1f), 4.5f, 0.7f);
        }
        foreach (Rect m in new[] { new Rect(-22, 0, 49, 40), new Rect(27, 5, 60, 14), new Rect(87, -6, 45, 26), new Rect(132, -6, 32, 15), new Rect(-20, -24, 118, 12) })
            Motes(m, new Color(1f, 0.92f, 0.84f, 0.75f), new Color(1f, 0.72f, 0.42f, 0.7f), new Vector2(-0.5f, 0.3f), new Vector2(-1.2f, -0.4f));
    }

    private static void Populate() {
        // Down the hole and into the shaft at the top of the old road. Nothing comes back up: the hearths do that.
        Door("DoorToAshfall", new Vector2(168f, -4.75f), "Ember_1", "Start", "Start_0", new Vector2(11.5f, -21f), new Vector2(8f, 3f));
        Rest("ember_checkpoint", 63f, 5f);

        Give("ember_road", "ember", 76f, 5f, 20, "Give light", 0.95f, 4.6f, new Vector2(3f, 3f));
        Roots("ember_road", 85.5f, 5f, 20f);
        Give("ember_bird", "sleeper", 147f, -6f, 20, "Give to the bird", 1.15f, 6f, new Vector2(7f, 4f));
        Roots("ember_bird", 164.5f, -6f, 16.5f);
        // The bird also opens the short way home, so the loop is a thing he earned.
        Roots("ember_bird", -9.5f, -24f, 10.5f);

        Spikes(104, 111, -9, 102.5f, 112.5f, -6f);
        Enemy("Enemies/Scavenger/Scavenger", "ember_kiwi_1", 42f, 6.2f);
        Enemy("Enemies/Scavenger/Scavenger", "ember_kiwi_2", 117f, -4.8f);
        Enemy("Enemies/Pegion/Pegion", "ember_pigeon_1", 121f, 8f);
        Enemy("Enemies/Scavenger/Scavenger", "ember_kiwi_3", 34f, -22.8f);
        Enemy("Enemies/Harpy/Harpy", "ember_harpy_1", 74f, -21f);

        Money("ember_money_1", -36f, 12f); Money("ember_money_2", 65f, -24f); Money("ember_money_3", 121f, -1f);
    }

    // Something cold that takes a little health, and remembers it.
    private static void Give(string id, string picture, float x, float floor, int price, string verb, float scale, float promptUp, Vector2 reach) {
        SpriteRenderer sr = Prop(picture, x, floor - 0.05f, -2, scale);
        Light2D glow = Light(sr.transform, new Vector2(0f, 2f), 10f, 0f);
        var range = sr.gameObject.AddComponent<BoxCollider2D>();
        range.isTrigger = true;
        range.size = reach;
        range.offset = new Vector2(0f, reach.y * 0.5f);
        var prompt = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/UI/InteractPrompt.prefab"), RegionKit.Scene);
        prompt.transform.SetParent(sr.transform, false);
        prompt.transform.localPosition = new Vector3(0f, promptUp, 0f);
        MireAssets.Set(sr.gameObject.AddComponent<HungryLamp>(), "lampId", id, "price", price, "verb", verb, "sprite", sr, "glow", glow, "litIntensity", 0.8f, "dead", new Color(0.5f, 0.52f, 0.6f));
    }

    private static void Roots(string id, float x, float floor, float tall) {
        Transform t = Child(Root, "Roots " + id);
        t.gameObject.layer = LayerMask.NameToLayer("Ground");
        t.position = new Vector3(x, floor, 0f);
        MireAssets.Box(t.gameObject, new Vector2(0f, tall * 0.5f), new Vector2(2f, tall), false);
        SpriteRenderer sr = Prop("roots", x, floor - 0.1f, 5);
        sr.transform.localScale = new Vector3(1f, (tall + 0.4f) / sr.sprite.bounds.size.y, 1f);
        sr.transform.SetParent(t, true);
        MireAssets.Set(t.gameObject.AddComponent<LampSleeper>(), "lampId", id, "givesWay", true, "sink", new Vector2(0f, -4f), "time", 1.1f);
    }

    // The keys are shown where the game now begins, and the old first room gets a way in from above.
    private static void Hints() {
        Scene old = EditorSceneManager.OpenScene("Assets/Scenes/Start.unity", OpenSceneMode.Additive);
        GameObject entrance = null;
        foreach (GameObject go in old.GetRootGameObjects()) {
            if (go.name == "Way from Emberfall") entrance = go;
            if (go.GetComponent<ControlsHint>() == null) continue;
            GameObject copy = Object.Instantiate(go);
            copy.name = "[Region] Controls Hint";
            SceneManager.MoveGameObjectToScene(copy, RegionKit.Scene);
            copy.transform.position = new Vector3(1f, 7f, go.transform.position.z);
        }
        if (entrance == null) {
            entrance = new GameObject("Way from Emberfall");
            SceneManager.MoveGameObjectToScene(entrance, old);
            MireAssets.Set(entrance.AddComponent<SceneEntrance>(), "entranceId", "Start_0");
        }
        // The middle of the old shaft. Two units further right is rock.
        entrance.transform.position = new Vector3(1.6f, 14f, 0f);
        EditorSceneManager.MarkSceneDirty(old);
        EditorSceneManager.SaveScene(old);
        EditorSceneManager.CloseScene(old, true);
    }
}

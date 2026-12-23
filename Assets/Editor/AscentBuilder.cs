using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using static RegionKit;

// Lays out the Last Stair, between the five seals and the King. Every region he crossed is here once
// more, one room each and in the order he met them: he should notice how easy it has become.
public static class AscentBuilder {
    private static readonly Color Gold = new Color(1f, 0.82f, 0.5f), Slagstone = new Color(1.1f, 0.88f, 0.72f), Sunlit = new Color(0.95f, 0.78f, 0.6f);
    private static readonly Dictionary<string, Dictionary<string, Sprite>> sheets = new();

    // Each room is dressed from the sheet of the region it remembers.
    private static void From(string region) {
        if (!sheets.TryGetValue(region, out Dictionary<string, Sprite> sheet))
            sheets[region] = sheet = ArtSheetImporter.Load(region switch {
                "Mire" => "Assets/Sprites/Mire/MireScenery.png",
                "Cinder" => "Assets/Sprites/Cinder/WorksScenery.png",
                _ => $"Assets/Sprites/{region}/{region}Scenery.png",
            });
        Art = sheet;
    }

    [MenuItem("Ashenlum/Last Stair/Build the scene")]
    public static void Build() {
        sheets.Clear();
        Begin("Ascent", "Assets/Sprites/Spires/Spires", Gold, new Rect(-50, -40, 370, 140));

        // 1 The Broken Seal. 2 What Burned: the bog, then the slag.
        Carve(-24, 0, 20, 14); Carve(21, 0, 80, 16); Carve(81, 0, 84, 8);
        Carve(26, -2, 42, -1); Carve(50, -3, 78, -1);
        // 3 What Blew: straight up. The pocket is only for whoever glides back across the top.
        Carve(85, 0, 104, 58); Carve(70, 44, 84, 53);
        // 4 The landing, 5 What Was Dark, 6 What Was There, 7 Before the King.
        Carve(105, 44, 122, 55); Carve(123, 44, 168, 60); Carve(143, 40, 151, 43);
        Carve(169, 44, 214, 62); Carve(175, 37, 205, 43); Carve(215, 44, 218, 50); Carve(219, 44, 264, 66);

        Ledge(57, 61, 3); Ledge(85, 94, 20); Ledge(98, 104, 33); Ledge(85, 91, 38);
        Skin("EdgesAsh", new Color(0.56f, 0.44f, 0.34f), new Color(0.085f, 0.06f, 0.06f),
            (new Rect(21, -6, 64, 23), new Color(1.12f, 0.9f, 0.8f)), (new Rect(85, 0, 20, 59), new Color(0.95f, 1f, 1.1f)), (new Rect(123, 40, 46, 21), new Color(0.8f, 0.78f, 1.05f)), (new Rect(169, 37, 46, 26), new Color(0.92f, 1.05f, 1.1f)), (new Rect(219, 44, 46, 23), new Color(1.2f, 1.08f, 0.88f)));

        var middle = new Vector2(120f, 30f);
        Heaven(new Color(0.83f, 0.56f, 0.24f), middle, new Color(1f, 0.93f, 0.84f));
        Strip("towers_1", middle, 0.84f, -900, new Color(0.66f, 0.42f, 0.21f), 1.7f, 10f);
        Strip("towers_2", middle, 0.66f, -880, new Color(0.46f, 0.29f, 0.18f), 1.7f, 4f);
        Strip("towers_3", middle, 0.44f, -860, new Color(0.27f, 0.17f, 0.14f), 1.7f, -3f);

        Transform air = Child(Root, "Air");
        TerrainDresser.Cave(air, new Rect(-24, 0, 45, 15), new Color(0.44f, 0.32f, 0.25f), 1, 2, false);
        TerrainDresser.Cave(air, new Rect(21, -5, 64, 22), new Color(0.46f, 0.27f, 0.2f), 2, 3, true);
        TerrainDresser.Cave(air, new Rect(85, 0, 20, 59), new Color(0.5f, 0.4f, 0.3f), 3, 3, true);
        TerrainDresser.Cave(air, new Rect(70, 44, 15, 10), new Color(0.4f, 0.32f, 0.27f), 4, 0, false);
        TerrainDresser.Cave(air, new Rect(105, 44, 18, 12), new Color(0.45f, 0.34f, 0.26f), 5, 1, false);
        TerrainDresser.Cave(air, new Rect(123, 40, 46, 21), new Color(0.24f, 0.2f, 0.27f), 6, 2, false);
        TerrainDresser.Cave(air, new Rect(169, 37, 46, 26), new Color(0.4f, 0.38f, 0.37f), 7, 3, true);
        TerrainDresser.Cave(air, new Rect(219, 44, 46, 23), new Color(0.62f, 0.44f, 0.25f), 8, 4, true);
        TerrainDresser.Finish();

        Dress();
        Populate();
        TerrainDresser.Strew(Child(Root, "Stones"), Map, 63, p => p.y < -0.5f || p.y < 43.5f && p.x > 140f, Slagstone);
        Cameras(new Rect(-34, -12, 310, 90),
            ("The Broken Seal", new Rect(-24, 0, 45, 15.5f)), ("What Burned", new Rect(21, -5, 64, 22)), ("What Blew", new Rect(85, 0, 20, 59)), ("The Pocket", new Rect(70, 44, 15, 11)), ("The Landing", new Rect(105, 44, 18, 12)),
            ("What Was Dark", new Rect(123, 40, 46, 21)), ("What Was There", new Rect(169, 37, 50, 26)), ("Before the King", new Rect(219, 44, 46, 23)));
        End(new Vector2(-3f, 1.25f), ("ascent_checkpoint", "The Last Stair"));
    }

    private static void Lamp(float x, float y) => Light(Prop("lamp", x, y - 0.03f, -1).transform, new Vector2(0f, 3.6f), 8f, 1.2f);

    private static void Dress() {
        From("Spires");
        foreach (Vector2 l in new[] { new Vector2(2f, 0f), new Vector2(17f, 0f), new Vector2(46f, 0f), new Vector2(82.5f, 0f), new Vector2(87f, 20f), new Vector2(103f, 33f), new Vector2(86.5f, 38f), new Vector2(108f, 44f), new Vector2(120f, 44f), new Vector2(72f, 44f), new Vector2(222f, 44f), new Vector2(234f, 44f), new Vector2(246f, 44f), new Vector2(172f, 44f), new Vector2(212f, 44f) }) Lamp(l.x, l.y);
        foreach (Vector3 c in new[] { new Vector3(-19f, 0f, 0f), new Vector3(-10f, 0f, 1f), new Vector3(6f, 0f, 1f), new Vector3(14f, 0f, 0f), new Vector3(117f, 44f, 0f), new Vector3(225f, 44f, 1f), new Vector3(231f, 44f, 1f), new Vector3(237f, 44f, 1f), new Vector3(243f, 44f, 1f), new Vector3(249f, 44f, 1f) })
            Prop(c.z > 0f ? "column" : "column_low", c.x, c.y - 0.04f, -6, 1f, c.x % 2f > 1f).color = Sunlit;
        foreach (Vector2 b in new[] { new Vector2(-2f, 15f), new Vector2(10f, 15f), new Vector2(228f, 67f), new Vector2(234f, 67f), new Vector2(240f, 67f), new Vector2(246f, 67f) })
            MireAssets.Set(Prop("banner", b.x, b.y + 0.1f, -5, 1.1f).gameObject.AddComponent<Sway>(), "angle", 4f, "speed", 1.1f);
        Prop("arch", 256f, 43.96f, -9, 1.6f).color = new Color(1f, 0.88f, 0.7f);
        foreach (Vector2 r in new[] { new Vector2(-14f, 0f), new Vector2(23f, 0f), new Vector2(90f, 0f), new Vector2(114f, 44f) }) Prop("rubble", r.x, r.y - 0.05f, -2, 0.9f);
        // The ones who climbed this far and were not let in.
        foreach (float x in new[] { 226f, 232f, 238f, 244f }) Prop("knight", x, 43.96f, -3, 0.62f, x > 235f).color = Sunlit;

        From("Mire");
        foreach (float x in new[] { 22.5f, 24.6f, 43.6f }) Prop("reeds_a", x, -0.05f, -2, 0.9f);
        foreach (float x in new[] { 30f, 38f }) Prop("reeds_b", x, -2.05f, -2, 0.9f);
        From("Cinder");
        Prop("gear", 70f, 9f, -9, 1.1f).color = new Color(0.62f, 0.5f, 0.45f);
        foreach (float x in new[] { 45.5f, 80.2f }) Prop("heap_a", x, -0.05f, -3, 0.8f);
        From("DimArchive");
        foreach (float x in new[] { 126f, 134f, 156f, 164f }) Prop(x % 4f < 1f ? "shelf_broken" : "shelf", x, 43.96f, -7);
        foreach (Vector2 b in new[] { new Vector2(130f, 44f), new Vector2(141f, 44f), new Vector2(160f, 44f) }) Prop("books", b.x, b.y - 0.04f, -2);
        From("MirrorLake");
        foreach (float x in new[] { 170.5f, 209f }) Prop("sword", x, 43.92f, -4, 0.8f);
        Prop("reeds", 211f, 43.95f, -2, 0.95f);
        SpriteRenderer glass = Prop("mirror", 207f, 43.95f, -8, 0.9f);
        glass.color = new Color(0.95f, 0.88f, 0.78f);
        Light(glass.transform, new Vector2(0f, 3.4f), 7f, 0.6f);

        foreach (Rect m in new[] { new Rect(-22, 0, 42, 14), new Rect(22, 0, 62, 15), new Rect(86, 2, 18, 55), new Rect(170, 44, 44, 17), new Rect(220, 44, 44, 21) })
            Motes(m, new Color(1f, 0.88f, 0.6f, 0.7f), new Color(1f, 0.7f, 0.35f, 0.4f), new Vector2(-0.2f, 0.8f), new Vector2(0.2f, 0.9f));
    }

    private static void Populate() {
        From("Spires");
        Door("DoorToHollow", new Vector2(-6f, 1.25f), "Ascent_1", "Right", "Right_2", new Vector2(-12f, 1.5f), new Vector2(2f, 6f));
        Door("DoorToKing", new Vector2(252f, 45.25f), "Ascent_2", "Finish", "Finish_1", new Vector2(10f, 1.5f), new Vector2(2f, 7f));
        Rest("ascent_checkpoint", 113f, 44f);

        // The Mire and the Works.
        From("Mire");
        Pool("bog", "Bog", 26, 43, -0.95f, 2, 8, new Color(1f, 1f, 1f, 0.6f), "Water").gameObject.AddComponent<PoisonWater>();
        From("Cinder");
        Pool("slag", "Slag", 50, 79, -1f, 2, -1, Color.white, "Spike", 48f, 80.5f);
        Hot(57, 61, 3);
        From("Spires");
        Loose(68, 72, 4);
        Enemy("Cinder/Spark Bat", "ascent_bat_1", 64f, 11f);

        // The Spires.
        Lift(98.5f, 0f, 3.4f, 26f); Lift(88.5f, 38f, 4f, 15f);
        Loose(101, 104, 25); Loose(89, 93, 28);
        Gust(new Rect(85, 25, 20, 8), 110f, 0f);
        Money("ascent_money_1", 73f, 44f); Money("ascent_money_2", 76f, 44f);

        // The Archive.
        From("DimArchive");
        Oil(125f, 44f, true, true, 8f);
        foreach (float x in new[] { 133f, 141f, 154f, 163f }) Oil(x, 44f);
        var hunger = new SerializedObject(Child(Root, "Hungry dark").gameObject.AddComponent<HungryDark>());
        SerializedProperty dark = hunger.FindProperty("rooms");
        dark.arraySize = 1;
        dark.GetArrayElementAtIndex(0).rectValue = new Rect(127, 40, 42, 21);
        hunger.ApplyModifiedPropertiesWithoutUndo();
        Spikes(143, 152, 40, 141f, 153.5f, 44f);
        Enemy("DimArchive/Ink Wraith", "ascent_wraith_1", 137f, 44f); Enemy("DimArchive/Archivist", "ascent_heron_1", 160f, 44f);

        // The Lake.
        From("MirrorLake");
        Spikes(175, 206, 37, 173f, 207.5f, 44f);
        MirrorStep(180, 183, 45); MirrorStep(188, 191, 47); MirrorStep(196, 199, 45);
        Enemy("MirrorLake/Glass Crane", "ascent_crane_1", 210f, 44f);
    }

    // A sheet of something he should not stand in. Given two banks it throws him back to one.
    private static SpriteRenderer Pool(string picture, string name, int a, int b, float surface, int depth, int order, Color color, string layer, float backLeft = 0f, float backRight = 0f) {
        float w = b - a;
        SpriteRenderer sr = Picture(Hazards, Art[picture], new Vector2((a + b) * 0.5f, surface), order, color, 1f);
        sr.name = name;
        sr.gameObject.layer = LayerMask.NameToLayer(layer);
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(w, 2f);
        for (float x = 3f; x < w; x += 7f) Light(sr.transform, new Vector2(x - w * 0.5f, 0.8f), 6f, 0.9f);
        MireAssets.Box(sr.gameObject, new Vector2(0f, -1.1f), new Vector2(w - 0.3f, 1.6f), true);
        if (backRight == 0f) return sr;
        sr.sharedMaterial = MireAssets.Unlit;
        var points = new Object[2];
        for (int i = 0; i < 2; i++) {
            points[i] = Child(sr.transform, i == 0 ? "Back left" : "Back right");
            ((Transform)points[i]).position = new Vector3(i == 0 ? backLeft : backRight, 1.25f, 0f);
        }
        MireAssets.Set(sr.gameObject.AddComponent<Spike>(), "damageAmount", 15, "points", points);
        return sr;
    }

    private static void Hot(int a, int b, int top) {
        float w = b - a + 1;
        Transform t = Child(Hazards, "Hot floor");
        t.position = new Vector3((a + b + 1) * 0.5f, top, 0f);
        var look = new SpriteRenderer[2];
        for (int i = 0; i < 2; i++) {
            look[i] = Picture(t, Art[i == 0 ? "hot_off" : "hot_on"], new Vector2(0f, 0.04f), 5 + i, Color.white, 1f);
            look[i].drawMode = SpriteDrawMode.Tiled;
            look[i].size = new Vector2(w, look[i].sprite.bounds.size.y);
        }
        look[1].sharedMaterial = MireAssets.Unlit;
        MireAssets.Set(t.gameObject.AddComponent<HotFloor>(), "size", new Vector2(w - 0.4f, 0.5f), "playerLayers", PlayerMask, "offset", 0f, "glowing", look[1], "lights", new Object[] { Light(t, new Vector2(0f, 0.6f), 5.5f, 0f) });
    }

    private static void Loose(int a, int b, int top) => SpiresBuilder.Loose(a, b, top);
    private static void Gust(Rect r, float push, float offset) => SpiresBuilder.Gust(r, push, offset);
    private static void Lift(float x, float floor, float wide, float tall) => SpiresBuilder.Lift(x, floor, wide, tall, 0f);
}

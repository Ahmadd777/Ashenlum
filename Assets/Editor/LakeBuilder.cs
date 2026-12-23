using UnityEditor;
using UnityEngine;
using static RegionKit;

// Lays out the Mirror Lake. The rule of the place is trust: the way across is only there in the
// Lantern's light, and the Lantern reaches furthest when he is nearest to death.
public static class LakeBuilder {
    private static readonly Color Silver = new Color(0.8f, 0.97f, 0.98f);

    [MenuItem("Ashenlum/Mirror Lake/2 Build the scene")]
    public static void Build() {
        Begin("MirrorLake", "Assets/Sprites/MirrorLake/MirrorLake", Silver, new Rect(-50, -40, 400, 120));

        // 1 The Shore, 2 the Still Water, 3 an island to rest on.
        Carve(-24, 0, 16, 15); Carve(17, -7, 80, 24); Fill(44, -7, 52, -1); Carve(81, 0, 98, 14);
        // 4 The Drowned Fleet, and a hold in its roof that only the Lantern reaches.
        Carve(99, 0, 150, 22); Carve(117, 23, 122, 31); Carve(123, 27, 141, 34);
        // 5 The Glass Stair, 6 the high rest, 7 the Mirror, 8 the balcony.
        Carve(151, 0, 173, 44); Carve(174, 32, 193, 42); Carve(194, 32, 199, 37); Carve(200, 32, 241, 49); Carve(242, 32, 247, 37); Carve(248, 32, 262, 46);
        // 9 The Leap home: across to the Hollow, down to the Mire.
        Carve(263, 0, 284, 46); Carve(285, 32, 310, 46); Carve(285, 0, 310, 14);

        Ledge(108, 113, 5); Ledge(131, 137, 5); Ledge(141, 146, 10); Ledge(151, 156, 5); Ledge(166, 173, 10); Ledge(166, 173, 27);
        Skin("EdgesSilver", new Color(0.55f, 0.68f, 0.74f), new Color(0.045f, 0.075f, 0.1f),
            (new Rect(-24, 0, 41, 16), new Color(0.95f, 0.95f, 1.15f)), (new Rect(81, 0, 18, 15), new Color(1.15f, 1.1f, 1f)), (new Rect(123, 27, 19, 8), new Color(0.9f, 1.15f, 1.2f)), (new Rect(200, 32, 42, 18), new Color(1.15f, 1.15f, 1.15f)), (new Rect(285, 0, 26, 15), new Color(0.8f, 0.85f, 1.2f)), (new Rect(285, 32, 26, 15), new Color(0.85f, 1.1f, 0.85f)));

        var middle = new Vector2(130f, 18f);
        Heaven(new Color(0.4f, 0.54f, 0.6f), middle, new Color(0.88f, 0.96f, 1f));
        Strip("shore_1", middle, 0.84f, -900, new Color(0.33f, 0.45f, 0.51f), 1.7f, 6f);
        Strip("shore_2", middle, 0.66f, -880, new Color(0.25f, 0.35f, 0.41f), 1.7f, 0f);
        Strip("shore_3", middle, 0.44f, -860, new Color(0.16f, 0.24f, 0.29f), 1.6f, -6f);

        Transform air = Child(Root, "Air");
        TerrainDresser.Cave(air, new Rect(-24, 0, 41, 16), new Color(0.29f, 0.33f, 0.43f), 1, 2, false);
        TerrainDresser.Cave(air, new Rect(17, -7, 64, 32), new Color(0.32f, 0.44f, 0.5f), 2, 4, true);
        TerrainDresser.Cave(air, new Rect(81, 0, 18, 15), new Color(0.32f, 0.38f, 0.42f), 3, 1, false);
        TerrainDresser.Cave(air, new Rect(99, 0, 52, 23), new Color(0.31f, 0.42f, 0.48f), 4, 3, true);
        TerrainDresser.Cave(air, new Rect(117, 23, 25, 12), new Color(0.24f, 0.37f, 0.44f), 5, 0, false);
        TerrainDresser.Cave(air, new Rect(151, 0, 23, 45), new Color(0.26f, 0.38f, 0.45f), 6, 2, false);
        TerrainDresser.Cave(air, new Rect(174, 32, 20, 11), new Color(0.32f, 0.38f, 0.42f), 7, 1, false);
        TerrainDresser.Cave(air, new Rect(200, 32, 42, 18), new Color(0.36f, 0.47f, 0.53f), 8, 4, true);
        TerrainDresser.Cave(air, new Rect(248, 0, 37, 47), new Color(0.3f, 0.41f, 0.47f), 9, 3, true);
        TerrainDresser.Cave(air, new Rect(285, 32, 26, 15), new Color(0.26f, 0.38f, 0.3f), 10, 2, false);
        TerrainDresser.Cave(air, new Rect(285, 0, 26, 15), new Color(0.2f, 0.28f, 0.42f), 11, 1, false);
        TerrainDresser.Finish();

        Dress();
        Populate();
        TerrainDresser.Strew(Child(Root, "Stones"), Map, 47, p => p.y < -1f, new Color(0.8f, 1f, 1.08f));
        Cameras(new Rect(-34, -14, 356, 78),
            ("The Shore", new Rect(-24, 0, 41, 16)), ("The Still Water", new Rect(17, -7, 64, 32)), ("The Island", new Rect(81, 0, 18, 15)), ("The Drowned Fleet", new Rect(99, 0, 52, 23)), ("The Hold", new Rect(117, 23, 25, 12)),
            ("The Glass Stair", new Rect(151, 0, 23, 45)), ("Before the Mirror", new Rect(174, 32, 20, 11.5f)), ("The Mirror", new Rect(194, 32, 54, 18)), ("The Balcony", new Rect(248, 0, 37, 47)), ("Hollow Door", new Rect(285, 32, 26, 15)), ("Mire Door", new Rect(285, 0, 26, 15)));
        End(new Vector2(-3f, 1.25f), ("lake_checkpoint", "Mirror Lake"), ("lake_mirror_checkpoint", "Before the Mirror"));
    }

    private static void Lamp(float x, float y) => Light(Prop("lamp", x, y - 0.03f, -1).transform, new Vector2(0.6f, 4f), 8f, 1.1f);

    private static void Dress() {
        foreach (Vector2 l in new[] { new Vector2(1f, 0f), new Vector2(14f, 0f), new Vector2(48f, 0f), new Vector2(83f, 0f), new Vector2(97f, 0f), new Vector2(120f, 0f), new Vector2(148f, 0f), new Vector2(153f, 5f), new Vector2(171f, 27f), new Vector2(177f, 32f), new Vector2(192f, 32f), new Vector2(251f, 32f), new Vector2(289f, 32f), new Vector2(289f, 0f), new Vector2(273f, 0f), new Vector2(126f, 27f) }) Lamp(l.x, l.y);
        foreach (Vector3 c in new[] { new Vector3(-18f, 0f, 1f), new Vector3(8f, 0f, 0f), new Vector3(86f, 0f, 1f), new Vector3(103f, 0f, 1f), new Vector3(128f, 0f, 0f), new Vector3(170f, 0f, 1f), new Vector3(180f, 32f, 0f), new Vector3(202.5f, 32f, 1f), new Vector3(239.5f, 32f, 1f), new Vector3(259f, 32f, 0f), new Vector3(297f, 32f, 1f), new Vector3(301f, 0f, 1f), new Vector3(268f, 0f, 0f) })
            Prop(c.z > 0f ? "column" : "column_low", c.x, c.y - 0.04f, -6, 1f, c.x % 2f > 1f);
        // Everybody who crossed before him, and the thing they came to look into.
        foreach (Vector2 k in new[] { new Vector2(-12f, 0f), new Vector2(11f, 0f), new Vector2(51f, 0f), new Vector2(114f, 0f), new Vector2(188f, 32f), new Vector2(138f, 27f) }) Prop("knight", k.x, k.y - 0.04f, -3, 0.85f, k.x % 2f > 0.5f);
        foreach (Vector2 s in new[] { new Vector2(-8f, 0f), new Vector2(-6.4f, 0f), new Vector2(5f, 0f), new Vector2(46f, 0f), new Vector2(89f, 0f), new Vector2(111f, 0f), new Vector2(125f, 0f), new Vector2(144f, 0f), new Vector2(162f, 0f), new Vector2(207f, 32f), new Vector2(214f, 32f), new Vector2(228f, 32f), new Vector2(235f, 32f), new Vector2(255f, 32f), new Vector2(294f, 0f) }) Prop("sword", s.x, s.y - 0.08f, -4, 0.8f, s.x % 2f > 0.5f);
        foreach (Vector3 b in new[] { new Vector3(118f, 0f, 1f), new Vector3(139f, 0f, 1.2f), new Vector3(-15f, 0f, 0.9f), new Vector3(279f, 0f, 1f) }) Prop("boat", b.x, b.y - 0.1f, -5, b.z, b.x % 2f > 0.5f);
        foreach (Vector2 r in new[] { new Vector2(-21f, 0f), new Vector2(-1f, 0f), new Vector2(13f, 0f), new Vector2(44.6f, 0f), new Vector2(94f, 0f), new Vector2(101f, 0f), new Vector2(123f, 0f), new Vector2(134f, 0f), new Vector2(147f, 0f), new Vector2(158f, 0f), new Vector2(276f, 0f), new Vector2(299f, 0f), new Vector2(302f, 32f), new Vector2(130f, 27f) }) Prop("reeds", r.x, r.y - 0.05f, -2, 0.95f, r.x % 2f > 0.5f);
        foreach (Vector3 a in new[] { new Vector3(90f, 0f, 0.85f), new Vector3(298f, 32f, 0.9f), new Vector3(298f, 0f, 0.9f) }) Prop("arch", a.x, a.y - 0.04f, -9, a.z).color = new Color(0.8f, 0.88f, 0.95f);
        foreach (Vector3 m in new[] { new Vector3(221f, 32f, 2f), new Vector3(184f, 32f, 0.8f), new Vector3(134f, 27f, 0.7f), new Vector3(3f, 0f, 1f) }) {
            SpriteRenderer sr = Prop("mirror", m.x, m.y - 0.05f, -8, m.z);
            sr.color = new Color(0.82f, 0.9f, 0.96f);
            Light(sr.transform, new Vector2(0f, 3.4f), 7f, 0.6f);
        }
        // Water: a sheet of it over the glass, and lines that move on it.
        foreach (Rect w in new[] { new Rect(17, -7, 27, 4.6f), new Rect(53, -7, 28, 4.6f) }) {
            SpriteRenderer sr = Picture(Scenery, MireAssets.Square, w.center, 6, new Color(0.5f, 0.75f, 0.82f, 0.38f), 1f);
            sr.name = "Water";
            sr.transform.localScale = new Vector3(w.width, w.height, 1f);
            for (float x = w.xMin + 3f; x < w.xMax - 2f; x += 5.5f) {
                SpriteRenderer line = Prop("ripple", x, w.yMax - 0.15f - x % 3f * 0.5f, 7, 1.1f);
                MireAssets.Set(line.gameObject.AddComponent<Sway>(), "angle", 1.2f, "speed", 0.9f);
            }
        }
        foreach (Rect m in new[] { new Rect(-22, 0, 38, 15), new Rect(17, -3, 63, 26), new Rect(99, 0, 51, 21), new Rect(151, 0, 22, 44), new Rect(200, 32, 41, 17), new Rect(263, 0, 21, 45) })
            Motes(m, new Color(0.9f, 1f, 1f, 0.7f), new Color(0.7f, 0.95f, 1f, 0.4f), new Vector2(-0.2f, 0.5f), new Vector2(0.1f, 0.6f));
    }

    private static void Populate() {
        Door("DoorToArchive", new Vector2(-6f, 1.25f), "Lake_1", "DimArchive", "Archive_2", new Vector2(-12f, 1.5f), new Vector2(2f, 6f));
        Door("DoorToHollow", new Vector2(297f, 33.25f), "Lake_2", "Right", "Right_5", new Vector2(11f, 1.5f), new Vector2(2f, 6f));
        Door("DoorToMire", new Vector2(297f, 1.25f), "Lake_3", "Mire", "Mire_4", new Vector2(11f, 1.5f), new Vector2(2f, 6f));
        Rest("lake_checkpoint", 91f, 0f); Rest("lake_mirror_checkpoint", 185f, 32f);

        Spikes(17, 44, -7, 15f, 46f, 0f); Spikes(53, 81, -7, 51f, 83f, 0f);
        MirrorStep(22, 25, 1); MirrorStep(30, 33, 3); MirrorStep(37, 40, 1);
        MirrorStep(57, 60, 2); MirrorStep(64, 67, 5); MirrorStep(71, 74, 3);
        // Up to the hold, up the stair, and over the drop.
        MirrorStep(124, 127, 10); MirrorStep(117, 120, 15); MirrorStep(123, 126, 20); MirrorStep(118, 121, 25);
        MirrorStep(158, 161, 14); MirrorStep(152, 155, 19); MirrorStep(159, 162, 23); MirrorStep(158, 161, 31);
        MirrorStep(266, 269, 33); MirrorStep(273, 276, 34); MirrorStep(279, 282, 33);
        // And back up from the Mire's side.
        MirrorStep(264, 267, 5); MirrorStep(272, 275, 10); MirrorStep(265, 268, 15); MirrorStep(273, 276, 20); MirrorStep(265, 268, 24); MirrorStep(272, 275, 28);

        Enemy("MirrorLake/Glass Crane", "lake_crane_1", 7f, 0f); Enemy("MirrorLake/Glass Crane", "lake_crane_2", 48.5f, 0f); Enemy("MirrorLake/Glass Crane", "lake_crane_3", 128f, 0f); Enemy("MirrorLake/Glass Crane", "lake_crane_4", 280f, 0f);
        Enemy("MirrorLake/Drowned Knight", "lake_knight_1", 112f, 0f); Enemy("MirrorLake/Drowned Knight", "lake_knight_2", 142f, 0f); Enemy("MirrorLake/Drowned Knight", "lake_knight_3", 163f, 0f);

        Money("lake_money_1", -22f, 0f); Money("lake_money_2", 134f, 5f); Money("lake_money_3", 129f, 27f); Money("lake_money_4", 168.5f, 10f); Money("lake_money_5", 172f, 0f); Money("lake_money_6", 264.5f, 0f);
        Prize("lake_hold_slot", 134f, 27f, "good", "Assets/Data/Talismen/Talisman Slot.asset");

        Arena("MirrorKnight", "Assets/prefabs/MirrorLake/Mirror Knight.prefab", "BossMirror", 200f, 242f, 32f, 17f, 228f, "gate", 6, "Assets/Data/Talismen/MaxHealth+25.asset", "Assets/Data/Strengths/StrengthUpgrade.asset");
    }
}

using UnityEditor;
using UnityEngine;
using static RegionKit;

// Lays out the Shattered Spires from Docs/regions/Spires.md. The rule of the place is the wind: it
// pushes sideways in breaths, it lifts in columns, and it pushes a dying player less.
public static class SpiresBuilder {
    private static readonly Color Cyan = new Color(0.56f, 0.91f, 1f);

    [MenuItem("Ashenlum/Shattered Spires/2 Build the scene")]
    public static void Build() {
        Begin("Spires", "Assets/Sprites/Spires/Spires", Cyan, new Rect(-50, -40, 440, 160));

        // 1 The Foot, 2 the Broken Stair, 3 the first rest.
        Carve(-24, 0, 10, 14); Carve(11, 0, 56, 34); Carve(40, -5, 53, -1); Carve(57, 22, 75, 32);
        // 4 The Gale Bridge and the pillars left of it. 5 The Court of Statues.
        Carve(76, 13, 150, 40); Fill(88, 13, 94, 21); Fill(107, 13, 115, 23); Fill(130, 13, 138, 21); Fill(147, 13, 150, 21);
        Carve(151, 22, 190, 35);
        // The vault over the bridge: a breath of air goes up to it, if he looks up.
        Carve(109, 41, 113, 52); Carve(114, 45, 130, 52);
        // 6 The Lungs: a shaft of rising air. 7 The high rest.
        Carve(191, 22, 205, 73); Carve(206, 64, 228, 74);
        // 8 The Nest. 9 The Leap: only wings cross it, and falling is the way home.
        Carve(229, 64, 234, 69); Carve(235, 64, 277, 82); Carve(278, 64, 284, 69);
        Carve(285, 64, 297, 80); Carve(298, 34, 321, 80); Carve(322, 60, 346, 75); Carve(322, 34, 346, 49);

        Ledge(17, 21, 5); Ledge(27, 32, 10); Ledge(37, 41, 14); Ledge(46, 51, 18); Ledge(22, 26, 16); Ledge(13, 17, 21);
        Ledge(217, 221, 69); Ledge(191, 196, 44); Ledge(200, 205, 60);
        Skin("EdgesFrost", new Color(0.62f, 0.72f, 0.8f), new Color(0.06f, 0.085f, 0.13f),
            (new Rect(-24, 0, 35, 15), new Color(1.05f, 0.92f, 0.9f)), (new Rect(151, 22, 40, 14), new Color(1.1f, 1.1f, 1.05f)), (new Rect(235, 64, 43, 19), new Color(1.12f, 0.98f, 0.95f)), (new Rect(114, 45, 17, 8), new Color(0.8f, 1.1f, 1.25f)));

        var middle = new Vector2(150f, 35f);
        Heaven(new Color(0.42f, 0.56f, 0.68f), middle, new Color(0.92f, 0.97f, 1f));
        Strip("towers_1", middle, 0.84f, -900, new Color(0.35f, 0.47f, 0.58f), 1.7f, 10f);
        Strip("towers_2", middle, 0.66f, -880, new Color(0.26f, 0.36f, 0.46f), 1.7f, 4f);
        Strip("towers_3", middle, 0.44f, -860, new Color(0.17f, 0.245f, 0.33f), 1.7f, -3f);

        Transform air = Child(Root, "Air");
        TerrainDresser.Cave(air, new Rect(-24, 0, 35, 15), new Color(0.36f, 0.4f, 0.48f), 1, 2, false);
        TerrainDresser.Cave(air, new Rect(11, 0, 46, 35), new Color(0.34f, 0.44f, 0.54f), 2, 3, true);
        TerrainDresser.Cave(air, new Rect(57, 22, 19, 11), new Color(0.33f, 0.42f, 0.52f), 3, 1, false);
        TerrainDresser.Cave(air, new Rect(76, 13, 75, 28), new Color(0.36f, 0.47f, 0.57f), 4, 3, true);
        TerrainDresser.Cave(air, new Rect(151, 22, 40, 14), new Color(0.4f, 0.45f, 0.52f), 5, 3, false);
        TerrainDresser.Cave(air, new Rect(191, 22, 15, 52), new Color(0.3f, 0.43f, 0.53f), 6, 2, false);
        TerrainDresser.Cave(air, new Rect(206, 64, 23, 11), new Color(0.35f, 0.42f, 0.52f), 7, 1, false);
        TerrainDresser.Cave(air, new Rect(235, 64, 43, 19), new Color(0.4f, 0.46f, 0.56f), 8, 3, true);
        TerrainDresser.Cave(air, new Rect(285, 34, 37, 47), new Color(0.35f, 0.47f, 0.58f), 9, 3, true);
        TerrainDresser.Cave(air, new Rect(322, 60, 25, 16), new Color(0.24f, 0.29f, 0.42f), 10, 1, false);
        TerrainDresser.Cave(air, new Rect(322, 34, 25, 16), new Color(0.3f, 0.42f, 0.36f), 11, 2, false);
        TerrainDresser.Cave(air, new Rect(109, 41, 22, 12), new Color(0.28f, 0.42f, 0.52f), 12, 0, false);
        TerrainDresser.Finish();

        Dress();
        Populate();
        TerrainDresser.Strew(Child(Root, "Stones"), Map, 21, p => p.y < 14.5f && p.x > 38f && p.x < 150f, new Color(0.95f, 1.05f, 1.15f));
        Cameras(new Rect(-34, -12, 390, 104),
            ("The Foot", new Rect(-24, 0, 35, 15.5f)), ("The Broken Stair", new Rect(11, -5, 46, 40)), ("Wind Rest", new Rect(57, 22, 19, 11.5f)), ("The Gale Bridge", new Rect(76, 13, 75, 28)),
            ("Court of Statues", new Rect(151, 22, 40, 14.5f)), ("The Lungs", new Rect(191, 22, 15, 52)), ("High Rest", new Rect(206, 64, 23, 11.5f)), ("The Nest", new Rect(229, 64, 56, 19)),
            ("The Leap", new Rect(285, 34, 37, 47)), ("Archive Door", new Rect(322, 60, 25, 16)), ("Hollow Door", new Rect(322, 34, 25, 16)), ("Sky Vault", new Rect(109, 41, 22, 12)));
        End(new Vector2(-3f, 1.25f), ("spires_checkpoint", "Shattered Spires"), ("spires_high_checkpoint", "Under the Nest"));
    }

    private static void Lamp(float x, float y) => Light(Prop("lamp", x, y - 0.03f, -1).transform, new Vector2(0f, 3.6f), 8f, 1.2f);

    private static void Dress() {
        foreach (Vector2 l in new[] { new Vector2(2, 0), new Vector2(60, 22), new Vector2(72, 22), new Vector2(91, 22), new Vector2(111.5f, 24), new Vector2(134, 22), new Vector2(149, 22), new Vector2(193, 44), new Vector2(209, 64), new Vector2(225, 64), new Vector2(281, 64), new Vector2(290, 64), new Vector2(327, 60), new Vector2(327, 34), new Vector2(118, 45) }) Lamp(l.x, l.y);
        foreach (Vector3 c in new[] { new Vector3(-9, 0, 1), new Vector3(7, 0, 0), new Vector3(14, 0, 1), new Vector3(33, 0, 0), new Vector3(63.5f, 22, 0), new Vector3(154, 22, 1), new Vector3(170.5f, 22, 1), new Vector3(236.5f, 64, 1), new Vector3(275.5f, 64, 1), new Vector3(287, 64, 0), new Vector3(306, 34, 0), new Vector3(336, 34, 1), new Vector3(337, 60, 0) })
            Prop(c.z > 0f ? "column" : "column_low", c.x, c.y - 0.04f, -6, 1f, c.x % 2f > 1f);
        // Real statues among the ones that wait. He should not be sure.
        foreach (Vector2 k in new[] { new Vector2(159, 22), new Vector2(176, 22), new Vector2(183, 22), new Vector2(24, 0), new Vector2(217.5f, 64) }) Prop("knight", k.x, k.y - 0.04f, -3, 0.62f, k.x > 170f);
        foreach (Vector2 a in new[] { new Vector2(66.5f, 22), new Vector2(256, 64), new Vector2(334, 60) }) Prop("arch", a.x, a.y - 0.04f, -9, a.x > 200f && a.x < 300f ? 1.5f : 0.95f).color = new Color(0.8f, 0.85f, 0.95f);
        foreach (Vector2 v in new[] { new Vector2(37, 0), new Vector2(136, 22), new Vector2(295, 64), new Vector2(19.5f, 5) }) Prop("vane", v.x, v.y - 0.04f, -5);
        foreach (Vector3 b in new[] { new Vector3(-14, 15, 1), new Vector3(66.5f, 33, 1), new Vector3(163, 36, 1.2f), new Vector3(180, 36, 1.2f), new Vector3(212, 75, 1), new Vector3(222, 75, 1), new Vector3(332, 50, 1), new Vector3(341, 50, 1) }) {
            SpriteRenderer sr = Prop("banner", b.x, b.y + 0.1f, -5, b.z);
            MireAssets.Set(sr.gameObject.AddComponent<Sway>(), "angle", 5f, "speed", 1.3f);
        }
        foreach (Vector2 n in new[] { new Vector2(243, 64), new Vector2(269.5f, 64), new Vector2(204, 60) }) Prop("nest", n.x, n.y - 0.05f, -2, 0.8f, n.x > 250f);
        foreach (Vector2 r in new[] { new Vector2(-18, 0), new Vector2(29, 0), new Vector2(166, 22), new Vector2(303, 34), new Vector2(316, 34) }) Prop("rubble", r.x, r.y - 0.05f, -2, 0.9f);
        foreach (Rect m in new[] { new Rect(-20, 0, 30, 14), new Rect(11, 0, 45, 34), new Rect(76, 14, 74, 26), new Rect(151, 22, 39, 13), new Rect(235, 64, 42, 18), new Rect(285, 34, 36, 45) })
            Motes(m, new Color(0.85f, 0.95f, 1f, 0.7f), new Color(1f, 1f, 1f, 0.35f), new Vector2(1f, 3f), new Vector2(-0.8f, 0.4f));
    }

    private static void Populate() {
        Door("DoorToCinder", new Vector2(-6f, 1.25f), "Spires_1", "CinderWorks", "Cinder_3", new Vector2(-12f, 1.5f), new Vector2(2f, 6f));
        Door("DoorToArchive", new Vector2(334f, 61.25f), "Spires_2", "DimArchive", "Archive_1", new Vector2(10f, 1.5f), new Vector2(2f, 7f));
        Door("DoorToHollow", new Vector2(334f, 35.25f), "Spires_3", "Right", "Right_4", new Vector2(10f, 1.5f), new Vector2(2f, 7f));
        Rest("spires_checkpoint", 66f, 22f); Rest("spires_high_checkpoint", 213f, 64f);

        Spikes(40, 54, -5, 38.5f, 55.5f, 0f);
        Spikes(76, 88, 13, 74f, 90.5f, 22f); Spikes(95, 107, 13, 92f, 109.5f, 22f); Spikes(116, 130, 13, 113f, 132.5f, 22f); Spikes(139, 147, 13, 136f, 148.5f, 22f);
        Loose(80, 84, 22); Loose(98, 102, 23); Loose(119, 122, 25); Loose(125, 128, 23); Loose(141, 144, 23); Loose(300, 303, 57);

        // First along the ground, where being pushed costs nothing. Then over the drop.
        Gust(new Rect(24, 0, 16, 8), 150f, 0f); Gust(new Rect(94, 21, 14, 14), 150f, 0.5f); Gust(new Rect(115, 22, 16, 14), -150f, 2f); Gust(new Rect(285, 58, 36, 20), -110f, 1f);
        Lift(200.5f, 22f, 4f, 25f, 0f); Lift(193.7f, 44f, 3.5f, 22f, 0f); Lift(111f, 24f, 3f, 24f, 2f); Lift(309f, 34f, 5f, 27f, 0f);

        Enemy("Spires/Gale Kite", "spires_kite_1", 40f, 24f); Enemy("Spires/Gale Kite", "spires_kite_2", 101f, 34f); Enemy("Spires/Gale Kite", "spires_kite_3", 126f, 35f);
        Enemy("Spires/Gale Kite", "spires_kite_4", 168f, 33f); Enemy("Spires/Gale Kite", "spires_kite_5", 312f, 72f);
        Enemy("Spires/Stone Sentinel", "spires_sentinel_1", 166f, 22f); Enemy("Spires/Stone Sentinel", "spires_sentinel_2", 185f, 22f);

        Money("spires_money_1", 50f, -5f); Money("spires_money_2", 15.5f, 21f); Money("spires_money_3", 128f, 45f); Money("spires_money_4", 204f, 22f); Money("spires_money_5", 301f, 34f); Money("spires_money_6", 219.5f, 69f);
        Prize("spires_vault_health", 124f, 45f, "good", "Assets/Data/Talismen/MaxHealth+25.asset");

        Arena("HarpyMatriarch", "Assets/prefabs/Spires/Harpy Matriarch.prefab", "BossMatriarch", 235f, 278f, 64f, 18f, 262f, "gate", 6, "Assets/Data/Abilities/Glide - Core.asset", "Assets/Data/Abilities/DoubleJump - Core.asset", "Assets/Data/Strengths/StrengthUpgrade.asset");
    }

    private static void Loose(int a, int b, int top) {
        SpriteRenderer sr = Slab(Hazards, a, b, top);
        sr.name = "Loose slab " + a;
        sr.gameObject.AddComponent<Crumble>();
    }

    private static void Gust(Rect r, float push, float offset) {
        Transform t = Child(Hazards, "Gust " + r.x);
        t.position = r.center;
        ParticleSystem wind = RegionFoes.Wind(t, new Vector2(-Mathf.Sign(push) * r.width * 0.5f, 0f), r.size, Mathf.Sign(push) * 26f, r.height * 6f);
        MireAssets.Set(t.gameObject.AddComponent<GustZone>(), "size", r.size, "push", push, "offset", offset, "wind", wind);
    }

    // A column of rising air. The same thing as steam, without the heat.
    private static void Lift(float x, float floor, float wide, float tall, float rest) {
        Transform t = Child(Root, "Rising air " + x);
        t.position = new Vector3(x, floor, 0f);
        const float speed = 24f;
        ParticleSystem ps = Particles(t, "Air", new Vector3(x, floor + 0.3f, 0f), new Vector3(wide * 0.75f, 0.1f, 0.1f), new Color(0.8f, 0.95f, 1f, 0.16f), new Color(1f, 1f, 1f, 0.08f), new Vector2(wide * 0.5f, wide), new Vector2(tall / speed * 0.8f, tall / speed * 1.15f), 70f, 8, 200);
        Drift(ps, new Vector2(-1f, 1f), new Vector2(speed * 0.85f, speed * 1.1f));
        ParticleSystem.TextureSheetAnimationModule puff = ps.textureSheetAnimation;
        puff.enabled = true;
        puff.mode = ParticleSystemAnimationMode.Sprites;
        puff.AddSprite(Art["puff"]);
        MireAssets.Set(t.gameObject.AddComponent<SteamVent>(), "igniters", "", "size", new Vector2(wide, tall), "playerLayers", PlayerMask, "restTime", rest, "steam", ps);
    }
}

using UnityEditor;
using UnityEngine;
using static RegionKit;

// Lays out the Dim Archive. The rule of the place is light: the dark drinks, a struck lamp stops it
// and burns what crawls in it, and there is something here whose work is putting lamps out.
public static class ArchiveBuilder {
    private static readonly Color Violet = new Color(0.62f, 0.58f, 1f);

    [MenuItem("Ashenlum/Dim Archive/2 Build the scene")]
    public static void Build() {
        Begin("DimArchive", "Assets/Sprites/DimArchive/DimArchive", Violet, new Rect(-50, -66, 390, 130));

        // 1 The Reading Hall, 2 the Stacks, 3 the lamp-keeper's rest.
        Carve(-24, 0, 12, 14); Carve(13, 0, 60, 24); Carve(61, 0, 78, 12);
        // 4 The Well: down in the dark, from lamp to lamp. A forgotten room halfway.
        Carve(79, -36, 97, 14); Carve(58, -19, 78, -10);
        // 5 The Drowned Aisle. 6 The Catalogue, back up.
        Carve(98, -36, 152, -20); Carve(112, -40, 119, -37); Carve(132, -40, 141, -37);
        Carve(153, -36, 173, 6);
        // 7 The last rest, 8 the Last Desk, 9 the way out to the Lake.
        Carve(174, -4, 193, 7); Carve(194, -4, 199, 1); Carve(200, -4, 241, 13); Carve(242, -4, 247, 1); Carve(248, -4, 275, 11);

        Ledge(20, 25, 5); Ledge(30, 36, 9); Ledge(41, 46, 13); Ledge(50, 56, 8); Ledge(33, 38, 18);
        Ledge(79, 84, -6); Ledge(91, 97, -12); Ledge(79, 85, -19); Ledge(90, 97, -26); Ledge(82, 86, -31);
        Ledge(153, 158, -31); Ledge(164, 169, -26); Ledge(155, 160, -21); Ledge(166, 173, -16); Ledge(156, 161, -11); Ledge(166, 173, -8);
        Skin("EdgesInk", new Color(0.56f, 0.54f, 0.76f), new Color(0.05f, 0.045f, 0.1f),
            (new Rect(-24, 0, 37, 15), new Color(1.1f, 1.05f, 0.95f)), (new Rect(61, 0, 18, 13), new Color(1.2f, 1.05f, 0.9f)), (new Rect(98, -40, 55, 21), new Color(0.8f, 0.95f, 1.15f)), (new Rect(174, -4, 20, 12), new Color(1.2f, 1.05f, 0.9f)), (new Rect(200, -4, 42, 18), new Color(1.05f, 0.9f, 1.15f)));

        var middle = new Vector2(120f, -5f);
        Heaven(new Color(0.12f, 0.11f, 0.22f), middle, new Color(0.62f, 0.6f, 0.82f));

        Transform air = Child(Root, "Air");
        TerrainDresser.Cave(air, new Rect(-24, 0, 37, 15), new Color(0.27f, 0.24f, 0.4f), 1, 2, false);
        TerrainDresser.Cave(air, new Rect(13, 0, 48, 25), new Color(0.2f, 0.19f, 0.36f), 2, 1, false);
        TerrainDresser.Cave(air, new Rect(61, 0, 18, 13), new Color(0.3f, 0.25f, 0.36f), 3, 1, false);
        TerrainDresser.Cave(air, new Rect(79, -36, 19, 51), new Color(0.17f, 0.16f, 0.33f), 4, 1, false);
        TerrainDresser.Cave(air, new Rect(58, -19, 21, 10), new Color(0.24f, 0.19f, 0.36f), 5, 0, false);
        TerrainDresser.Cave(air, new Rect(98, -40, 55, 21), new Color(0.15f, 0.19f, 0.34f), 6, 2, false);
        TerrainDresser.Cave(air, new Rect(153, -36, 21, 43), new Color(0.2f, 0.18f, 0.36f), 7, 1, false);
        TerrainDresser.Cave(air, new Rect(174, -4, 20, 12), new Color(0.3f, 0.25f, 0.36f), 8, 1, false);
        TerrainDresser.Cave(air, new Rect(200, -4, 42, 18), new Color(0.25f, 0.2f, 0.4f), 9, 3, false);
        TerrainDresser.Cave(air, new Rect(248, -4, 28, 16), new Color(0.27f, 0.34f, 0.42f), 10, 2, false);
        TerrainDresser.Finish();

        Dress();
        Populate();
        TerrainDresser.Strew(Child(Root, "Stones"), Map, 33, p => p.y < -36.5f, new Color(0.75f, 0.72f, 1f));
        Cameras(new Rect(-34, -48, 322, 82),
            ("Reading Hall", new Rect(-24, 0, 37, 15.5f)), ("The Stacks", new Rect(13, 0, 48, 25)), ("The Keeper's Rest", new Rect(61, 0, 18, 13.5f)), ("The Well", new Rect(79, -36, 19, 51)), ("The Forgotten Shelf", new Rect(58, -19, 21, 10)),
            ("The Drowned Aisle", new Rect(98, -40, 55, 21)), ("The Catalogue", new Rect(153, -36, 21, 43)), ("Before the Desk", new Rect(174, -4, 20, 12)), ("The Last Desk", new Rect(194, -4, 54, 18)), ("Lake Door", new Rect(248, -4, 28, 16)));
        End(new Vector2(-3f, 1.25f), ("archive_checkpoint", "Dim Archive"), ("archive_desk_checkpoint", "Before the Last Desk"));
    }

    private static void Dress() {
        // Cases along the back walls, close enough together to be a library and never quite the same.
        void Row(float a, float b, float floor, params string[] kinds) {
            int i = 0;
            for (float x = a; x < b; i++) {
                string k = kinds[i % kinds.Length];
                Prop(k, x, floor - 0.05f, -8, 0.9f + i * 37 % 5 * 0.05f, i % 2 == 1).color = new Color(0.62f, 0.6f, 0.78f);
                x += k == "ladder" ? 3.2f : 5.4f + i * 53 % 4 * 0.7f;
            }
        }
        Row(-19f, 11f, 0f, "shelf", "shelf_low", "shelf", "ladder", "shelf_broken");
        Row(16f, 58f, 0f, "shelf", "shelf", "ladder", "shelf_broken", "shelf");
        Row(64f, 76f, 0f, "shelf_low");
        Row(61f, 76f, -19f, "shelf_broken", "shelf_low");
        Row(101f, 110f, -36f, "shelf", "shelf_broken"); Row(122f, 130f, -36f, "shelf", "ladder"); Row(144f, 151f, -36f, "shelf_broken");
        Row(177f, 192f, -4f, "shelf_low", "shelf"); Row(203f, 240f, -4f, "shelf", "shelf", "ladder", "shelf_broken"); Row(252f, 262f, -4f, "shelf_broken", "shelf_low");
        foreach (Vector3 a in new[] { new Vector3(221f, -4f, 1.35f), new Vector3(70f, 0f, 0.9f), new Vector3(266f, -4f, 0.95f) }) Prop("arch", a.x, a.y - 0.04f, -9, a.z).color = new Color(0.72f, 0.7f, 0.9f);
        foreach (Vector2 d in new[] { new Vector2(-9f, 0f), new Vector2(66f, 0f), new Vector2(188f, -4f), new Vector2(69f, -19f) }) Prop("desk", d.x, d.y - 0.04f, -3);
        foreach (Vector2 o in new[] { new Vector2(8f, 0f), new Vector2(57f, 0f), new Vector2(125.5f, -36f), new Vector2(203f, -4f), new Vector2(239f, -4f), new Vector2(256f, -4f) }) Prop("owl", o.x, o.y - 0.04f, -4, 0.9f, o.x % 2f > 0.7f);
        foreach (Vector2 b in new[] { new Vector2(-15f, 0f), new Vector2(3f, 0f), new Vector2(27f, 0f), new Vector2(54f, 8f), new Vector2(75f, 0f), new Vector2(83f, -19f), new Vector2(105f, -36f), new Vector2(128f, -36f), new Vector2(148f, -36f), new Vector2(170f, -8f), new Vector2(179f, -4f), new Vector2(212f, -4f), new Vector2(252f, -4f) }) Prop("books", b.x, b.y - 0.05f, -2, 0.9f, b.x % 2f > 0.7f);
        foreach (Vector2 s in new[] { new Vector2(22f, 5f), new Vector2(44f, 0f), new Vector2(94f, -26f), new Vector2(156f, -36f), new Vector2(63f, -19f), new Vector2(230f, -4f) }) Prop("scrolls", s.x, s.y - 0.05f, -2);
        foreach (Vector2 r in new[] { new Vector2(39f, 0f), new Vector2(109f, -36f), new Vector2(162f, -36f), new Vector2(270f, -4f) }) Prop("rubble", r.x, r.y - 0.05f, -2);
        foreach (Vector3 c in new[] { new Vector3(-5f, 15f, 1f), new Vector3(70f, 13f, 0.8f), new Vector3(184f, 8f, 0.8f), new Vector3(212f, 14f, 1.1f), new Vector3(230f, 14f, 1.1f) }) {
            SpriteRenderer sr = Prop("chandelier", c.x, c.y + 0.1f, -4, c.z);
            Light2DOn(sr.transform);
            MireAssets.Set(sr.gameObject.AddComponent<Sway>(), "angle", 1.5f, "speed", 0.7f);
        }
        foreach (Vector2 b in new[] { new Vector2(-16f, 15f), new Vector2(208f, 14f), new Vector2(221f, 14f), new Vector2(234f, 14f), new Vector2(180f, 8f) }) {
            SpriteRenderer sr = Prop("banner", b.x, b.y + 0.1f, -5);
            MireAssets.Set(sr.gameObject.AddComponent<Sway>(), "angle", 2f, "speed", 0.8f);
        }
        foreach (Rect m in new[] { new Rect(-22, 0, 34, 14), new Rect(14, 0, 46, 24), new Rect(80, -36, 17, 50), new Rect(98, -36, 54, 16), new Rect(200, -4, 41, 17) })
            Motes(m, new Color(0.9f, 0.84f, 0.7f, 0.5f), new Color(0.7f, 0.65f, 1f, 0.45f), new Vector2(-0.2f, 0.2f), new Vector2(-0.3f, 0.25f));
    }

    private static void Light2DOn(Transform t) => Light(t, new Vector2(0f, -2f), 9f, 0.8f).color = new Color(1f, 0.82f, 0.55f);

    private static void Populate() {
        Door("DoorToSpires", new Vector2(-6f, 1.25f), "Archive_1", "Spires", "Spires_2", new Vector2(-12f, 1.5f), new Vector2(2f, 6f));
        Door("DoorToLake", new Vector2(262f, -2.75f), "Archive_2", "MirrorLake", "Lake_1", new Vector2(11f, 1.5f), new Vector2(2f, 6f));
        Rest("archive_checkpoint", 73f, 0f); Rest("archive_desk_checkpoint", 183f, -4f);

        // Lit where he comes in and where he rests. Everything between is his to light.
        foreach (Vector2 l in new[] { new Vector2(-2f, 0f), new Vector2(11f, 0f), new Vector2(64f, 0f), new Vector2(177f, -4f), new Vector2(191f, -4f), new Vector2(250f, -4f), new Vector2(269f, -4f) }) Oil(l.x, l.y, true, true, 8f);
        foreach (Vector2 l in new[] { new Vector2(23f, 0f), new Vector2(36f, 0f), new Vector2(48f, 0f), new Vector2(44f, 13f), new Vector2(81f, -6f), new Vector2(95f, -12f), new Vector2(81f, -19f), new Vector2(95f, -26f), new Vector2(88f, -36f), new Vector2(104f, -36f), new Vector2(122f, -36f), new Vector2(130f, -36f), new Vector2(145f, -36f), new Vector2(155f, -31f), new Vector2(167f, -26f), new Vector2(157f, -21f), new Vector2(171f, -16f), new Vector2(158f, -11f), new Vector2(75f, -19f) }) Oil(l.x, l.y);
        Transform dark = Child(Root, "Hungry dark");
        var hunger = new SerializedObject(dark.gameObject.AddComponent<HungryDark>());
        var rooms = new[] { new Rect(13, 0, 48, 25), new Rect(79, -36, 19, 50), new Rect(58, -19, 21, 10), new Rect(98, -40, 55, 21), new Rect(153, -36, 21, 43) };
        SerializedProperty list = hunger.FindProperty("rooms");
        list.arraySize = rooms.Length;
        for (int i = 0; i < rooms.Length; i++) list.GetArrayElementAtIndex(i).rectValue = rooms[i];
        hunger.ApplyModifiedPropertiesWithoutUndo();

        Spikes(112, 120, -40, 110f, 122f, -36f); Spikes(132, 142, -40, 130f, 144f, -36f);

        Enemy("DimArchive/Ink Wraith", "archive_wraith_1", 30f, 0f); Enemy("DimArchive/Ink Wraith", "archive_wraith_2", 54f, 0f); Enemy("DimArchive/Ink Wraith", "archive_wraith_3", 94f, -36f);
        Enemy("DimArchive/Ink Wraith", "archive_wraith_4", 126f, -36f); Enemy("DimArchive/Ink Wraith", "archive_wraith_5", 163f, -36f);
        Enemy("DimArchive/Archivist", "archive_heron_1", 43f, 0f); Enemy("DimArchive/Archivist", "archive_heron_2", 107f, -36f); Enemy("DimArchive/Archivist", "archive_heron_3", 149f, -36f);

        Money("archive_money_1", 35.5f, 18f); Money("archive_money_2", 60.5f, -19f); Money("archive_money_3", 84.5f, -31f); Money("archive_money_4", 169f, -36f); Money("archive_money_5", -21f, 0f);
        Prize("archive_shelf_strength", 66f, -19f, "strength", "Assets/Data/Strengths/StrengthUpgrade.asset");

        GameObject boss = Arena("HollowLibrarian", "Assets/prefabs/DimArchive/Hollow Librarian.prefab", "BossLibrarian", 200f, 242f, -4f, 17f, 226f, "gate", 6, "Assets/Data/Abilities/Lantern - Core.asset", "Assets/Data/Strengths/StrengthUpgrade.asset");
        // Its lamps ask for a blow: the Lantern does not win this fight by walking past.
        var lamps = new Object[4];
        for (int i = 0; i < 4; i++) lamps[i] = Oil(206f + i * 10f, -4f, false, false, 5.5f);
        MireAssets.Set(boss.GetComponent<HollowLibrarian>(), "lamps", lamps);
    }
}

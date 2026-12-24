using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using M = MireAssets;

// The creatures of the Spires, the Archive and the Lake. Drawn by Tools/art/spires.js, archive.js and
// lake.js. The same path as CinderAssets, with the parts all of them share written once.
public static class RegionFoes {
    private const int EnemyLayer = 6, EnemyAttackLayer = 9, GroundMask = 1 << 3, PlayerMask = 1 << 7;
    // Stone and armour do not slide when somebody runs into them.
    private const float Heavy = 400f;
    private static Material flash;
    private static string region;
    private static Color light;

    private static Material Flash => flash != null ? flash : flash = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Kiwi/Kiwi.prefab").GetComponentInChildren<EnemyHealth>(true).GetComponent<SpriteRenderer>().sharedMaterial;

    private static void Region(string name, Color glow) {
        region = name;
        light = glow;
        Directory.CreateDirectory($"Assets/prefabs/{name}");
    }

    private static Dictionary<string, Sprite> Art(string sheet, float ppu) => ArtSheetImporter.Import($"Assets/Sprites/{region}/{sheet}.png", $"Tools/art/{sheet}.json", ppu);
    private static Dictionary<string, Sprite> Scenery() {
        ArtSheetImporter.Import($"Assets/Sprites/{region}/{region}Far.png", $"Tools/art/{region}Far.json", 40f, 1f, false, true);
        return ArtSheetImporter.Import($"Assets/Sprites/{region}/{region}Scenery.png", $"Tools/art/{region}Scenery.json", 64f, 1.5f);
    }

    private static Object Save(GameObject go) {
        Object made = PrefabUtility.SaveAsPrefabAsset(go, $"Assets/prefabs/{region}/{go.name}.prefab");
        Object.DestroyImmediate(go);
        return made;
    }
    private static T Load<T>(string name) where T : Component => AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/prefabs/{region}/{name}.prefab").GetComponent<T>();

    private static Light2D Glow(Transform parent, Vector2 at, float radius, float intensity) {
        Light2D l = M.Light(parent, "Glow", at, radius, intensity);
        l.color = light;
        return l;
    }

    private static SpriteRenderer Part(Transform parent, string name, Sprite s, int order, Material material = null) {
        var p = new GameObject(name);
        p.transform.SetParent(parent, false);
        return M.Renderer(p, s, order, material);
    }

    // A walking or flying creature with its body, health and clips. 'sided' turns with it.
    private static T Creature<T>(string name, Dictionary<string, Sprite> art, string first, float gravity, Vector2 at, Vector2 size, int hp, bool knocked, int touch, Vector2Int pays, Dictionary<string, (float, bool)> moves, out Transform sided) where T : Foe {
        var go = new GameObject(name) { layer = EnemyLayer };
        SpriteRenderer sr = M.Renderer(go, art[first + "_0"], 2, Flash);
        Rigidbody2D rb = M.Body(go, gravity);
        if (!knocked) rb.mass = Heavy;
        M.Box(go, at, size, false);
        var state = go.AddComponent<EnemyState>();
        M.Health(go, hp, knocked, knocked ? 8f : 0f);
        go.AddComponent<PersistentObject>();
        SpriteClips clips = M.Clips(go, sr, art, first, moves);
        // A little wider than the solid part, or bodies that touch never overlap.
        if (touch > 0) M.Hitbox(go.transform, "Body", EnemyLayer, at, size + new Vector2(0.25f, 0.15f), touch);
        sided = new GameObject("Sided").transform;
        sided.SetParent(go.transform, false);
        M.Dropper(go.transform, pays.x, pays.y);
        T ai = go.AddComponent<T>();
        M.Set(ai, "clips", clips, "sprite", sr, "state", state, "body", rb, "sided", sided, "groundLayers", GroundMask);
        return ai;
    }

    private static Shard Missile(string name, Sprite s, int damage, float radius, bool ahead, float spin, float gravity, float sticks, float glow, SoundId breaks = SoundId.None) {
        var go = new GameObject(name);
        M.Renderer(go, s, 8, M.Unlit);
        if (glow > 0f) Glow(go.transform, Vector2.zero, 2.6f, glow);
        M.Set(go.AddComponent<Shard>(), "damage", damage, "radius", radius, "pointsAhead", ahead, "spin", spin, "gravity", gravity, "sticks", sticks, "breaks", (int)breaks, "playerLayers", PlayerMask, "groundLayers", GroundMask);
        return ((GameObject)Save(go)).GetComponent<Shard>();
    }

    private static Upthrust Column(string name, Sprite s, Vector2 size, int damage, SoundId sound) {
        var go = new GameObject(name);
        SpriteRenderer mark = Part(go.transform, "Mark", M.Square, 7, M.Unlit);
        mark.transform.localScale = new Vector3(size.x + 0.4f, 0.16f, 1f);
        mark.transform.localPosition = new Vector3(0f, 0.08f, 0f);
        mark.color = light;
        var column = new GameObject("Column").transform;
        column.SetParent(go.transform, false);
        column.localScale = new Vector3(1f, 0f, 1f);
        Part(column, "Picture", s, 6);
        Glow(column, new Vector2(0f, 1.5f), 4f, 0.7f);
        M.Set(go.AddComponent<Upthrust>(), "mark", mark, "column", column, "size", size, "damage", damage, "playerLayers", PlayerMask, "sound", (int)sound);
        return ((GameObject)Save(go)).GetComponent<Upthrust>();
    }

    // The frame every boss of these regions stands in.
    private static T Boss<T>(string name, Dictionary<string, Sprite> art, Vector2 at, Vector2 size, int hp, string title, SoundId cry, float glowUp, Dictionary<string, (float, bool)> moves, out Transform visual) where T : RegionBoss {
        var go = new GameObject(name) { layer = EnemyLayer };
        visual = new GameObject("Visual") { layer = EnemyLayer }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["idle_0"], 1, Flash);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "idle", moves);
        var hurt = new GameObject("Hurtbox") { layer = EnemyLayer };
        hurt.transform.SetParent(go.transform, false);
        BoxCollider2D hurtbox = M.Box(hurt, at, size, true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", hp);
        EnemyHitbox contact = M.Hitbox(go.transform, "Contact", EnemyLayer, at, size * 0.75f, 15);
        SpriteRenderer marker = Part(go.transform, "Marker", M.Square, 11, M.Unlit);
        marker.transform.localScale = new Vector3(3.6f, 0.2f, 1f);
        Light2D glow = Glow(go.transform, new Vector2(0f, glowUp), 9f, 0.9f);
        LumenDropper lumens = M.Dropper(go.transform, 65, 80);
        T boss = go.AddComponent<T>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", hurtbox, "contact", contact, "marker", marker, "glow", glow, "lumens", lumens, "title", title, "cry", (int)cry);
        var so = new SerializedObject(boss);
        so.FindProperty("tint").colorValue = light;
        so.ApplyModifiedPropertiesWithoutUndo();
        return boss;
    }

    // Streaks of air. Used by the Matriarch and by the windy rooms.
    public static ParticleSystem Wind(Transform parent, Vector2 at, Vector2 area, float speed, float rate) {
        var go = new GameObject("Wind");
        go.transform.SetParent(parent, false);
        go.transform.localPosition = at;
        go.transform.localRotation = Quaternion.Euler(0f, speed < 0f ? -90f : 90f, 0f);
        var ps = go.AddComponent<ParticleSystem>();
        ps.Stop();
        ParticleSystem.MainModule main = ps.main;
        main.startLifetime = new ParticleSystem.MinMaxCurve(area.x / Mathf.Abs(speed) * 0.7f, area.x / Mathf.Abs(speed));
        main.startSpeed = new ParticleSystem.MinMaxCurve(Mathf.Abs(speed) * 0.8f, Mathf.Abs(speed) * 1.2f);
        main.startSize = new ParticleSystem.MinMaxCurve(0.04f, 0.1f);
        main.startColor = new ParticleSystem.MinMaxGradient(new Color(0.8f, 0.92f, 1f, 0.5f), new Color(1f, 1f, 1f, 0.85f));
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.maxParticles = 260;
        ParticleSystem.EmissionModule emit = ps.emission;
        emit.rateOverTime = rate;
        ParticleSystem.ShapeModule shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Box;
        shape.scale = new Vector3(0.01f, area.y, 0.01f);
        ParticleSystem.ColorOverLifetimeModule fade = ps.colorOverLifetime;
        fade.enabled = true;
        var g = new Gradient();
        g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.15f), new GradientAlphaKey(1f, 0.6f), new GradientAlphaKey(0f, 1f) });
        fade.color = g;
        var r = go.GetComponent<ParticleSystemRenderer>();
        r.renderMode = ParticleSystemRenderMode.Stretch;
        r.lengthScale = 1f;
        r.velocityScale = 0.08f;
        r.sharedMaterial = M.Unlit;
        r.sortingOrder = 12;
        return ps;
    }

    // THE SHATTERED SPIRES

    [MenuItem("Ashenlum/Shattered Spires/1 Import art and build creatures")]
    public static void Spires() {
        Region("Spires", new Color(0.56f, 0.91f, 1f));
        Dictionary<string, Sprite> things = Scenery();

        GaleKiteAI kite = Creature<GaleKiteAI>("Gale Kite", Art("GaleKite", 96f), "glide", 0f, Vector2.zero, new Vector2(1.7f, 1.1f), 15, true, 12, new Vector2Int(5, 8), new Dictionary<string, (float, bool)> {
            ["glide"] = (0.1f, true), ["call"] = (0.15f, false), ["swoop"] = (0.08f, true), ["tired"] = (0.13f, true) }, out Transform side);
        EnemyHitbox talons = M.Hitbox(side, "Talons", EnemyAttackLayer, new Vector2(0.3f, -0.4f), new Vector2(2f, 1.3f), 20);
        M.Set(kite, "talons", talons, "leash", 26f);
        Glow(kite.transform, new Vector2(0.4f, 0.2f), 3.2f, 0.6f);
        Save(kite.gameObject);

        var stone = new GameObject("Sentinel Stone");
        SpriteRenderer coal = Part(stone.transform, "Stone", things["stone"], 7), fire = Part(stone.transform, "Dust", things["rubble"], 6), mark = Part(stone.transform, "Mark", M.Square, 5, M.Unlit);
        mark.transform.localScale = new Vector3(2f, 0.16f, 1f);
        mark.color = new Color(light.r, light.g, light.b, 0f);
        M.Set(stone.AddComponent<WardenEmber>(), "coal", coal, "fire", fire, "mark", mark, "arc", 5f, "burnTime", 0.5f, "radius", 0.8f, "damage", 20, "playerLayers", PlayerMask);
        Save(stone);

        StoneSentinelAI sentinel = Creature<StoneSentinelAI>("Stone Sentinel", Art("StoneSentinel", 94f), "sleep", 3f, new Vector2(0f, 1.6f), new Vector2(1.8f, 3.2f), 40, false, 0, new Vector2Int(14, 18), new Dictionary<string, (float, bool)> {
            ["sleep"] = (0.5f, true), ["wake"] = (0.25f, false), ["idle"] = (0.22f, true), ["lift"] = (0.2f, false), ["throw"] = (0.12f, false), ["open"] = (0.2f, false), ["raise"] = (0.2f, false), ["stamp"] = (0.08f, false) }, out side);
        EnemyHitbox stamp = M.Hitbox(sentinel.transform, "Stamp", EnemyAttackLayer, new Vector2(0f, 0.9f), new Vector2(5f, 1.4f), 22);
        M.Set(sentinel, "stamp", stamp, "stonePrefab", Load<WardenEmber>("Sentinel Stone"), "lifted", Part(side, "Lifted stone", things["stone"], 3), "heart", Glow(sentinel.transform, new Vector2(0f, 1.9f), 5f, 0f));
        Save(sentinel.gameObject);

        Shard feather = Missile("Feather", things["feather"], 14, 0.3f, true, 0f, 0f, 0.5f, 0.6f);
        var shock = new GameObject("Feather Shock");
        M.Renderer(shock, things["shock"], 6, M.Unlit);
        Glow(shock.transform, new Vector2(0f, 0.7f), 4f, 1f);
        M.Set(shock.AddComponent<WardenShock>(), "playerLayers", PlayerMask);
        Save(shock);

        HarpyMatriarch boss = Boss<HarpyMatriarch>("Harpy Matriarch", Art("HarpyMatriarch", 56f), new Vector2(0.2f, 2.4f), new Vector2(2.8f, 4.6f), 215, "The Harpy Matriarch", SoundId.MatriarchCry, 2.6f, new Dictionary<string, (float, bool)> {
            ["idle"] = (0.2f, true), ["fly"] = (0.08f, true), ["tell"] = (0.2f, false), ["dive"] = (0.09f, true), ["tired"] = (0.2f, true), ["throw"] = (0.12f, false), ["beat"] = (0.09f, true), ["fall"] = (0.2f, true), ["cry"] = (0.2f, false), ["stagger"] = (0.2f, false), ["dead"] = (0.4f, false) }, out Transform visual);
        M.Set(boss, "talons", M.Hitbox(visual, "Talons", EnemyAttackLayer, new Vector2(0.6f, 1.3f), new Vector2(3.4f, 2.2f), 22), "landing", M.Hitbox(boss.transform, "Landing", EnemyAttackLayer, new Vector2(0f, 1.4f), new Vector2(4.4f, 2.8f), 24),
            "featherPrefab", feather, "shockPrefab", Load<WardenShock>("Feather Shock"), "wind", Wind(visual, new Vector2(1f, 3f), new Vector2(34f, 6f), 30f, 90f));
        Save(boss.gameObject);
        AssetDatabase.SaveAssets();
        Debug.Log("[RegionFoes] Spires done");
    }

    // THE DIM ARCHIVE

    [MenuItem("Ashenlum/Dim Archive/1 Import art and build creatures")]
    public static void Archive() {
        Region("DimArchive", new Color(0.62f, 0.58f, 1f));
        Dictionary<string, Sprite> things = Scenery();

        InkWraithAI wraith = Creature<InkWraithAI>("Ink Wraith", Art("InkWraith", 82f), "puddle", 3f, new Vector2(0f, 1.05f), new Vector2(1.1f, 2f), 18, false, 0, new Vector2Int(6, 9), new Dictionary<string, (float, bool)> {
            ["puddle"] = (0.16f, true), ["gather"] = (0.18f, false), ["rise"] = (0.06f, false), ["stand"] = (0.16f, true), ["sink"] = (0.12f, false) }, out Transform side);
        M.Set(wraith, "grasp", M.Hitbox(side, "Grasp", EnemyAttackLayer, new Vector2(0f, 2.1f), new Vector2(2f, 4.2f), 20), "solid", wraith.GetComponent<BoxCollider2D>());
        Glow(wraith.transform, new Vector2(0f, 0.3f), 2.4f, 0.8f);
        Save(wraith.gameObject);

        Shard quill = Missile("Quill", things["quill"], 13, 0.25f, true, 0f, 0f, 0.6f, 0.5f);
        ArchivistAI heron = Creature<ArchivistAI>("Archivist", Art("Archivist", 88f), "idle", 3f, new Vector2(0f, 1.6f), new Vector2(1.3f, 3.2f), 34, false, 0, new Vector2Int(12, 16), new Dictionary<string, (float, bool)> {
            ["idle"] = (0.22f, true), ["walk"] = (0.15f, true), ["raise"] = (0.2f, false), ["strike"] = (0.07f, false), ["read"] = (0.15f, false), ["spent"] = (0.2f, true) }, out side);
        Transform from = new GameObject("Quills").transform;
        from.SetParent(side, false);
        from.localPosition = new Vector3(1.1f, 2f, 0f);
        M.Set(heron, "quillPrefab", quill, "quillFrom", from, "staff", M.Hitbox(side, "Staff", EnemyAttackLayer, new Vector2(1.9f, 1.4f), new Vector2(3.2f, 2.6f), 20));
        Glow(heron.transform, new Vector2(0.3f, 3f), 3.6f, 0.6f);
        Save(heron.gameObject);

        Shard book = Missile("Flying Book", things["book"], 15, 0.42f, false, 160f, 0f, 0f, 0.8f, SoundId.Paper);
        Upthrust ink = Column("Ink Column", things["ink"], new Vector2(1.7f, 3.6f), 20, SoundId.WraithRise);
        HollowLibrarian boss = Boss<HollowLibrarian>("Hollow Librarian", Art("HollowLibrarian", 72f), new Vector2(0f, 2.6f), new Vector2(2.4f, 4.8f), 250, "The Hollow Librarian", SoundId.LibrarianCry, 2.6f, new Dictionary<string, (float, bool)> {
            ["idle"] = (0.2f, true), ["fly"] = (0.14f, true), ["read"] = (0.2f, false), ["cast"] = (0.18f, false), ["raise"] = (0.2f, false), ["sweep"] = (0.07f, false), ["spent"] = (0.2f, true), ["cry"] = (0.2f, false), ["stagger"] = (0.3f, false), ["dead"] = (0.45f, false) }, out Transform visual);
        M.Set(boss, "staff", M.Hitbox(visual, "Staff", EnemyAttackLayer, new Vector2(2.2f, 1.7f), new Vector2(4.6f, 3.4f), 22), "bookPrefab", book, "inkPrefab", ink);
        Save(boss.gameObject);
        AssetDatabase.SaveAssets();
        Debug.Log("[RegionFoes] Archive done");
    }

    // THE MIRROR LAKE

    [MenuItem("Ashenlum/Mirror Lake/1 Import art and build creatures")]
    public static void Lake() {
        Region("MirrorLake", new Color(0.8f, 0.97f, 0.98f));
        Dictionary<string, Sprite> things = Scenery();

        Shard piece = Missile("Glass Piece", things["piece"], 12, 0.3f, false, 300f, 26f, 0f, 0.4f, SoundId.GlassBreak);
        GlassCraneAI crane = Creature<GlassCraneAI>("Glass Crane", Art("GlassCrane", 88f), "idle", 3f, new Vector2(0f, 1.6f), new Vector2(1.5f, 3.1f), 22, false, 0, new Vector2Int(9, 13), new Dictionary<string, (float, bool)> {
            ["idle"] = (0.25f, true), ["walk"] = (0.17f, true), ["hop"] = (0.14f, false), ["draw"] = (0.25f, false), ["stab"] = (0.05f, false), ["stuck"] = (0.2f, true) }, out Transform side);
        M.Set(crane, "beak", M.Hitbox(side, "Beak", EnemyAttackLayer, new Vector2(3.4f, 1.1f), new Vector2(5.4f, 1.5f), 20), "health", crane.GetComponent<EnemyHealth>(), "piecePrefab", piece);
        Glow(crane.transform, new Vector2(0f, 1.6f), 4f, 0.7f);
        Save(crane.gameObject);

        DrownedKnightAI knight = Creature<DrownedKnightAI>("Drowned Knight", Art("DrownedKnight", 80f), "walk", 3f, new Vector2(0f, 1.6f), new Vector2(1.5f, 3.2f), 44, false, 12, new Vector2Int(15, 20), new Dictionary<string, (float, bool)> {
            ["walk"] = (0.18f, true), ["turn"] = (0.25f, false), ["draw"] = (0.25f, false), ["charge"] = (0.1f, true), ["spent"] = (0.2f, true) }, out side);
        M.Set(knight, "lance", M.Hitbox(side, "Lance", EnemyAttackLayer, new Vector2(1.9f, 1.5f), new Vector2(3.6f, 1.6f), 22));
        Glow(knight.transform, new Vector2(0.3f, 2.8f), 3f, 0.6f);
        Save(knight.gameObject);

        Shard splinter = Missile("Splinter", things["splinter"], 15, 0.32f, true, 0f, 0f, 0.5f, 0.7f, SoundId.GlassBreak);
        Upthrust glass = Column("Glass Column", things["glass"], new Vector2(1.5f, 3.4f), 20, SoundId.GlassBreak);
        MirrorKnight boss = Boss<MirrorKnight>("Mirror Knight", Art("MirrorKnight", 62f), new Vector2(0f, 2.1f), new Vector2(1.8f, 4f), 300, "The Mirror Knight", SoundId.KnightLunge, 2.4f, new Dictionary<string, (float, bool)> {
            ["idle"] = (0.2f, true), ["run"] = (0.075f, true), ["draw"] = (0.16f, false), ["cut"] = (0.05f, false), ["spent"] = (0.2f, true), ["aim"] = (0.2f, false), ["dash"] = (0.06f, true), ["crouch"] = (0.14f, false), ["air"] = (0.12f, true), ["land"] = (0.1f, false), ["cry"] = (0.2f, false), ["stagger"] = (0.3f, false), ["dead"] = (0.45f, false) }, out Transform visual);
        // White under his own light burns out. A shade darker, and the lines are there again.
        boss.GetComponentInChildren<SpriteRenderer>().color = new Color(0.66f, 0.74f, 0.8f);
        foreach (UnityEngine.Rendering.Universal.Light2D l in boss.GetComponentsInChildren<UnityEngine.Rendering.Universal.Light2D>()) l.intensity *= 0.5f;
        SpriteRenderer other = Part(boss.transform, "Reflection", boss.GetComponentInChildren<SpriteRenderer>().sprite, 0);
        M.Set(boss, "cut", M.Hitbox(visual, "Cut", EnemyAttackLayer, new Vector2(2.4f, 1.9f), new Vector2(4.2f, 3.4f), 20), "dash", M.Hitbox(visual, "Dash", EnemyAttackLayer, new Vector2(1f, 1.7f), new Vector2(4.4f, 2.6f), 22),
            "landing", M.Hitbox(boss.transform, "Landing", EnemyAttackLayer, new Vector2(0f, 1.2f), new Vector2(4f, 2.4f), 22), "other", other, "otherDash", M.Hitbox(other.transform, "Dash", EnemyAttackLayer, new Vector2(1f, 1.7f), new Vector2(4.4f, 2.6f), 22),
            "splinterPrefab", splinter, "glassPrefab", glass);
        Save(boss.gameObject);
        AssetDatabase.SaveAssets();
        Debug.Log("[RegionFoes] Lake done");
    }
}

using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using M = MireAssets;

// Who lives in the glass house (Tools/art/pixel/glass_foes.py draws them).
public static class GlassAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Glass/", Art = "Assets/Sprites/Pixel/Foes/", Notes = "Tools/art/pixel/sheets/foes/", Place = "Assets/Sprites/Pixel/Places/Glass/";
    private const int Player = 1 << 7;
    private static int Ground => LayerMask.GetMask("Ground");
    private static int Enemies => LayerMask.GetMask("Enemy");
    internal static Material skin;

    [MenuItem("Ashenlum/Places/Who lives in the glass house")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Gardener();
        Spitter();
        Moth();
        First();
        Debug.Log("[GLASS] gardener, spitter and moth are ready");
    }

    internal static Dictionary<string, Sprite> Sheet(string name) {
        ArtSheetImporter.Import(Art + name + ".png", Notes + name + ".json", PixelWorld.DotsPerUnit);
        PixelThings.Sharp((TextureImporter)AssetImporter.GetAtPath(Art + name + ".png"));
        return ArtSheetImporter.Load(Art + name + ".png");
    }

    private static Sprite One(string file, Vector2 hold) {
        string path = Place + file + ".png";
        AssetDatabase.ImportAsset(path);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(path), hold.y == 0f ? SpriteAlignment.BottomCenter : SpriteAlignment.Center);
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    internal static GameObject Creature(string name, Sprite first, int hp, bool knocks, float gravity, Vector2 at, Vector2 size, bool trigger, int min, int max,
        out SpriteRenderer sr, out Rigidbody2D rb, out EnemyState state, out Transform sided) {
        var go = new GameObject(name) { layer = LayerMask.NameToLayer("Enemy") };
        sr = M.Renderer(go, first, 2, skin);
        rb = M.Body(go, gravity);
        // Nobody pushes it about.
        if (!knocks) rb.mass = 60f;
        M.Box(go, at, size, trigger);
        state = go.AddComponent<EnemyState>();
        M.Health(go, hp, knocks, 5f);
        go.AddComponent<PersistentObject>();
        M.Dropper(go.transform, min, max);
        sided = new GameObject("Sided").transform;
        sided.SetParent(go.transform, false);
        return go;
    }

    internal static void Senses(Foe ai, SpriteClips clips, SpriteRenderer sr, EnemyState state, Rigidbody2D rb, Transform sided, float sight, float leash) =>
        M.Set(ai, "clips", clips, "sprite", sr, "state", state, "body", rb, "sided", sided, "groundLayers", Ground, "sight", sight, "leash", leash);

    private static T Save<T>(GameObject go) where T : Component {
        GameObject made = PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
        return made.GetComponent<T>();
    }

    internal static void List(Object target, string field, params Sprite[] sprites) => M.Set(target, field, (object)sprites.Cast<Object>().ToArray());

    private static void Gardener() {
        Dictionary<string, Sprite> art = Sheet("Gardener");
        GameObject go = Creature("Gardener", art["idle_0"], 15, false, 6f, new Vector2(-0.1f, 1.25f), new Vector2(1.3f, 2.4f), false, 5, 8, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.28f, true), ["walk"] = (0.13f, true), ["tell"] = (0.27f, false), ["snip"] = (0.06f, false), ["stuck"] = (0.16f, true) });
        // From his knees to his chest, and as long as the picture of the shears.
        EnemyHitbox shears = M.Hitbox(sided, "Shears", LayerMask.NameToLayer("Enemy"), new Vector2(2.35f, 1.1f), new Vector2(3f, 0.9f), 14);
        var ai = go.AddComponent<GardenerAI>();
        Senses(ai, clips, sr, state, rb, sided, 13f, 20f);
        M.Set(ai, "shears", shears);
        Save<GardenerAI>(go);
    }

    private static void Spitter() {
        var seed = new GameObject("Spat Seed") { layer = LayerMask.NameToLayer("Enemy") };
        SpriteRenderer look = M.Renderer(seed, One("spat", new Vector2(0.5f, 0.5f)), 4, skin);
        var ring = seed.AddComponent<CircleCollider2D>();
        ring.isTrigger = true;
        ring.radius = 0.5f;
        EnemyHitbox thorns = M.Hitbox(seed.transform, "Thorns", LayerMask.NameToLayer("Enemy"), new Vector2(0f, 0.5f), new Vector2(1.7f, 0.9f), 8);
        var spat = seed.AddComponent<SpatSeed>();
        M.Set(spat, "look", look, "thorns", thorns, "playerLayers", Player, "enemyLayers", Enemies, "groundLayers", Ground);
        List(spat, "grows", One("thorns_0", Vector2.zero), One("thorns_1", Vector2.zero), One("thorns_2", Vector2.zero));
        SpatSeed made = Save<SpatSeed>(seed);

        Dictionary<string, Sprite> art = Sheet("Spitter");
        GameObject go = Creature("Spitter", art["sit_0"], 9, false, 0f, new Vector2(0f, 0.75f), new Vector2(1.4f, 1.4f), true, 3, 5, out var sr, out var rb, out var state, out var sided);
        rb.bodyType = RigidbodyType2D.Kinematic;
        SpriteClips clips = M.Clips(go, sr, art, "sit", new Dictionary<string, (float, bool)> {
            ["sit"] = (0.35f, true), ["tell"] = (0.3f, false), ["spit"] = (0.1f, false), ["empty"] = (0.3f, true) });
        Transform mouth = new GameObject("Mouth").transform;
        mouth.SetParent(sided, false);
        mouth.localPosition = new Vector3(1.1f, 1.1f, 0f);
        var ai = go.AddComponent<SpitterAI>();
        Senses(ai, clips, sr, state, rb, sided, 15f, 30f);
        M.Set(ai, "seedPrefab", made, "mouth", mouth);
        Save<SpitterAI>(go);
    }

    public const string Boss = Prefabs + "The First Gardener.prefab";

    // What he grows in her fight, and what she throws at it (Tools/art/pixel/garden.py).
    private static (Sprout, Bindweed) Garden(Dictionary<string, Sprite> art) {
        Sprite[] Row(string name, int n) => Enumerable.Range(0, n).Select(i => art[$"{name}_{i}"]).ToArray();
        SpriteRenderer Look(GameObject of, string first, int order) {
            SpriteRenderer r = M.Renderer(new GameObject("Look"), art[first], order, skin);
            r.transform.SetParent(of.transform, false);
            return r;
        }
        var go = new GameObject("Sprout");
        SpriteRenderer look = Look(go, "drop_0", -1);
        var cap = new GameObject("Step") { layer = LayerMask.NameToLayer("Ground") };
        cap.transform.SetParent(go.transform, false);
        var rb = cap.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        BoxCollider2D top = M.Box(cap, new Vector2(0f, -0.2f), new Vector2(4.6f, 0.4f), false);
        PlaceBuilder.Through(top);
        var plant = go.AddComponent<Sprout>();
        M.Set(plant, "look", look, "seed", art["drop_0"], "step", cap.AddComponent<LiftBasket>(), "top", top);
        List(plant, "grows", Row("grow", 7));
        List(plant, "opens", Row("open", 2));
        List(plant, "blooms", Row("red", 2).Concat(Row("cream", 2)).Concat(Row("lilac", 2)).ToArray());
        List(plant, "cuts", Row("cut", 3));
        Sprout grows = Save<Sprout>(go);

        go = new GameObject("Bindweed") { layer = LayerMask.NameToLayer("Breakable") };
        look = Look(go, "husk_0", 2);
        BoxCollider2D body = M.Box(go, new Vector2(0f, 1f), new Vector2(2.4f, 2.2f), true);
        var weed = go.AddComponent<Bindweed>();
        M.Set(weed, "look", look, "seed", art["husk_0"], "body", body, "cut", art["weed_3"], "pricks", M.Hitbox(go.transform, "Pricks", LayerMask.NameToLayer("EnemyAttack"), new Vector2(0f, 0.7f), new Vector2(1.9f, 1.2f), 8));
        List(weed, "winds", Row("weed", 3));
        return (grows, Save<Bindweed>(go));
    }

    // The second boss. Sizes are in units from the ground between her feet, looking right.
    private static void First() {
        int foe = LayerMask.NameToLayer("Enemy"), blow = LayerMask.NameToLayer("EnemyAttack");
        Dictionary<string, Sprite> art = Sheet("FirstGardener"), grown = Sheet("Bloom");
        (Sprout sprout, Bindweed weed) = Garden(grown);
        var go = new GameObject("The First Gardener") { layer = foe };
        Transform visual = new GameObject("Visual") { layer = foe }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["sit_0"], 1, skin);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "sit", new Dictionary<string, (float, bool)> {
            ["sit"] = (1f, true), ["wake"] = (0.4f, false), ["idle"] = (0.28f, true), ["walk"] = (0.12f, true), ["tell"] = (0.3f, false), ["snip"] = (0.08f, false), ["stuck"] = (0.14f, true),
            ["lift"] = (0.3f, false), ["aim"] = (0.27f, false), ["reach"] = (0.07f, false), ["shake"] = (0.4f, false), ["sow"] = (0.2f, false), ["cry"] = (0.3f, false), ["dead"] = (0.9f, false) });
        var hurt = new GameObject("Hurtbox") { layer = foe };
        hurt.transform.SetParent(go.transform, false);
        Vector2 at = new(-0.4f, 2.4f), size = new(3.4f, 4.4f);
        BoxCollider2D box = M.Box(hurt, at, size, true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 180);
        EnemyHitbox contact = M.Hitbox(go.transform, "Contact", foe, at, size * 0.68f, 10);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), null, 4, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        marker.transform.SetParent(go.transform, false);
        var glow = M.Light(go.transform, "Glow", new Vector2(0f, 2.6f), 7f, 0.35f);
        LumenDropper lumens = M.Dropper(go.transform, 55, 70);
        SpriteRenderer vines = M.Renderer(new GameObject("Vines"), grown["hold_0"], 3, skin);
        vines.transform.SetParent(go.transform, false);
        FirstGardener boss = go.AddComponent<FirstGardener>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker, "glow", glow, "lumens", lumens,
            "title", "The First Gardener", "cry", (int)SoundId.MatriarchCry, "sproutPrefab", sprout, "weedPrefab", weed, "vines", vines,
            // The first from the neck to the points of the shears, the second from her hat to where the points are at the top of her stretch.
            "low", M.Hitbox(visual, "Low", blow, new Vector2(5.3f, 1f), new Vector2(5.6f, 1.3f), 16),
            "high", M.Hitbox(visual, "High", blow, new Vector2(1.9f, 7f), new Vector2(2.6f, 5f), 14));
        List(boss, "holds", grown["hold_0"], grown["hold_1"], grown["hold_2"], grown["hold_3"]);
        PrefabUtility.SaveAsPrefabAsset(go, Boss);
        Object.DestroyImmediate(go);
    }

    private static void Moth() {
        Dictionary<string, Sprite> art = Sheet("GlassMoth");
        Sprite shard = One("shard", new Vector2(0.5f, 0.5f));
        var left = new GameObject("Glass Burst");
        SpriteRenderer look = M.Renderer(left, art["crack_0"], 4, skin);
        var burst = left.AddComponent<GlassBurst>();
        M.Set(burst, "look", look, "shard", shard, "playerLayers", Player);
        List(burst, "cracks", art["crack_0"], art["crack_1"]);
        GlassBurst made = Save<GlassBurst>(left);

        GameObject go = Creature("Glass Moth", art["fly_0"], 3, false, 0f, new Vector2(0f, 0.1f), new Vector2(1.3f, 1f), true, 1, 3, out var sr, out var rb, out var state, out var sided);
        M.Set(go.GetComponent<EnemyHealth>(), "corpsePrefab", null);
        SpriteClips clips = M.Clips(go, sr, art, "fly", new Dictionary<string, (float, bool)> {
            ["fly"] = (0.07f, true), ["tell"] = (0.3f, false), ["dart"] = (0.05f, true) });
        EnemyHitbox wings = M.Hitbox(sided, "Wings", LayerMask.NameToLayer("Enemy"), new Vector2(0.1f, 0.1f), new Vector2(1.1f, 0.7f), 9);
        var ai = go.AddComponent<GlassMothAI>();
        Senses(ai, clips, sr, state, rb, sided, 9.5f, 16f);
        M.Set(ai, "wings", wings, "health", go.GetComponent<EnemyHealth>(), "burstPrefab", made);
        Save<GlassMothAI>(go);
    }
}

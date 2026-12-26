using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// Who lives in the engine (Tools/art/pixel/engine_foes.py draws them). Sizes in units from the soles, looking right.
public static class EngineAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Engine/";
    private const string Place = "Assets/Sprites/Pixel/Places/Engine/";
    public const string Boss = Prefabs + "The Waker.prefab";
    private static int Foe => LayerMask.NameToLayer("Enemy");
    private static int Blow => LayerMask.NameToLayer("EnemyAttack");

    [MenuItem("Ashenlum/Places/Who lives in the engine")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Stoker();
        Bat();
        Press();
        Waker();
        Debug.Log("[ENGINE] stoker, pipe bat, press and the Waker are ready");
    }

    private static Sprite One(string name, bool stands) {
        string path = Place + name + ".png";
        AssetDatabase.ImportAsset(path);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(path), stands ? SpriteAlignment.BottomCenter : SpriteAlignment.Center);
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    private static Sprite[] Three(string name) => new[] { One(name + "_0", true), One(name + "_1", true), One(name + "_2", true) };

    private static void Save(GameObject go) {
        PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
    }

    private static T Load<T>(string name) where T : Component => AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + name + ".prefab").GetComponent<T>();

    private static void Stoker() {
        Dictionary<string, Sprite> art = G.Sheet("Stoker");
        GameObject go = G.Creature("Stoker", art["idle_0"], 16, false, 6f, new Vector2(0f, 1.4f), new Vector2(1.9f, 2.8f), false, 7, 10, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.35f, true), ["walk"] = (0.15f, true), ["open"] = (0.3f, false), ["blast"] = (0.1f, false), ["spent"] = (0.35f, true) });
        EnemyHitbox fire = M.Hitbox(sided, "Fire", Blow, new Vector2(3f, 1.35f), new Vector2(3.7f, 1.4f), 14);
        var ai = go.AddComponent<StokerAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 26f);
        M.Set(ai, "fire", fire);
        Save(go);
    }

    private static void Bat() {
        Dictionary<string, Sprite> art = G.Sheet("PipeBat");
        GameObject go = G.Creature("Pipe Bat", art["idle_0"], 4, true, 0f, Vector2.zero, new Vector2(1.3f, 1.2f), true, 3, 5, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (1f, true), ["wake"] = (0.15f, false), ["fly"] = (0.08f, true), ["tell"] = (0.3f, false), ["dart"] = (0.1f, false) });
        EnemyHitbox wings = M.Hitbox(go.transform, "Wings", Blow, Vector2.zero, new Vector2(1.7f, 1f), 10);
        var ai = go.AddComponent<PipeBatAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 11f, 20f);
        M.Set(ai, "wings", wings);
        Save(go);
    }

    private static void Press() {
        Dictionary<string, Sprite> art = G.Sheet("Press");
        GameObject go = G.Creature("Press", art["idle_0"], 20, false, 0f, new Vector2(0f, 1.25f), new Vector2(2.9f, 2.3f), true, 8, 12, out var sr, out var rb, out var state, out var sided);
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.42f, true), ["walk"] = (0.2f, true), ["tell"] = (0.3f, false), ["air"] = (0.3f, false), ["land"] = (0.15f, false) });
        EnemyHitbox jaws = M.Hitbox(go.transform, "Jaws", Blow, new Vector2(0f, 0.45f), new Vector2(2.9f, 1f), 16);
        // What he can stand on.
        var lid = new GameObject("Lid") { layer = LayerMask.NameToLayer("Ground") };
        lid.transform.SetParent(go.transform, false);
        BoxCollider2D top = M.Box(lid, new Vector2(0f, 2.3f), new Vector2(2.9f, 0.4f), false);
        top.usedByEffector = true;
        var way = lid.AddComponent<PlatformEffector2D>();
        way.useOneWay = true;
        way.surfaceArc = 160f;
        way.useSideFriction = way.useSideBounce = false;
        var ai = go.AddComponent<PressAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 26f);
        M.Set(ai, "jaws", jaws);
        Save(go);
    }

    // The fourth boss.
    private static void Waker() {
        var coal = new GameObject("Ember") { layer = Foe };
        var ring = coal.AddComponent<CircleCollider2D>();
        ring.isTrigger = true;
        ring.radius = 0.65f;
        var turns = new GameObject("Look");
        turns.transform.SetParent(coal.transform, false);
        SpriteRenderer look = M.Renderer(turns, One("ember", false), 44, G.skin);
        EnemyHitbox burn = M.Hitbox(coal.transform, "Fire", Blow, new Vector2(0f, 0.6f), new Vector2(2.1f, 1.1f), 10);
        var ember = coal.AddComponent<Ember>();
        M.Set(ember, "look", look, "fire", burn, "playerLayers", 1 << 7);
        G.List(ember, "burns", Three("floor_burn"));
        Save(coal);

        var run = new GameObject("Floor Fire") { layer = Blow };
        SpriteRenderer flame = M.Renderer(run, One("floor_fire_0", true), 43, G.skin);
        M.Hitbox(run.transform, "Heat", Blow, new Vector2(0f, 0.7f), new Vector2(1.3f, 1.3f), 12);
        var runs = run.AddComponent<FloorFire>();
        M.Set(runs, "look", flame);
        G.List(runs, "frames", Three("floor_fire"));
        Save(run);

        Dictionary<string, Sprite> art = G.Sheet("Waker");
        var go = new GameObject("The Waker") { layer = Foe };
        Transform visual = new GameObject("Visual") { layer = Foe }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["idle_0"], 2, G.skin);
        var runs4 = new Dictionary<string, (float, bool)> {
            ["idle"] = (0.21f, true), ["step"] = (0.11f, true), ["aim"] = (0.3f, false), ["peck"] = (0.06f, false), ["lift"] = (0.12f, false), ["crouch"] = (0.3f, false), ["air"] = (0.4f, false), ["land"] = (0.2f, false),
            ["fill"] = (0.5f, false), ["cry"] = (0.3f, false), ["gulp"] = (0.3f, false), ["spit"] = (0.2f, false), ["stagger"] = (0.2f, true), ["dead"] = (1.2f, false) };
        // The same again for every layer of iron that is gone.
        foreach (string clip in new List<string>(runs4.Keys)) for (int off = 1; off < 4; off++) runs4[clip + off] = runs4[clip];
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "idle", runs4);
        var hurt = new GameObject("Hurtbox") { layer = Foe };
        hurt.transform.SetParent(visual, false);
        BoxCollider2D box = M.Box(hurt, new Vector2(0.2f, 3f), new Vector2(3.8f, 6f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 230);
        EnemyHitbox contact = M.Hitbox(visual, "Contact", Foe, new Vector2(0f, 2.6f), new Vector2(2.8f, 3.6f), 10);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), null, 4, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        marker.transform.SetParent(go.transform, false);
        var glow = M.Light(go.transform, "Glow", new Vector2(0f, 2.6f), 7f, 0.35f);
        LumenDropper lumens = M.Dropper(go.transform, 80, 100);
        Waker boss = go.AddComponent<Waker>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker, "glow", glow, "lumens", lumens,
            "title", "The Waker", "cry", (int)SoundId.WakerCry, "emberPrefab", Load<Ember>("Ember"), "firePrefab", Load<FloorFire>("Floor Fire"),
            // From his breast to where the beak goes into the floor; and where he comes down.
            "beak", M.Hitbox(visual, "Beak", Blow, new Vector2(3.8f, 1.6f), new Vector2(3.6f, 3.2f), 16),
            "feet", M.Hitbox(visual, "Feet", Blow, new Vector2(0f, 0.7f), new Vector2(4.4f, 1.4f), 16));
        Dictionary<string, Sprite> tin = G.Sheet("WakerTin");
        G.List(boss, "chick", new[] { tin["chick_0"], tin["chick_1"], tin["chick_2"], tin["chick_3"] });
        G.List(boss, "broken", new[] { tin["broken_0"], tin["broken_1"] });
        G.List(boss, "plates", new[] { tin["plate_0"], tin["plate_1"], tin["plate_2"] });
        PrefabUtility.SaveAsPrefabAsset(go, Boss);
        Object.DestroyImmediate(go);
    }
}

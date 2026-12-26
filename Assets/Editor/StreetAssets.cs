using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// Who lives in the drowned street (Tools/art/pixel/street_foes.py draws them).
public static class StreetAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Street/";
    private static int Foe => LayerMask.NameToLayer("Enemy");

    [MenuItem("Ashenlum/Places/Who lives in the drowned street")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Thief();
        Eyes();
        Priest();
        Eater();
        Debug.Log("[STREET] thief, two eyes, priest and the lamp eater are ready");
    }

    public const string Boss = Prefabs + "The Lamp Eater.prefab";
    private const string Place = "Assets/Sprites/Pixel/Places/Street/";

    private static Sprite One(string path, bool stands) {
        AssetDatabase.ImportAsset(path);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(path), stands ? SpriteAlignment.BottomCenter : SpriteAlignment.Center);
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    // The third boss (Tools/art/pixel/lamp_eater.py). Sizes in units from where the water meets her, looking right.
    private static void Eater() {
        int blow = LayerMask.NameToLayer("EnemyAttack");
        for (int i = 0; i < 5; i++) One($"Assets/Resources/Pixel/Splash_{i}.png", true);

        var lamp = new GameObject("Burning Lamp") { layer = Foe };
        var ring = lamp.AddComponent<CircleCollider2D>();
        ring.isTrigger = true;
        ring.radius = 0.7f;
        var turns = new GameObject("Look");
        turns.transform.SetParent(lamp.transform, false);
        SpriteRenderer look = M.Renderer(turns, One(Place + "lampball.png", false), 44, G.skin);
        EnemyHitbox fire = M.Hitbox(lamp.transform, "Fire", blow, new Vector2(0f, 0.7f), new Vector2(2.4f, 1.3f), 10);
        var burning = lamp.AddComponent<BurningLamp>();
        M.Set(burning, "look", look, "fire", fire, "playerLayers", 1 << 7, "enemyLayers", 1 << Foe, "groundLayers", 1 << LayerMask.NameToLayer("Ground"));
        G.List(burning, "burns", One(Place + "burn_0.png", true), One(Place + "burn_1.png", true), One(Place + "burn_2.png", true));
        Save(lamp);

        var wave = new GameObject("Swell") { layer = blow };
        SpriteRenderer crest = M.Renderer(wave, One(Place + "wave.png", true), 43, G.skin);
        M.Hitbox(wave.transform, "Crest", blow, new Vector2(0f, 0.8f), new Vector2(1.7f, 1.6f), 12);
        M.Set(wave.AddComponent<Swell>(), "look", crest);
        Save(wave);

        Dictionary<string, Sprite> art = G.Sheet("LampEater");
        // Between attacks she lies in the water. The frame loops know only names, so the resting picture is the swimming one.
        art["idle_0"] = art["swim_0"];
        var go = new GameObject("The Lamp Eater") { layer = Foe };
        Transform visual = new GameObject("Visual") { layer = Foe }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["swim_0"], 2, G.skin);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (1f, true), ["rise"] = (0.2f, false), ["swim"] = (0.4f, true), ["fill"] = (0.3f, false), ["spit"] = (0.1f, false), ["back"] = (0.33f, false), ["skim"] = (0.07f, true),
            ["stagger"] = (0.15f, true), ["stand"] = (0.3f, true), ["walk"] = (0.13f, true), ["aim"] = (0.3f, false), ["peck"] = (0.06f, false), ["stuck"] = (0.14f, true), ["crouch"] = (0.4f, false),
            ["air"] = (0.4f, false), ["land"] = (0.2f, false), ["cry"] = (0.2f, false), ["dead"] = (0.9f, false) });
        var hurt = new GameObject("Hurtbox") { layer = Foe };
        hurt.transform.SetParent(visual, false);
        Vector2 at = new(0.6f, 1.6f), size = new(6.4f, 3.4f);
        BoxCollider2D box = M.Box(hurt, at, size, true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 170);
        EnemyHitbox contact = M.Hitbox(visual, "Contact", Foe, new Vector2(0f, 1.6f), new Vector2(4f, 2.2f), 10);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), null, 4, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        marker.transform.SetParent(go.transform, false);
        SpriteRenderer deep = M.Renderer(new GameObject("Light in the deep"), One(Place + "eater_glow.png", false), 43, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        deep.transform.SetParent(go.transform, false);
        var glow = M.Light(go.transform, "Glow", new Vector2(3f, 1.6f), 7f, 0.35f);
        LumenDropper lumens = M.Dropper(go.transform, 70, 90);
        LampEater boss = go.AddComponent<LampEater>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker, "glow", glow, "lumens", lumens,
            "title", "The Lamp Eater", "cry", (int)SoundId.LampEaterCry, "deep", deep, "freeLamp", AssetDatabase.LoadAssetAtPath<Sprite>(Place + "lampball.png"),
            "lampPrefab", AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "Burning Lamp.prefab").GetComponent<BurningLamp>(),
            "wavePrefab", AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "Swell.prefab").GetComponent<Swell>(),
            // Straight up with the open beak; from the head to where the point goes in; along the water from her breast to the point; and where she lands.
            "jaws", M.Hitbox(visual, "Jaws", blow, new Vector2(1.2f, 5f), new Vector2(3.8f, 7.4f), 18),
            "beak", M.Hitbox(visual, "Beak", blow, new Vector2(5.6f, 1.3f), new Vector2(4.6f, 2.4f), 16),
            "breast", M.Hitbox(visual, "Breast", blow, new Vector2(3f, 1f), new Vector2(9f, 1.8f), 16),
            "feet", M.Hitbox(visual, "Feet", blow, new Vector2(0f, 0.8f), new Vector2(6.4f, 1.6f), 16));
        PrefabUtility.SaveAsPrefabAsset(go, Boss);
        Object.DestroyImmediate(go);
    }

    private static void Save(GameObject go) {
        PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
    }

    private static void Thief() {
        Dictionary<string, Sprite> art = G.Sheet("LampThief");
        GameObject go = G.Creature("Lamp Thief", art["idle_0"], 8, true, 6f, new Vector2(0f, 0.85f), new Vector2(1.1f, 1.7f), false, 3, 5, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.3f, true), ["hop"] = (0.08f, true), ["tell"] = (0.27f, false), ["hook"] = (0.06f, false), ["miss"] = (0.14f, true), ["fly"] = (0.08f, true), ["count"] = (0.35f, true) });
        var ai = go.AddComponent<LampThiefAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 12f, 26f);
        M.Set(ai, "health", go.GetComponent<EnemyHealth>(), "purse", go.GetComponentInChildren<LumenDropper>(), "playerLayers", 1 << 7);
        Save(go);
    }

    private static void Eyes() {
        Dictionary<string, Sprite> art = G.Sheet("Gulper2");
        GameObject go = G.Creature("Two Eyes", art["eyes_0"], 12, false, 0f, new Vector2(0f, 1.5f), new Vector2(2.2f, 2.6f), true, 5, 7, out var sr, out var rb, out var state, out var sided);
        rb.bodyType = RigidbodyType2D.Kinematic;
        SpriteClips clips = M.Clips(go, sr, art, "eyes", new Dictionary<string, (float, bool)> {
            ["eyes"] = (0.5f, true), ["wide"] = (0.27f, false), ["leap"] = (0.12f, false), ["flop"] = (0.16f, true) });
        EnemyHitbox jaws = M.Hitbox(go.transform, "Jaws", Foe, new Vector2(0f, 3.4f), new Vector2(2.4f, 2.2f), 14);
        var ai = go.AddComponent<TwoEyesAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 16f, 40f);
        M.Set(ai, "jaws", jaws, "hurt", go.GetComponent<Collider2D>());
        Save(go);
    }

    private static void Priest() {
        Dictionary<string, Sprite> art = G.Sheet("StiltPriest");
        const string Leg = "Assets/Sprites/Pixel/Foes/stilt.png";
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(Leg), SpriteAlignment.TopCenter);
        var wood = AssetDatabase.LoadAssetAtPath<Sprite>(Leg);
        GameObject go = G.Creature("Stilt Priest", art["idle_0"], 20, false, 0f, new Vector2(0f, 1.4f), new Vector2(1.6f, 2.8f), true, 8, 11, out var sr, out var rb, out var state, out var sided);
        rb.bodyType = RigidbodyType2D.Kinematic;
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.25f, true), ["walk"] = (0.22f, true), ["tell"] = (0.28f, false), ["swing"] = (0.09f, false), ["call"] = (0.16f, true), ["fall"] = (0.3f, false), ["down"] = (0.3f, true) });
        EnemyHitbox lamp = M.Hitbox(sided, "Lamp", Foe, new Vector2(2.8f, 0.5f), new Vector2(4.6f, 3.6f), 14);
        var legs = new Object[2];
        var looks = new Object[2];
        for (int i = 0; i < 2; i++) {
            var hip = new GameObject("Leg " + i);
            hip.transform.SetParent(go.transform, false);
            hip.transform.localPosition = new Vector3(i == 0 ? 0.4f : -0.4f, 0.2f, 0f);
            looks[i] = M.Renderer(hip, wood, i == 0 ? 2 : 0, G.skin);
            legs[i] = hip.transform;
        }
        var low = new GameObject("Shins") { layer = Foe };
        low.transform.SetParent(go.transform, false);
        BoxCollider2D shins = M.Box(low, new Vector2(0f, -11f), new Vector2(2.2f, 9f), true);
        var ai = go.AddComponent<StiltPriestAI>();
        M.Set(low.AddComponent<StiltLegs>(), "priest", ai);
        G.Senses(ai, clips, sr, state, rb, sided, 20f, 40f);
        M.Set(ai, "legs", legs, "wood", looks, "lamp", lamp, "hurt", go.GetComponent<BoxCollider2D>(), "shins", shins);
        Save(go);
    }
}

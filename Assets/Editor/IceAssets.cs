using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// Who lives on the lake with two sides (Tools/art/pixel/lake_foes.py draws them). Sizes in units from the soles, looking right.
public static partial class IceAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Lake/", Place = "Assets/Sprites/Pixel/Places/MirrorLake/";
    private static int Foe => LayerMask.NameToLayer("Enemy");
    private static int Blow => LayerMask.NameToLayer("EnemyAttack");

    [MenuItem("Ashenlum/Places/Who lives on the lake")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Crane();
        Slider();
        Anchor();
        Other();
        Debug.Log("[LAKE] ice crane, slider, anchor man and his other self are ready");
    }

    private static Sprite One(string name, Vector2 hold) {
        string path = Place + name + ".png";
        AssetDatabase.ImportAsset(path);
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        PixelWorldBuilder.Sharp(importer, SpriteAlignment.Custom, false);
        var how = new TextureImporterSettings();
        importer.ReadTextureSettings(how);
        how.spritePivot = hold;
        importer.SetTextureSettings(how);
        importer.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    private static GameObject Save(GameObject go) {
        GameObject made = PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
        return made;
    }

    private static void Crane() {
        var thrown = new GameObject("Ice Piece") { layer = Foe };
        M.Renderer(thrown, One("ice_piece", new Vector2(0.5f, 0.5f)), 4, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        M.Set(thrown.AddComponent<Shard>(), "damage", 12, "radius", 0.45f, "pointsAhead", false, "spin", 0f, "gravity", 42f, "breaks", (int)SoundId.GlassBreak,
            "playerLayers", LayerMask.GetMask("Player"), "groundLayers", LayerMask.GetMask("Ground"));
        Shard piece = Save(thrown).GetComponent<Shard>();

        Dictionary<string, Sprite> art = G.Sheet("IceCrane");
        GameObject go = G.Creature("Ice Crane", art["idle_0"], 20, false, 6f, new Vector2(-0.1f, 1.45f), new Vector2(1.4f, 2.9f), false, 6, 9, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.4f, true), ["walk"] = (0.17f, true), ["tell"] = (0.28f, false), ["stab"] = (0.06f, false), ["stuck"] = (0.2f, true), ["yank"] = (0.17f, false) });
        // From the bend of its neck to the ice.
        EnemyHitbox beak = M.Hitbox(sided, "Beak", Blow, new Vector2(2.45f, 0.95f), new Vector2(1.5f, 2.1f), 14);
        var ai = go.AddComponent<IceCraneAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 10f, 8f);
        go.AddComponent<LakeFaller>();
        M.Set(ai, "beak", beak, "piece", piece);
        Save(go);
    }

    public const string Boss = Prefabs + "The Other Self.prefab";

    // As small as he is. Everything is measured on his own pictures.
    private static void Other() {
        Material flat = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        var up = new GameObject("Ice Spear") { layer = Foe };
        SpriteRenderer mark = M.Renderer(new GameObject("Mark"), One("knock_mark", new Vector2(0.5f, 0.5f)), 43, flat);
        mark.transform.SetParent(up.transform, false);
        SpriteRenderer column = M.Renderer(new GameObject("Column"), One("spear", new Vector2(0.5f, 0f)), 4, flat);
        column.transform.SetParent(up.transform, false);
        M.Set(up.AddComponent<Upthrust>(), "mark", mark, "column", column.transform, "size", new Vector2(1.3f, 3.6f), "damage", 13, "playerLayers", LayerMask.GetMask("Player"), "sound", (int)SoundId.GlassBreak);
        Upthrust spear = Save(up).GetComponent<Upthrust>();

        Dictionary<string, Sprite> art = G.Sheet("OtherSelf");
        var go = new GameObject("The Other Self") { layer = Foe };
        Transform visual = new GameObject("Visual") { layer = Foe }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["idle_0"], 2, G.skin);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.14f, true), ["run"] = (0.055f, true), ["tell"] = (0.2f, false), ["cut"] = (0.07f, false), ["tell2"] = (0.2f, false), ["cut2"] = (0.07f, false), ["low"] = (0.22f, false), ["dash"] = (0.05f, true), ["brake"] = (0.1f, false),
            ["leap"] = (0.1f, false), ["hang"] = (0.2f, false), ["dive"] = (0.06f, true), ["burst"] = (0.12f, false), ["fall"] = (0.1f, true), ["land"] = (0.1f, false), ["spent"] = (0.22f, true), ["stagger"] = (0.2f, false), ["knock"] = (0.2f, false),
            ["cry"] = (0.3f, false), ["kneel"] = (0.4f, false), ["warm"] = (0.4f, false), ["whole"] = (0.16f, true), ["dead"] = (1f, false) });
        var hurt = new GameObject("Hurtbox") { layer = Foe };
        hurt.transform.SetParent(visual, false);
        BoxCollider2D box = M.Box(hurt, new Vector2(0f, 0.95f), new Vector2(1.3f, 1.9f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 150, "staggeredMultiplier", 1.7f, "flash0", 0.6f);
        EnemyHitbox contact = M.Hitbox(visual, "Contact", Foe, new Vector2(0f, 0.9f), new Vector2(0.5f, 0.5f), 1),
            blade = M.Hitbox(visual, "Cut", Blow, new Vector2(1.5f, 1.2f), new Vector2(2.4f, 2.2f), 14), back = M.Hitbox(visual, "Cut back", Blow, new Vector2(1.6f, 1.3f), new Vector2(2.2f, 2.8f), 14),
            body = M.Hitbox(visual, "Dash", Blow, new Vector2(0.4f, 0.7f), new Vector2(2.2f, 0.8f), 15), heel = M.Hitbox(visual, "Dive", Blow, new Vector2(0f, 0.6f), new Vector2(1.2f, 2f), 16),
            crown = M.Hitbox(visual, "Burst", Blow, new Vector2(0f, 1.9f), new Vector2(3f, 2.6f), 16);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), One("knock_mark", new Vector2(0.5f, 0.5f)), 43, flat);
        marker.transform.SetParent(go.transform, false);

        var asks = new GameObject("Give light") { layer = LayerMask.NameToLayer("Default") };
        asks.transform.SetParent(go.transform, false);
        M.Box(asks, new Vector2(0f, 1f), new Vector2(5f, 3f), true);
        WorldBuilder.Prompt(asks.transform, new Vector2(0f, 3.4f));
        var gift = asks.AddComponent<OtherSelfGift>();

        var boss = go.AddComponent<OtherSelf>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker,
            "glow", M.Light(go.transform, "Glow", new Vector2(0f, 1f), 5f, 0.25f), "lumens", M.Dropper(go.transform, 90, 110), "title", "Your Other Self", "cry", (int)SoundId.MirrorDash,
            "blade", blade, "back", back, "body", body, "heel", heel, "crown", crown, "wave", AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "Ice Wave.prefab").GetComponent<IceWave>(), "spear", spear, "gift", gift, "tint", new Color(1f, 1f, 1f));
        Save(go);
    }

    private static void Slider() {
        Dictionary<string, Sprite> art = G.Sheet("Slider");
        GameObject go = G.Creature("Slider", art["idle_0"], 11, false, 6f, new Vector2(0f, 0.7f), new Vector2(1.1f, 1.4f), false, 4, 6, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.35f, true), ["walk"] = (0.13f, true), ["tell"] = (0.27f, false), ["dive"] = (0.08f, false), ["slide"] = (0.08f, true), ["air"] = (0.2f, true),
            ["bump"] = (0.15f, false), ["back"] = (0.12f, true), ["up"] = (0.15f, false) });
        EnemyHitbox belly = M.Hitbox(sided, "Belly", Blow, new Vector2(0.35f, 0.5f), new Vector2(2f, 0.8f), 13);
        go.AddComponent<LakeFaller>();
        var ai = go.AddComponent<SliderAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 14f, 60f);
        M.Set(ai, "belly", belly);
        Save(go);
    }

    private static void Anchor() {
        var run = new GameObject("Ice Wave") { layer = Foe };
        Sprite[] frames = Enumerable.Range(0, 3).Select(i => One("ripple_" + i, new Vector2(0.4f, 4f / 34f))).ToArray();
        SpriteRenderer look = M.Renderer(run, frames[0], 4, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        EnemyHitbox hit = M.Hitbox(run.transform, "Hit", Blow, new Vector2(0f, 0.6f), new Vector2(1f, 1.1f), 11);
        var w = run.AddComponent<IceWave>();
        M.Set(w, "look", look, "hit", hit, "groundLayers", LayerMask.GetMask("Ground"));
        G.List(w, "frames", frames);
        IceWave wave = Save(run).GetComponent<IceWave>();

        Dictionary<string, Sprite> art = G.Sheet("AnchorMan");
        GameObject go = G.Creature("Anchor Man", art["frozen_0"], 36, false, 6f, new Vector2(0f, 1.4f), new Vector2(1.3f, 2.8f), false, 10, 14, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "frozen", new Dictionary<string, (float, bool)> {
            ["frozen"] = (1f, true), ["crack"] = (0.25f, false), ["stand"] = (0.4f, true), ["walk"] = (0.2f, true), ["tell"] = (0.3f, false), ["blow"] = (0.08f, false), ["held"] = (0.25f, true), ["freeze"] = (0.3f, false) });
        EnemyHitbox anchor = M.Hitbox(sided, "Anchor", Blow, new Vector2(2.6f, 0.7f), new Vector2(3.2f, 3.6f), 18);
        var ai = go.AddComponent<AnchorManAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 12f, 16f);
        go.AddComponent<LakeFaller>();
        M.Set(ai, "anchor", anchor, "wave", wave);
        Save(go);
    }
}

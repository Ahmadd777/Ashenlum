using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// Who lives in the house of wax (Tools/art/pixel/wax_foes.py draws them). Sizes in units from the soles, looking right.
public static class WaxAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Wax/";
    private static int Blow => LayerMask.NameToLayer("EnemyAttack");

    [MenuItem("Ashenlum/Places/Who lives in the wax")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Bearer();
        Snuffer();
        King(Flame());
        Debug.Log("[WAX] candle bearer and snuffer are ready");
    }

    private static void Save(GameObject go) {
        PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
    }

    private static Object[] Of(Dictionary<string, Sprite> art, string clip) =>
        art.Where(a => a.Key.StartsWith(clip + "_")).OrderBy(a => a.Key).Select(a => (Object)a.Value).ToArray();

    // The same tongue as on the bones, but it warns for longer and is gone at once: a whole floor of them has to be read.
    private static BoneFlame Flame() {
        Dictionary<string, Sprite> art = G.Sheet("BoneFlame");
        var go = new GameObject("Wax Flame") { layer = Blow };
        SpriteRenderer sr = M.Renderer(go, art["low_0"], 3, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        EnemyHitbox burns = M.Hitbox(go.transform, "Burns", Blow, new Vector2(0f, 0.45f), new Vector2(0.9f, 0.9f), 10);
        M.Set(go.AddComponent<BoneFlame>(), "picture", sr, "burns", burns, "tall", Of(art, "tall"), "low", Of(art, "low"), "grows", 0.62f, "lasts", 0.35f, "dies", 0.12f);
        Save(go);
        return AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "Wax Flame.prefab").GetComponent<BoneFlame>();
    }

    private static CrownFlame Thrown() {
        Dictionary<string, Sprite> art = G.Sheet("BoneFlame");
        var go = new GameObject("Crown Flame") { layer = LayerMask.NameToLayer("Breakable") };
        SpriteRenderer sr = M.Renderer(go, art["tall_0"], 5, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        M.Box(go, new Vector2(0f, 0.8f), new Vector2(1.6f, 1.8f), true);
        EnemyHitbox burns = M.Hitbox(go.transform, "Burns", Blow, new Vector2(0f, 0.6f), new Vector2(0.8f, 1f), 12);
        M.Set(go.AddComponent<CrownFlame>(), "picture", sr, "frames", Of(art, "tall"), "burns", burns);
        Save(go);
        return AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "Crown Flame.prefab").GetComponent<CrownFlame>();
    }

    private static void King(BoneFlame flame) {
        Dictionary<string, Sprite> drawn = G.Sheet("King");
        var art = new Dictionary<string, Sprite>(drawn);
        // What the shared boss asks for by its own names.
        void Same(string clip, string from) { foreach (var a in drawn) if (a.Key.StartsWith(from + "_")) art[clip + a.Key.Substring(from.Length)] = a.Value; }
        var times = new Dictionary<string, (float, bool)>();
        foreach (string s in new[] { "a", "b", "c" }) {
            bool old = s == "c";
            if (old) { Same("walkc", "runc"); Same("lighttellc", "tellc"); Same("hurtc", "fearc"); Same("deadc", "outc"); }
            else Same("dead" + s, "hurt" + s);
            Same("cry" + s, old ? "tellc" : "lighttell" + s);
            Same("stagger" + s, old ? "fearc" : "hurt" + s);
            times["idle" + s] = (0.4f, true); times["walk" + s] = (old ? 0.07f : s == "b" ? 0.11f : 0.16f, true); times["cry" + s] = (0.3f, false); times["stagger" + s] = (0.2f, true); times["dead" + s] = (1f, false);
            times["lighttell" + s] = (0.4f, false); times["throw" + s] = (0.4f, false); times["hurt" + s] = (0.25f, true);
            if (old) continue;
            times["sweeptell" + s] = (0.4f, false); times["sweep" + s] = (0.15f, false); times["light" + s] = (1f, false); times["throwtell" + s] = (0.35f, false); times["bare" + s] = (0.3f, true);
        }
        times["sit"] = (0.6f, true);
        var go = new GameObject("The King of Light") { layer = LayerMask.NameToLayer("Enemy") };
        Transform visual = new GameObject("Visual") { layer = go.layer }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["sit_0"], 2, G.skin);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "sit", times);
        var hurt = new GameObject("Hurtbox") { layer = go.layer };
        hurt.transform.SetParent(visual, false);
        BoxCollider2D box = M.Box(hurt, new Vector2(0f, 2f), new Vector2(2.4f, 4f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 260);
        EnemyHitbox contact = M.Hitbox(visual, "Contact", go.layer, new Vector2(0f, 1.4f), new Vector2(1.8f, 2.4f), 8);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), null, 4, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        marker.transform.SetParent(go.transform, false);
        var glow = M.Light(go.transform, "Glow", new Vector2(0.6f, 2f), 5f, 0.8f);
        glow.color = new Color(1f, 0.75f, 0.4f);
        LumenDropper lumens = M.Dropper(go.transform, 120, 150);
        var asks = new GameObject("Give") { layer = LayerMask.NameToLayer("Default") };
        asks.transform.SetParent(go.transform, false);
        M.Box(asks, new Vector2(0f, 1f), new Vector2(5f, 3f), true);
        WorldBuilder.Prompt(asks.transform, new Vector2(0f, 3.4f));
        var gift = asks.AddComponent<LastGift>();
        WaxKing boss = go.AddComponent<WaxKing>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker, "glow", glow, "lumens", lumens,
            "title", "The King of Light", "cry", (int)SoundId.MatriarchCry, "phase2At", 0.63f, "phase3At", 0.25f, "flame", flame, "crownFlame", Thrown(), "gift", gift, "plain", AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"),
            "sweepBig", M.Hitbox(visual, "Sleeve", Blow, new Vector2(3f, 1.3f), new Vector2(3.8f, 2.6f), 14),
            "sweepSmall", M.Hitbox(visual, "Half a sleeve", Blow, new Vector2(2.1f, 1f), new Vector2(2.8f, 2f), 12));
        Save(go);
    }

    private static void Bearer() {
        Dictionary<string, Sprite> art = G.Sheet("Bearer");
        // Its life is never reached: BearerAI counts the wax.
        GameObject go = G.Creature("Candle Bearer", art["idlea_0"], 9999, false, 6f, new Vector2(0f, 1.45f), new Vector2(1.2f, 2.9f), false, 6, 9, out var sr, out var rb, out var state, out var sided);
        var times = new Dictionary<string, (float, bool)>();
        foreach (char s in "ab") {
            times["idle" + s] = (0.45f, true); times["walk" + s] = (0.17f, true); times["tell" + s] = (0.28f, false); times["blow" + s] = (0.16f, false); times["held" + s] = (0.3f, true);
        }
        times["idlec"] = (0.3f, true); times["runc"] = (0.07f, true); times["tellc"] = (0.27f, false); times["leapc"] = (1f, true); times["out"] = (0.25f, false);
        SpriteClips clips = M.Clips(go, sr, art, "idlea", times);
        // The burst on the floor, a little smaller than it is drawn.
        EnemyHitbox tall = M.Hitbox(sided, "Splash", Blow, new Vector2(3.6f, 0.45f), new Vector2(1.6f, 0.9f), 16);
        EnemyHitbox half = M.Hitbox(sided, "Splash small", Blow, new Vector2(2.9f, 0.4f), new Vector2(1.4f, 0.8f), 12);
        EnemyHitbox hot = M.Hitbox(sided, "Hot", Blow, new Vector2(0.4f, 0.8f), new Vector2(1f, 0.9f), 10);
        var ai = go.AddComponent<BearerAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 20f);
        M.Set(ai, "tallBlow", tall, "halfBlow", half, "hot", hot, "trunk", go.GetComponent<BoxCollider2D>(), "life", go.GetComponent<EnemyHealth>(), "candles", LayerMask.GetMask("Breakable"));
        M.Set(go.GetComponent<EnemyHealth>(), "deadPicture", art["out_1"]);
        Save(go);
    }

    private static void Snuffer() {
        Dictionary<string, Sprite> art = G.Sheet("Snuffer");
        GameObject go = G.Creature("Snuffer", art["idle_0"], 12, false, 6f, new Vector2(0f, 1.45f), new Vector2(1.2f, 2.9f), false, 5, 8, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.5f, true), ["walk"] = (0.15f, true), ["tell"] = (0.4f, false), ["snuff"] = (0.14f, false), ["held"] = (0.3f, false) });
        EnemyHitbox bell = M.Hitbox(sided, "Bell", Blow, new Vector2(3.3f, 2.4f), new Vector2(0.9f, 0.9f), 10);
        var ai = go.AddComponent<SnufferAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 20f);
        M.Set(ai, "bell", bell);
        Save(go);
    }
}

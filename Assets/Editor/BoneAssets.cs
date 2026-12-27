using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// Who lives in the bird of bones (Tools/art/pixel/bone_foes.py draws them). Sizes in units from the soles, looking right.
public static class BoneAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Bones/";
    private static int Blow => LayerMask.NameToLayer("EnemyAttack");

    [MenuItem("Ashenlum/Places/Who lives in the bones")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Maggot(Flame());
        Guard();
        Debug.Log("[BONES] maggot of fire and old guard are ready");
    }

    private static GameObject Save(GameObject go) {
        GameObject made = PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
        return made;
    }

    private static Object[] Of(Dictionary<string, Sprite> art, string clip) =>
        art.Where(a => a.Key.StartsWith(clip + "_")).OrderBy(a => a.Key).Select(a => (Object)a.Value).ToArray();

    private static BoneFlame Flame() {
        Dictionary<string, Sprite> art = G.Sheet("BoneFlame");
        var go = new GameObject("Bone Flame") { layer = Blow };
        SpriteRenderer sr = M.Renderer(go, art["low_0"], 3, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        // Narrower and lower than the picture: only the heart of it burns.
        EnemyHitbox burns = M.Hitbox(go.transform, "Burns", Blow, new Vector2(0f, 0.45f), new Vector2(0.6f, 0.8f), 8);
        M.Set(go.AddComponent<BoneFlame>(), "picture", sr, "burns", burns, "tall", Of(art, "tall"), "low", Of(art, "low"));
        return Save(go).GetComponent<BoneFlame>();
    }

    private static void Maggot(BoneFlame flame) {
        Dictionary<string, Sprite> art = G.Sheet("Maggot");
        GameObject go = G.Creature("Maggot", art["idle_0"], 9, false, 6f, new Vector2(0f, 0.5f), new Vector2(1.5f, 1f), false, 3, 5, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.4f, true), ["crawl"] = (0.13f, true), ["tell"] = (0.28f, false), ["roll"] = (0.06f, true), ["spent"] = (0.35f, true), ["light"] = (0.3f, false) });
        EnemyHitbox hot = M.Hitbox(sided, "Hot", Blow, new Vector2(0f, 0.6f), new Vector2(1.1f, 1.1f), 12);
        var ai = go.AddComponent<MaggotAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 12f, 18f);
        M.Set(ai, "hot", hot, "flame", flame);
        // They lie as they died: turned over like a bird they would hang in the air.
        M.Set(go.GetComponent<EnemyHealth>(), "deadPicture", art["spent_1"]);
        Save(go);
    }

    private static void Guard() {
        Dictionary<string, Sprite> art = G.Sheet("OldGuard");
        // Its life is never reached: OldGuardAI counts the blows, and only the coal can end it.
        GameObject go = G.Creature("Old Guard", art["idle_0"], 9999, false, 6f, new Vector2(0f, 1.45f), new Vector2(1.5f, 2.9f), false, 7, 10, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.5f, true), ["walk"] = (0.16f, true), ["tell"] = (0.27f, false), ["blow"] = (0.08f, false), ["held"] = (0.35f, false),
            ["fall"] = (0.1f, false), ["heap"] = (1f, true), ["shake"] = (0.08f, true), ["rise"] = (0.22f, false) });
        EnemyHitbox axe = M.Hitbox(sided, "Axe", Blow, new Vector2(2.9f, 0.9f), new Vector2(3f, 1.7f), 18);
        // It lies there without a body, so its feet stand on something else.
        var feet = new GameObject("Feet") { layer = LayerMask.NameToLayer("Corpse") < 0 ? go.layer : LayerMask.NameToLayer("Corpse") };
        feet.transform.SetParent(go.transform, false);
        M.Box(feet, new Vector2(0f, 0.15f), new Vector2(1f, 0.3f), false);

        Dictionary<string, Sprite> small = G.Sheet("Coal");
        var ember = new GameObject("Coal") { layer = LayerMask.NameToLayer("Enemy") };
        ember.transform.SetParent(go.transform, false);
        SpriteRenderer look = M.Renderer(ember, small["run_0"], 4, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        M.Box(ember, new Vector2(0f, 0.5f), new Vector2(1.2f, 1.2f), true);
        var coal = ember.AddComponent<Coal>();
        M.Set(coal, "clips", M.Clips(ember, look, small, "run", new Dictionary<string, (float, bool)> { ["run"] = (0.07f, true) }), "sprite", look, "groundLayers", LayerMask.GetMask("Ground"));

        var ai = go.AddComponent<OldGuardAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 20f);
        M.Set(ai, "axe", axe, "body2", go.GetComponent<BoxCollider2D>(), "coal", coal, "life", go.GetComponent<EnemyHealth>());
        M.Set(go.GetComponent<EnemyHealth>(), "deadPicture", art["heap_0"]);
        ember.SetActive(false);
        Save(go);
    }
}

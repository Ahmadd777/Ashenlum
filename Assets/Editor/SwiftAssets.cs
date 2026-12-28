using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// The Swift, from Tools/art/pixel/swift_foe.py.
public static class SwiftAssets {
    private const string Prefab = "Assets/prefabs/Enemies/Sky/The Swift.prefab";

    [MenuItem("Ashenlum/Places/Who lives over the needle")]
    public static void Build() {
        Dictionary<string, Sprite> art = G.Sheet("Swift");
        int layer = LayerMask.NameToLayer("Enemy");
        var plain = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        var go = new GameObject("The Swift") { layer = layer };
        Transform visual = new GameObject("Visual") { layer = layer }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["idle_0"], 2, G.skin);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.07f, true), ["tell"] = (0.2f, false), ["line"] = (0.05f, true), ["turn"] = (0.1f, true), ["cry"] = (0.09f, true), ["stagger"] = (0.12f, true), ["dead"] = (0.8f, false),
        });
        var hurt = new GameObject("Hurtbox") { layer = layer };
        hurt.transform.SetParent(visual, false);
        BoxCollider2D box = M.Box(hurt, Vector2.zero, new Vector2(3f, 2.4f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 150);
        EnemyHitbox contact = M.Hitbox(visual, "Contact", layer, Vector2.zero, new Vector2(0.4f, 0.4f), 1);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), null, 4, plain);
        marker.transform.SetParent(go.transform, false);
        var glow = M.Light(go.transform, "Glow", Vector2.zero, 5f, 0.4f);
        LumenDropper lumens = M.Dropper(go.transform, 200, 200);
        Swift boss = go.AddComponent<Swift>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker, "glow", glow, "lumens", lumens,
            "title", "The Swift", "cry", (int)SoundId.MatriarchCry, "plain", plain);
        PrefabUtility.SaveAsPrefabAsset(go, Prefab);
        Object.DestroyImmediate(go);
        Debug.Log("[SWIFT] ready");
    }
}

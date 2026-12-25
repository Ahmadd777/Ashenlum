using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using M = MireAssets;

// Who lives in the hanging town (Tools/art/pixel/town_foes.py draws them).
public static class TownAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Town/", Art = "Assets/Sprites/Pixel/Foes/", Notes = "Tools/art/pixel/sheets/foes/";

    [MenuItem("Ashenlum/Places/Who lives in the hanging town")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        ArtSheetImporter.Import(Art + "Weaver.png", Notes + "Weaver.json", PixelWorld.DotsPerUnit);
        PixelThings.Sharp((TextureImporter)AssetImporter.GetAtPath(Art + "Weaver.png"));
        Dictionary<string, Sprite> art = ArtSheetImporter.Load(Art + "Weaver.png");
        var skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");

        var go = new GameObject("Weaver") { layer = LayerMask.NameToLayer("Enemy") };
        SpriteRenderer sr = M.Renderer(go, art["hang_0"], 2, skin);
        Rigidbody2D rb = M.Body(go, 0f);
        rb.bodyType = RigidbodyType2D.Kinematic;
        M.Box(go, new Vector2(0f, -1.45f), new Vector2(1.5f, 2.3f), true);
        go.AddComponent<EnemyState>();
        M.Health(go, 14, false, 0f);
        go.AddComponent<PersistentObject>();
        SpriteClips clips = M.Clips(go, sr, art, "hang", new Dictionary<string, (float, bool)> {
            ["hang"] = (0.4f, true), ["tell"] = (0.2f, false), ["dive"] = (0.06f, true), ["stuck"] = (0.12f, true), ["climb"] = (0.12f, true) });
        EnemyHitbox contact = M.Hitbox(go.transform, "Beak", LayerMask.NameToLayer("Enemy"), new Vector2(0f, -1.6f), new Vector2(0.9f, 2.4f), 14);
        M.Dropper(go.transform, 4, 7);
        var thread = new GameObject("Thread").AddComponent<SpriteRenderer>();
        thread.transform.SetParent(go.transform, false);
        const string line = "Assets/Sprites/Pixel/Places/Town/thread.png";
        AssetDatabase.ImportAsset(line);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(line), SpriteAlignment.BottomLeft);
        thread.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(line);
        thread.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        thread.drawMode = SpriteDrawMode.Tiled;
        thread.sortingOrder = 1;
        M.Set(go.AddComponent<WeaverAI>(), "clips", clips, "body", rb, "contact", contact, "thread", thread);
        PrefabUtility.SaveAsPrefabAsset(go, Prefabs + "Weaver.prefab");
        Object.DestroyImmediate(go);
        Debug.Log("[TOWN] the weaver is ready");
    }
}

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
        TwoBirds.Weaver();
        Debug.Log("[TOWN] the weaver is ready");
        Weigher(skin);
    }

    public const string Boss = Prefabs + "The Weigher.prefab";

    // The first boss, with one iron of hers. Sizes are in units from the ground between her feet, looking right.
    private static void Weigher(Material skin) {
        int foe = LayerMask.NameToLayer("Enemy"), blow = LayerMask.NameToLayer("EnemyAttack");
        var plain = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        const string metal = "Assets/Sprites/Pixel/Places/Town/iron.png";
        AssetDatabase.ImportAsset(metal);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(metal), SpriteAlignment.BottomCenter);
        var iron = new GameObject("Iron") { layer = LayerMask.NameToLayer("Breakable") };
        SpriteRenderer look = M.Renderer(iron, AssetDatabase.LoadAssetAtPath<Sprite>(metal), 5, plain);
        M.Box(iron, new Vector2(0f, 0.7f), new Vector2(1.7f, 1.5f), true);
        M.Set(iron.AddComponent<IronWeight>(), "picture", look);
        IronWeight weight = PrefabUtility.SaveAsPrefabAsset(iron, Prefabs + "Iron.prefab").GetComponent<IronWeight>();
        Object.DestroyImmediate(iron);

        ArtSheetImporter.Import(Art + "Weigher.png", Notes + "Weigher.json", PixelWorld.DotsPerUnit);
        PixelThings.Sharp((TextureImporter)AssetImporter.GetAtPath(Art + "Weigher.png"));
        Dictionary<string, Sprite> art = ArtSheetImporter.Load(Art + "Weigher.png");
        var go = new GameObject("The Weigher") { layer = foe };
        Transform visual = new GameObject("Visual") { layer = foe }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["idle_0"], 1, skin);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.28f, true), ["walk"] = (0.14f, true), ["squat"] = (0.25f, false), ["rise"] = (0.09f, true), ["fall"] = (0.1f, true), ["stuck"] = (0.13f, true),
            ["free"] = (0.3f, false), ["draw"] = (0.26f, false), ["scoop"] = (0.09f, true), ["lift"] = (0.3f, false), ["take"] = (0.4f, false), ["throw"] = (0.14f, false),
            ["stagger"] = (0.2f, true), ["cry"] = (0.3f, false), ["dead"] = (0.6f, false), ["light"] = (0.16f, true) });
        var hurt = new GameObject("Hurtbox") { layer = foe };
        hurt.transform.SetParent(go.transform, false);
        Vector2 at = new(0f, 2.5f), size = new(2.8f, 4.4f);
        BoxCollider2D box = M.Box(hurt, at, size, true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 125);
        EnemyHitbox contact = M.Hitbox(go.transform, "Contact", foe, at, size * 0.7f, 12);
        const string dark = "Assets/Sprites/Pixel/Places/Town/her_shadow.png";
        AssetDatabase.ImportAsset(dark);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(dark), SpriteAlignment.Center);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), AssetDatabase.LoadAssetAtPath<Sprite>(dark), 4, plain);
        marker.transform.SetParent(go.transform, false);
        var glow = M.Light(go.transform, "Glow", new Vector2(0f, 2.6f), 7f, 0.5f);
        LumenDropper lumens = M.Dropper(go.transform, 40, 55);
        Weigher boss = go.AddComponent<Weigher>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker, "glow", glow, "lumens", lumens,
            "title", "The Weigher", "cry", (int)SoundId.BirdScream,
            "landing", M.Hitbox(go.transform, "Landing", blow, new Vector2(0f, 1.2f), new Vector2(5f, 2.4f), 20),
            "scoop", M.Hitbox(visual, "Scoop", blow, new Vector2(3.2f, 0.9f), new Vector2(4.4f, 1.6f), 16));
        var so = new SerializedObject(boss);
        so.FindProperty("tint").colorValue = Color.white;
        so.ApplyModifiedPropertiesWithoutUndo();
        PrefabUtility.SaveAsPrefabAsset(go, Boss);
        Object.DestroyImmediate(go);
        Debug.Log("[TOWN] the Weigher is ready");
    }
}

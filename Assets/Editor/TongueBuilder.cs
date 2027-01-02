using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;

// The tongue of fire, the wick on the life bar and the dry brush before the last bird. Can be run again.
public static class TongueBuilder {
    private const string Notes = "Tools/art/pixel/", Canvas = "Assets/prefabs/UI/UI Canvas.prefab";

    private static System.Collections.Generic.Dictionary<string, Sprite> Cut(string png, string json) {
        AssetDatabase.ImportAsset(png, ImportAssetOptions.ForceUpdate);
        ArtSheetImporter.Import(png, Notes + json, PixelWorld.DotsPerUnit);
        var importer = (TextureImporter)AssetImporter.GetAtPath(png);
        PixelThings.Sharp(importer);
        importer.SaveAndReimport();
        return ArtSheetImporter.Load(png);
    }

    private static Object[] Row(System.Collections.Generic.Dictionary<string, Sprite> art, string name, int n) => Enumerable.Range(0, n).Select(i => (Object)art[name + "_" + i]).ToArray();

    [MenuItem("Ashenlum/Pixel world/The tongue of fire")]
    public static void Build() {
        Cut("Assets/Resources/Pixel/FireTongue.png", "FireTongue.json");
        Flames();
        OnTheBar();
        InTheForest();
        Debug.Log("[TONGUE] tongue, wick and brush are in");
    }

    // What a burning blow leaves on whom it met, and what is left of whom it killed.
    public static void Flames() {
        foreach (string sheet in new[] { "Burst", "BurstSmall", "OnFoe", "Cinders" }) Cut("Assets/Resources/Pixel/" + sheet + ".png", sheet + ".json");
        const string Noise = "Assets/Resources/Pixel/CinderNoise.png";
        AssetDatabase.ImportAsset(Noise, ImportAssetOptions.ForceUpdate);
        var importer = (TextureImporter)AssetImporter.GetAtPath(Noise);
        // Numbers, not a picture.
        importer.textureType = TextureImporterType.Default;
        importer.sRGBTexture = false;
        importer.mipmapEnabled = false;
        importer.filterMode = FilterMode.Point;
        importer.wrapMode = TextureWrapMode.Repeat;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.npotScale = TextureImporterNPOTScale.None;
        importer.SaveAndReimport();
    }

    private static void OnTheBar() {
        var art = Cut("Assets/Sprites/Pixel/Wick.png", "Wick.json");
        GameObject root = PrefabUtility.LoadPrefabContents(Canvas);
        var bar = root.GetComponentInChildren<HealthBar>(true);
        var health = (RectTransform)new SerializedObject(bar).FindProperty("barTransform").objectReferenceValue;
        // The size of a dot, read off the bar: it is 4 dots high.
        float dot = health.sizeDelta.y / 4f;
        Transform old = health.Find("Wick");
        if (old != null) Object.DestroyImmediate(old.gameObject);
        var go = new GameObject("Wick", typeof(RectTransform), typeof(Image));
        var t = (RectTransform)go.transform;
        t.SetParent(health, false);
        // By share and not by dots: the bar grows with his life.
        t.anchorMin = t.anchorMax = new Vector2(29f / 88f, 1f);
        t.pivot = new Vector2(0.5f, 0.3157894736842105f);
        t.sizeDelta = new Vector2(13f, 19f) * dot;
        t.anchoredPosition = new Vector2(0.5f * dot, 0f);
        var image = go.GetComponent<Image>();
        image.sprite = art["cold"];
        image.raycastTarget = false;
        MireAssets.Set(go.AddComponent<BarWick>(), "picture", image, "cold", art["cold"], "caught", Row(art, "catch", 5), "burns", Row(art, "burn", 4), "goesOut", Row(art, "out", 4));
        PrefabUtility.SaveAsPrefabAsset(root, Canvas);
        PrefabUtility.UnloadPrefabContents(root);
    }

    private static void InTheForest() {
        Sprite cold = Cut("Assets/Sprites/Pixel/Brush.png", "Brush.json")["brush"];
        var art = Cut("Assets/Sprites/Pixel/BrushTufts.png", "BrushTufts.json");
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Emberfall.unity");
        foreach (DryBrush b in Object.FindObjectsByType<DryBrush>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(b.gameObject);
        var go = new GameObject("Dry brush");
        go.transform.position = new Vector3(161.875f, -6.0625f, 0f);
        SpriteRenderer whole = Picture(go.transform, "Whole", 0f, cold);
        var tufts = new Object[3];
        for (int i = 0; i < 3; i++) tufts[i] = Picture(go.transform, "Tuft " + i, i * 1.3125f, art["abc"[i] + "_0"]);
        Object[] all = "abc".SelectMany(row => Row(art, row.ToString(), 14)).ToArray();
        MireAssets.Set(go.AddComponent<DryBrush>(), "whole", whole, "tufts", tufts, "pictures", all);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
    }

    // Behind him and everybody, before the ground.
    private static SpriteRenderer Picture(Transform parent, string name, float x, Sprite sprite) {
        var r = new GameObject(name).AddComponent<SpriteRenderer>();
        r.transform.SetParent(parent, false);
        r.transform.localPosition = new Vector3(x, 0f, 0f);
        r.sharedMaterial = PixelWorldPlain;
        r.sprite = sprite;
        r.sortingOrder = -2;
        return r;
    }

    private static Material PixelWorldPlain => AssetDatabase.GetBuiltinExtraResource<Material>("Sprites-Default.mat");
}

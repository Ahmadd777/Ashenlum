using UnityEditor;
using UnityEditor.U2D.Sprites;
using UnityEngine;

// Import rules for what Docs/Studio/Code/art6/apply.py has copied in: keys drawn in dots, the menu's picture and the icons.
public static class ArtSix {
    [System.Serializable] private class Sheet { public Item[] items; }
    [System.Serializable] private class Item { public string name; public int[] slice; }

    [MenuItem("Ashenlum/Art/Keys, menu and icons")]
    public static void Build() {
        const string keys = "Assets/Resources/Pixel/Keys.png", book = "Tools/art/pixel/Keys.json";
        AssetDatabase.ImportAsset(keys, ImportAssetOptions.ForceUpdate);
        ArtSheetImporter.Import(keys, book, PixelWorld.DotsPerUnit);
        var importer = (TextureImporter)AssetImporter.GetAtPath(keys);
        PixelThings.Sharp(importer);

        // What repeats between the ends of a wide key.
        var factories = new SpriteDataProviderFactories();
        factories.Init();
        ISpriteEditorDataProvider data = factories.GetSpriteEditorDataProviderFromObject(importer);
        data.InitSpriteEditorDataProvider();
        SpriteRect[] rects = data.GetSpriteRects();
        foreach (Item i in JsonUtility.FromJson<Sheet>(System.IO.File.ReadAllText(book)).items) {
            if (i.slice == null || i.slice.Length != 4) continue;
            // Written left, top, right, bottom; Unity counts left, bottom, right, top.
            foreach (SpriteRect r in rects) if (r.name == i.name) r.border = new Vector4(i.slice[0], i.slice[3], i.slice[2], i.slice[1]);
        }
        data.SetSpriteRects(rects);
        data.Apply();
        importer.SaveAndReimport();

        Sharp("Assets/Sprites/Background/Temp-MenuBG.png");
        foreach (string guid in AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets/Sprites/Icons" })) {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            if (System.Array.IndexOf(Drawn, System.IO.Path.GetFileName(path)) >= 0) Sharp(path);
        }
        Debug.Log("[ART] keys, menu and icons");
    }

    // The trader stood in no scene at all: the counter was there and nobody behind it.
    [MenuItem("Ashenlum/Art/The merchant into the shop")]
    public static void Merchant() {
        var scene = UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Scenes/Shop.unity");
        var frames = new Sprite[3];
        for (int i = 0; i < 3; i++) {
            string path = $"Assets/Sprites/Pixel/Things/One/traveller_{i}.png";
            PixelThings.Whole(path, PixelWorld.DotsPerUnit, new Vector2(0.5f, 0f));
            foreach (Object o in AssetDatabase.LoadAllAssetsAtPath(path)) if (o is Sprite s) frames[i] = s;
        }
        GameObject old = GameObject.Find("Merchant");
        if (old != null) Object.DestroyImmediate(old);
        var man = new GameObject("Merchant");
        man.transform.position = new Vector3(203f, 31.375f, 0f);
        var r = man.AddComponent<SpriteRenderer>();
        r.sharedMaterial = PixelWorld.Plain;
        r.sortingOrder = -1;
        r.sprite = frames[0];
        // Drawn looking right; the customer comes in from the left.
        r.flipX = true;
        var clips = man.AddComponent<TimedClips>();
        var so = new SerializedObject(clips);
        so.FindProperty("target").objectReferenceValue = r;
        so.FindProperty("first").stringValue = "idle";
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = 1;
        SerializedProperty c = list.GetArrayElementAtIndex(0), f = c.FindPropertyRelative("frames"), ms = c.FindPropertyRelative("ms");
        c.FindPropertyRelative("name").stringValue = "idle";
        c.FindPropertyRelative("loop").boolValue = true;
        int[] order = { 0, 1, 2, 1 }, each = { 1100, 180, 900, 180 };
        f.arraySize = ms.arraySize = order.Length;
        for (int i = 0; i < order.Length; i++) {
            f.GetArrayElementAtIndex(i).objectReferenceValue = frames[order[i]];
            ms.GetArrayElementAtIndex(i).intValue = each[i];
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene);
        Debug.Log("[ART] merchant");
    }

    private static readonly string[] Drawn = { "CinderShard.png", "Dash.png", "DoubleJump.png", "WallClimb.png", "Icon_Health_Shell.png", "Icon_Lumen.png", "Items.png",
        "LumenBundle.png", "Projectile.png", "Dash+1.png", "HealthUpgrade.png", "Vent.png" };

    private static void Sharp(string path) {
        if (AssetImporter.GetAtPath(path) is TextureImporter t) PixelThings.Sharp(t);
        else Debug.LogError($"[ART] not there: {path}");
    }
}

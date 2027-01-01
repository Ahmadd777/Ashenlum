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

    private static readonly string[] Drawn = { "CinderShard.png", "Dash.png", "DoubleJump.png", "WallClimb.png", "Icon_Health_Shell.png", "Icon_Lumen.png", "Items.png",
        "LumenBundle.png", "Projectile.png", "Dash+1.png", "HealthUpgrade.png", "Vent.png" };

    private static void Sharp(string path) {
        if (AssetImporter.GetAtPath(path) is TextureImporter t) PixelThings.Sharp(t);
        else Debug.LogError($"[ART] not there: {path}");
    }
}

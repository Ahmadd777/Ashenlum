using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.U2D.Sprites;
using UnityEngine;

// Cuts the sheets drawn by Tools/art into named sprites. The drawing script writes where every
// frame is and where its feet are, so nothing is sliced or aligned by hand.
public static class ArtSheetImporter {
    [System.Serializable]
    private class Sheet {
        // A sheet of equal cells: one creature, every frame on the same ground line.
        public int cw, ch, cols, px, py;
        public string[] names;
        // Or a packed sheet of loose pieces.
        public int w, h;
        public Item[] items;
    }

    [System.Serializable]
    private class Item {
        public string name;
        public int x, y, w, h;
        public float px, py;
    }

    public static Dictionary<string, Sprite> Import(string png, string json, float pixelsPerUnit, float scale = 1f, bool repeat = false, bool cut = false) {
        Sheet sheet = JsonUtility.FromJson<Sheet>(File.ReadAllText(json));
        var importer = (TextureImporter)AssetImporter.GetAtPath(png);

        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Multiple;
        importer.spritePixelsPerUnit = pixelsPerUnit * scale;
        importer.alphaIsTransparency = true;
        importer.mipmapEnabled = false;
        importer.maxTextureSize = 8192;
        importer.textureCompression = TextureImporterCompression.CompressedHQ;
        importer.wrapMode = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;

        var settings = new TextureImporterSettings();
        importer.ReadTextureSettings(settings);
        // Full rectangles: tiled pieces and anything with deliberate empty space need them.
        // Cut to their outline: big shapes that are mostly air. Painting that air is what a laptop pays for.
        settings.spriteMeshType = cut ? SpriteMeshType.Tight : SpriteMeshType.FullRect;
        settings.spriteTessellationDetail = cut ? 0.35f : -1f;
        settings.spriteGenerateFallbackPhysicsShape = false;
        importer.SetTextureSettings(settings);

        var factories = new SpriteDataProviderFactories();
        factories.Init();
        ISpriteEditorDataProvider data = factories.GetSpriteEditorDataProviderFromObject(importer);
        data.InitSpriteEditorDataProvider();

        // Known names keep their ids, so a redrawn sheet does not break what already uses it.
        var ids = new Dictionary<string, GUID>();
        foreach (SpriteRect old in data.GetSpriteRects()) ids[old.name] = old.spriteID;

        importer.GetSourceTextureWidthAndHeight(out _, out int height);
        var rects = new List<SpriteRect>();
        void Add(string name, float x, float y, float w, float h, Vector2 pivot) => rects.Add(new SpriteRect {
            name = name,
            spriteID = ids.TryGetValue(name, out GUID id) ? id : GUID.Generate(),
            rect = new Rect(x * scale, height - (y + h) * scale, w * scale, h * scale),
            alignment = SpriteAlignment.Custom,
            pivot = pivot,
        });

        if (sheet.names != null && sheet.names.Length > 0) {
            var pivot = new Vector2((float)sheet.px / sheet.cw, 1f - (float)sheet.py / sheet.ch);
            for (int i = 0; i < sheet.names.Length; i++)
                Add(sheet.names[i], i % sheet.cols * sheet.cw, i / sheet.cols * sheet.ch, sheet.cw, sheet.ch, pivot);
        }
        else {
            foreach (Item it in sheet.items) Add(it.name, it.x, it.y, it.w, it.h, new Vector2(it.px, it.py));
        }

        data.SetSpriteRects(rects.ToArray());
        var names = data.GetDataProvider<ISpriteNameFileIdDataProvider>();
        var pairs = new List<SpriteNameFileIdPair>();
        foreach (SpriteRect r in rects) pairs.Add(new SpriteNameFileIdPair(r.name, r.spriteID));
        names.SetNameFileIdPairs(pairs);
        data.Apply();
        importer.SaveAndReimport();
        return Load(png);
    }

    public static Dictionary<string, Sprite> Load(string png) {
        var sprites = new Dictionary<string, Sprite>();
        foreach (Object o in AssetDatabase.LoadAllAssetsAtPath(png))
            if (o is Sprite s) sprites[s.name] = s;
        return sprites;
    }
}

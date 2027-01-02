using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.U2D.Sprites;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

// Everything one can touch, in dots (Tools/art/pixel: ledges.py, things.py, singles.py).
// The new pictures are laid over the old files under the same names, so scenes, prefabs and scripts keep what they point at.
// What was a picture stretched to fit gets a picture of its own width instead: a dot that is stretched is no dot.
// Both steps can be run again after a new drawing.
public static class PixelThings {
    private const string Art = "Assets/Sprites/Pixel/Things/", One = Art + "One/", Notes = "Tools/art/pixel/", Plain = "Assets/mats/Pixel.mat", Dressed = "Dots";
    private const float Dots = PixelWorld.DotsPerUnit;
    public static readonly string[] Regions = { "Emberfall", "Start", "Right", "Mire", "CinderWorks", "Spires", "DimArchive", "MirrorLake", "Ascent", "Finish" };

    // The new sheet and the painted one it takes the place of.
    private static readonly (string from, string over)[] Sheets = {
        ("Life", "Assets/Sprites/World/Life/Life.png"), ("GroundDepth", "Assets/Sprites/World/Skin/Depth.png"), ("World", "Assets/Sprites/World/World.png"),
        ("EmberfallScenery", "Assets/Sprites/Emberfall/EmberfallScenery.png"), ("SpiresScenery", "Assets/Sprites/Spires/SpiresScenery.png"),
        ("DimArchiveScenery", "Assets/Sprites/DimArchive/DimArchiveScenery.png"), ("MirrorLakeScenery", "Assets/Sprites/MirrorLake/MirrorLakeScenery.png"),
        ("MireScenery", "Assets/Sprites/Mire/MireScenery.png"), ("WorksScenery", "Assets/Sprites/Cinder/WorksScenery.png"),
    };

    [Serializable] private class Single { public string name, over; public float ppu, px, py; }
    [Serializable] private class Singles { public Single[] items; }

    // PICTURES

    [MenuItem("Ashenlum/Pixel world/Things 1: bring the pictures in")]
    public static void Import() {
        foreach (string region in Regions) Cut(Art + "Ledges" + region + ".png", Notes + "Ledges" + region + ".json");
        foreach ((string from, string over) in Sheets) {
            File.Copy(Art + from + ".png", over, true);
            AssetDatabase.ImportAsset(over, ImportAssetOptions.ForceUpdate);
            Cut(over, Notes + "sheets/" + from + ".json");
        }
        int n = 0;
        foreach (Single s in JsonUtility.FromJson<Singles>(File.ReadAllText(Notes + "sheets/Singles.json")).items) {
            string path = One + s.name + ".png";
            if (!string.IsNullOrEmpty(s.over)) { File.Copy(path, s.over, true); path = s.over; }
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            Whole(path, s.ppu, new Vector2(s.px, s.py));
            n++;
        }
        Doors();
        Debug.Log($"[THINGS] {Sheets.Length} sheets, {Regions.Length} sets of ledges and {n} single pictures are in");
    }

    // The ways out (doors.py): views and haze hang from their lower left corner, ravens stand on their feet.
    public static void Doors() {
        foreach (string file in Directory.GetFiles("Assets/Resources/Door", "*.png")) {
            string path = file.Replace('\\', '/'), name = Path.GetFileNameWithoutExtension(path);
            AssetDatabase.ImportAsset(path);
            Whole(path, Dots, name == "Eye" ? new Vector2(0.5f, 0.5f) : name.StartsWith("View") || name == "Haze" ? Vector2.zero : new Vector2(0.5f, 0f));
        }
    }

    private static void Cut(string png, string json) {
        if (AssetImporter.GetAtPath(png) == null) AssetDatabase.ImportAsset(png);
        ArtSheetImporter.Import(png, json, Dots);
        Sharp((TextureImporter)AssetImporter.GetAtPath(png));
    }

    internal static void Sharp(TextureImporter importer) {
        importer.filterMode = FilterMode.Point;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.mipmapEnabled = false;
        importer.alphaIsTransparency = true;
        importer.SaveAndReimport();
    }

    // One picture that fills its file. A file that was cut before keeps its one name and id.
    internal static void Whole(string path, float ppu, Vector2 pivot) {
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        bool cut = importer.textureType == TextureImporterType.Sprite && importer.spriteImportMode == SpriteImportMode.Multiple;
        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = cut ? SpriteImportMode.Multiple : SpriteImportMode.Single;
        importer.spritePixelsPerUnit = ppu;
        importer.npotScale = TextureImporterNPOTScale.None;
        importer.maxTextureSize = 8192;
        var how = new TextureImporterSettings();
        importer.ReadTextureSettings(how);
        how.spriteMeshType = SpriteMeshType.FullRect;
        how.spriteAlignment = (int)SpriteAlignment.Custom;
        how.spritePivot = pivot;
        importer.SetTextureSettings(how);
        if (cut) {
            var factories = new SpriteDataProviderFactories();
            factories.Init();
            ISpriteEditorDataProvider data = factories.GetSpriteEditorDataProviderFromObject(importer);
            data.InitSpriteEditorDataProvider();
            SpriteRect[] rects = data.GetSpriteRects();
            importer.GetSourceTextureWidthAndHeight(out int w, out int h);
            foreach (SpriteRect r in rects) { r.rect = new Rect(0, 0, w, h); r.alignment = SpriteAlignment.Custom; r.pivot = pivot; }
            data.SetSpriteRects(rects);
            data.Apply();
        }
        Sharp(importer);
    }

    // SCENES

    [MenuItem("Ashenlum/Pixel world/Things 2: dress the open scene")]
    public static void DressOpen() => Dress(EditorSceneManager.GetActiveScene().name);

    public static void DressAll() {
        foreach (string region in Regions) {
            EditorSceneManager.OpenScene("Assets/Scenes/" + region + ".unity");
            Dress(region);
        }
    }

    public static void Dress(string region) {
        var plain = AssetDatabase.LoadAssetAtPath<Material>(Plain);
        Dictionary<string, Sprite> ledges = ArtSheetImporter.Load(Art + "Ledges" + region + ".png");
        int steps = 0, falls = 0, movers = 0, thorns = 0, columns = 0, walls = 0;

        foreach (BoxCollider2D box in All<BoxCollider2D>()) {
            if (box == null || box.isTrigger) continue;
            string name = box.name;
            if (name.StartsWith("Platform ") || name.StartsWith("Mirror step") || name.StartsWith("Loose slab")) { Step(box, ledges, plain); steps++; }
            else if (name.StartsWith("Roots ") || name.StartsWith("Reed wall")) { Grown(box, region, plain); walls++; }
            else if (region == "Finish" && name.StartsWith("Pillar (") && box.gameObject.layer == 3) {
                Bounds b = box.bounds;
                Hide(box.transform);
                Lay(box.transform, One + "column_27.png", new Vector2(b.center.x, b.max.y), 5, plain);
                columns++;
            }
        }
        foreach (BreakablePlatform fall in All<BreakablePlatform>()) { Crumbs(fall, region, plain); falls++; }
        foreach (MovingPlatform mover in All<MovingPlatform>()) {
            var box = mover.GetComponent<BoxCollider2D>();
            Bounds b = box.bounds;
            Hide(mover.transform);
            int wide = Mathf.Clamp(Mathf.RoundToInt(b.size.x), 2, 10);
            Lay(mover.transform, null, new Vector2(b.center.x, b.max.y), 4, plain).sprite = ledges["ledge_" + wide];
            // The picture is thinner than the block was: nobody should bump his head on air.
            float top = box.offset.y + box.size.y * 0.5f, thick = Mathf.Min(box.size.y, 1.25f);
            box.size = new Vector2(box.size.x, thick);
            box.offset = new Vector2(box.offset.x, top - thick * 0.5f);
            movers++;
        }
        foreach (Spike spike in All<Spike>()) {
            if (spike.GetComponentsInChildren<SpriteRenderer>(true).Length == 0) continue;
            bool vine = spike.name.StartsWith("Spikes2");
            if (!vine && !spike.name.Contains("Spikes") && spike.name != "Pit spikes") continue;
            // Beds that were already one repeated picture only got a new one.
            if (spike.GetComponentInChildren<SpriteRenderer>(true).drawMode == SpriteDrawMode.Tiled && spike.transform.Find(Dressed) == null) continue;
            Bed(spike, vine, plain);
            thorns++;
        }
        // It only threw a shadow, and lay hidden behind the painted rock.
        foreach (ShadowCaster2D caster in All<ShadowCaster2D>()) if (caster.TryGetComponent(out SpriteRenderer r) && r.sprite != null && r.sprite.name == "Square") r.enabled = false;
        foreach (SpriteRenderer r in All<SpriteRenderer>()) if (r.sprite != null && r.sprite.name.StartsWith("gate000")) r.color = Color.white;
        int plains = 0;
        foreach (SpriteRenderer r in All<SpriteRenderer>()) if (Ours(r.sprite) && r.sharedMaterial != plain) { r.sharedMaterial = plain; plains++; }
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        EditorSceneManager.SaveOpenScenes();
        Debug.Log($"[THINGS] {region}: {steps} steps, {movers} that move, {falls} that fall, {walls} grown walls, {thorns} beds of thorns, {columns} columns, {plains} in plain colours");
    }

    private static T[] All<T>() where T : Object => Object.FindObjectsByType<T>(FindObjectsInactive.Include, FindObjectsSortMode.None);

    // Dots bring their own light: the lamp in the room colours them, a shader does not.
    private static bool Ours(Sprite s) {
        if (s == null) return false;
        string path = AssetDatabase.GetAssetPath(s);
        return path.StartsWith(Art) || Sheets.Any(p => p.over == path) || Overs.Contains(path);
    }

    private static string[] overs;
    private static string[] Overs => overs ??= JsonUtility.FromJson<Singles>(File.ReadAllText(Notes + "sheets/Singles.json")).items.Select(i => i.over).Where(o => !string.IsNullOrEmpty(o)).ToArray();

    // The box keeps its place in the world. The object moves to the middle of the top edge, where the foot point of every ledge is.
    private static void Step(BoxCollider2D box, Dictionary<string, Sprite> ledges, Material plain) {
        Bounds b = box.bounds;
        var r = box.GetComponent<SpriteRenderer>();
        string old = r.sprite == null ? "" : r.sprite.name, kind = "ledge";
        foreach (string k in new[] { "plank", "roof" }) if (old.StartsWith(k)) kind = k;
        if (box.name.StartsWith("Mirror")) kind = "mirror";
        if (box.name.StartsWith("Loose")) kind = "loose";
        int wide = Mathf.Clamp(Mathf.RoundToInt(b.size.x), 2, 10);
        if (!ledges.TryGetValue(kind + "_" + wide, out Sprite s)) s = ledges["ledge_" + wide];
        box.transform.position = new Vector3(b.center.x, b.max.y, box.transform.position.z);
        box.transform.localScale = Vector3.one;
        box.size = b.size;
        box.offset = new Vector2(0f, -b.size.y * 0.5f);
        r.sprite = s;
        r.sharedMaterial = plain;
    }

    // Roots and reeds that a lamp sends to sleep.
    private static void Grown(BoxCollider2D box, string region, Material plain) {
        Bounds b = box.bounds;
        SpriteRenderer[] all = box.GetComponentsInChildren<SpriteRenderer>(true);
        SpriteRenderer first = all[0];
        for (int i = all.Length - 1; i > 0; i--) if (all[i].gameObject != box.gameObject) Object.DestroyImmediate(all[i].gameObject);
        first.transform.localScale = Vector3.one;
        first.sharedMaterial = plain;
        if (box.name.StartsWith("Reed")) {
            first.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(One + "reedwall.png");
            first.transform.position = new Vector3(b.center.x, b.min.y, 0f);
            return;
        }
        first.drawMode = SpriteDrawMode.Tiled;
        first.size = new Vector2(first.sprite.bounds.size.x, b.size.y);
        // Its foot point is at the top of the picture.
        first.transform.position = new Vector3(b.center.x, first.sprite.pivot.y > first.sprite.rect.height * 0.5f ? b.max.y : b.min.y, 0f);
    }

    private static void Crumbs(BreakablePlatform fall, string region, Material plain) {
        SerializedProperty layers = new SerializedObject(fall).FindProperty("layers");
        Bounds b = fall.GetComponent<BoxCollider2D>().bounds;
        string set = One + "crumb_" + (region == "Mire" ? "Mire" : "Right") + "_" + (b.size.x > 10f ? 23 : 3) + "_";
        for (int i = 0; i < layers.arraySize; i++) {
            var layer = layers.GetArrayElementAtIndex(i).objectReferenceValue as Transform;
            if (layer == null) continue;
            var r = layer.GetComponent<SpriteRenderer>();
            Vector3 whole = layer.parent.lossyScale;
            layer.localScale = new Vector3(1f / whole.x, 1f / whole.y, 1f);
            layer.position = new Vector3(b.center.x, b.max.y, layer.position.z);
            r.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(set + i + ".png");
            r.sharedMaterial = plain;
        }
    }

    private static void Bed(Spike spike, bool vine, Material plain) {
        Bounds b = default;
        foreach (Collider2D c in spike.GetComponentsInChildren<Collider2D>(true)) if (b.size == Vector3.zero) b = c.bounds; else b.Encapsulate(c.bounds);
        Hide(spike.transform);
        bool upright = b.size.y > b.size.x;
        SpriteRenderer r = Lay(spike.transform, One + (vine ? "briar" : "spikes_start") + ".png", vine ? (Vector2)b.center : new Vector2(b.center.x, b.min.y), 2, plain);
        r.drawMode = SpriteDrawMode.Tiled;
        Vector2 whole = r.sprite.bounds.size;
        r.size = vine ? new Vector2(whole.x, upright ? b.size.y : b.size.x) : new Vector2(b.size.x, whole.y);
        if (vine && !upright) r.transform.rotation = Quaternion.Euler(0f, 0f, 90f);
    }

    // The old pictures stay where they are, switched off: parts of a prefab cannot be taken out of a scene.
    private static void Hide(Transform root) {
        foreach (SpriteRenderer r in root.GetComponentsInChildren<SpriteRenderer>(true)) if (r.name != Dressed) r.enabled = false;
    }

    private static SpriteRenderer Lay(Transform parent, string file, Vector2 at, int order, Material plain) {
        Transform t = parent.Find(Dressed);
        if (t == null) { t = new GameObject(Dressed).transform; t.SetParent(parent, false); }
        t.SetPositionAndRotation(at, Quaternion.identity);
        // Whatever the parent is turned or stretched by, the dots are not.
        t.localScale = Vector3.one;
        Vector3 whole = t.lossyScale;
        t.localScale = new Vector3(1f / whole.x, 1f / whole.y, 1f);
        if (!t.TryGetComponent(out SpriteRenderer r)) r = t.gameObject.AddComponent<SpriteRenderer>();
        if (file != null) r.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(file);
        r.sharedMaterial = plain;
        r.sortingOrder = order;
        return r;
    }

    // What was a plain disc from the engine: where it hangs in the prefab, and what it is now.
    private static readonly (string prefab, string child, string art)[] Discs = {
        ("Assets/prefabs/Enemies/CeilingShooter/CeilingShot.prefab", "Circle", "shot_thorn"),
        ("Assets/prefabs/Enemies/Witch/ProjectileAbilityForEnemy.prefab", "Circle", "shot_witch"),
        ("Assets/prefabs/Enemies/Witch/Portal.prefab", "Core", "portal"),
        ("Assets/prefabs/PlayerRelated/ProjectileAbility.prefab", "Circle", "shot_light"),
    };

    private static void Shots(Material plain) {
        foreach ((string path, string child, string art) in Discs) {
            GameObject root = PrefabUtility.LoadPrefabContents(path);
            foreach (SpriteRenderer r in root.GetComponentsInChildren<SpriteRenderer>(true)) {
                if (r.name != child) continue;
                r.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(One + art + ".png");
                r.sharedMaterial = plain;
                r.color = Color.white;
            }
            PrefabUtility.SaveAsPrefabAsset(root, path);
            PrefabUtility.UnloadPrefabContents(root);
        }
    }

    // Prefabs that carry one of the pictures.
    [MenuItem("Ashenlum/Pixel world/Things 3: prefabs in plain colours")]
    public static void Prefabs() {
        var plain = AssetDatabase.LoadAssetAtPath<Material>(Plain);
        int n = 0;
        foreach (string id in AssetDatabase.FindAssets("t:Prefab", new[] { "Assets" })) {
            string path = AssetDatabase.GUIDToAssetPath(id);
            var asset = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (!asset.GetComponentsInChildren<SpriteRenderer>(true).Any(r => Ours(r.sprite) && r.sharedMaterial != plain)) continue;
            GameObject root = PrefabUtility.LoadPrefabContents(path);
            foreach (SpriteRenderer r in root.GetComponentsInChildren<SpriteRenderer>(true)) if (Ours(r.sprite)) { r.sharedMaterial = plain; n++; }
            PrefabUtility.SaveAsPrefabAsset(root, path);
            PrefabUtility.UnloadPrefabContents(root);
        }
        Shots(plain);
        Debug.Log($"[THINGS] {n} pictures in prefabs are plain");
    }
}

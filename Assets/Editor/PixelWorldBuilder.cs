using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Cinemachine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.Tilemaps;
using Object = UnityEngine.Object;

// Turns a painted scene into a pixel scene (Docs/study/PIXEL_PLAN.md). The way through it stays: tiles, rooms, everything one can touch.
// What was only seen goes out, and what Tools/art/pixel/world.py drew from the same shape comes in. Can be run again after a new drawing.
public static class PixelWorldBuilder {
    private const string Art = "Assets/Sprites/Pixel/World/", Notes = "Tools/art/pixel/world_", Plain = "Assets/mats/Pixel.mat";
    private const float Dots = PixelWorld.DotsPerUnit;

    [Serializable] private class Square { public string name; public float[] at; }
    [Serializable] internal class Sheet { public string name, set; public float follow; public int w, h; }
    [Serializable] private class Place { public string name; public float[] at; public int order; }
    [Serializable] private class Piece { public string file; public float[] at, size; public bool flip, tiled; }
    [Serializable] private class Support { public Piece[] pieces; }
    [Serializable] private class Supports { public Support[] supports; }
    [Serializable] private class Extra { public string file; public float[] at, size, follow, anchor; public int order; public string[] frames; public float seconds; }
    [Serializable] private class Extras { public Extra[] pieces; }
    [Serializable] private class Places { public Place[] places; }
    [Serializable] internal class Drift { public string colour; public float count, x, y, size; }
    [Serializable] private class Book { public Square[] squares; public Sheet[] back; public string[] under; public float[] box; public int[] dark; public Drift[] drift; }

    // Moves by itself or hangs there, but nobody can touch it and nothing waits for it.
    private static readonly string[] Looks = { "ParallaxLayer", "Sway", "LifeSway", "LifeBird", "LifeBloom", "LifeCandles", "WatchingEyes", "FurnaceGear", "HeroGlow", "TerrainSkin" };

    public static void Build(string name) {
        Import(name);
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/" + name + ".unity");
        var book = JsonUtility.FromJson<Book>(ReadBook(name));
        int gone = Strip();
        Compose(name, book);
        View();
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log($"[PIXELWORLD] {name}: {gone} painted pieces out, {book.squares.Length} squares and {book.back.Length} sheets in");
    }

    // JsonUtility knows no list of lists, so the black squares get the same form as the others.
    private static string ReadBook(string name) => File.ReadAllText(Notes + name + ".json");

    private static void Import(string name) {
        // One dark dot field for everything that lies too deep to be drawn. Without its measure every such place is a hole.
        var deep = (TextureImporter)AssetImporter.GetAtPath(Art + "dark.png");
        if (deep.spritePixelsPerUnit != Dots || deep.spriteImportMode != SpriteImportMode.Single) Sharp(deep, SpriteAlignment.BottomLeft);
        foreach (string file in Directory.GetFiles(Art + name, "*.png")) {
            string path = file.Replace('\\', '/');
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (importer == null) { AssetDatabase.ImportAsset(path); importer = (TextureImporter)AssetImporter.GetAtPath(path); }
            bool sheet = Path.GetFileName(path).StartsWith("back_");
            if (importer.spritePixelsPerUnit == Dots && importer.filterMode == FilterMode.Point && importer.wrapMode == (sheet ? TextureWrapMode.Repeat : TextureWrapMode.Clamp)) continue;
            Sharp(importer, sheet ? SpriteAlignment.Center : SpriteAlignment.BottomLeft, sheet);
        }
    }

    public static void Sharp(TextureImporter importer, SpriteAlignment pivot, bool repeat = false) {
        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Single;
        importer.spritePixelsPerUnit = Dots;
        importer.maxTextureSize = 8192;
        importer.npotScale = TextureImporterNPOTScale.None;
        var how = new TextureImporterSettings();
        importer.ReadTextureSettings(how);
        how.spriteMeshType = SpriteMeshType.FullRect;
        how.spriteAlignment = (int)pivot;
        importer.SetTextureSettings(how);
        importer.wrapMode = repeat ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
        importer.filterMode = FilterMode.Point;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.mipmapEnabled = false;
        importer.alphaIsTransparency = true;
        importer.SaveAndReimport();
    }

    // THE PAINTED DECORATION

    private static bool Counts(Component c) {
        if (c == null) return false;
        if (c is Collider2D or Camera or Canvas or AudioSource or Tilemap or Grid) return true;
        if (c is not MonoBehaviour) return false;
        string kind = c.GetType().Name;
        return c is not Light2D && !Looks.Contains(kind);
    }

    // The map holds many pieces that have nothing to do with it.
    private static bool Holds(Component c) => Counts(c) && c.GetComponent<Grid>() == null && c.GetComponent<Tilemap>() == null;

    private static int Strip() {
        int n = 0;
        foreach (TerrainSkin skin in Object.FindObjectsByType<TerrainSkin>(FindObjectsInactive.Include, FindObjectsSortMode.None)) Object.DestroyImmediate(skin);
        foreach (TilemapRenderer map in Object.FindObjectsByType<TilemapRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None)) map.enabled = false;
        GameObject old = GameObject.Find("Pixel");
        if (old != null) Object.DestroyImmediate(old);

        // A piece may go when neither it nor anything above it does something.
        var pieces = new List<Transform>();
        foreach (Renderer r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Include, FindObjectsSortMode.None)) pieces.Add(r.transform);
        foreach (Light2D l in Object.FindObjectsByType<Light2D>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (l.lightType != Light2D.LightType.Global) pieces.Add(l.transform);
        foreach (Transform t in pieces) {
            if (t == null || t.GetComponentsInParent<Component>(true).Any(Holds)) continue;
            if (t.GetComponentsInChildren<Component>(true).Any(Counts)) {
                foreach (Component c in t.GetComponents<Component>()) if (c is Renderer or Light2D) { Object.DestroyImmediate(c); n++; }
                continue;
            }
            // Only the outermost object of a prefab can be taken out.
            GameObject whole = PrefabUtility.IsPartOfPrefabInstance(t) ? PrefabUtility.GetOutermostPrefabInstanceRoot(t) : t.gameObject;
            if (whole.GetComponentsInChildren<Component>(true).Any(Counts)) continue;
            Object.DestroyImmediate(whole);
            n++;
        }
        // Groups that held nothing else.
        for (bool more = true; more;) {
            more = false;
            foreach (Transform t in Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
                if (t == null || t.childCount > 0 || PrefabUtility.IsPartOfPrefabInstance(t) || t.name.StartsWith("--") || t.parent == null) continue;
                Component[] all = t.GetComponents<Component>();
                if (all.Length > 1 && !all.All(c => c is Transform || c != null && Looks.Contains(c.GetType().Name))) continue;
                if (t.GetComponentsInParent<Component>(true).Any(Holds)) continue;
                Object.DestroyImmediate(t.gameObject);
                more = true;
            }
        }
        return n;
    }

    // THE NEW ONE

    private static void Compose(string name, Book book) {
        var plain = AssetDatabase.LoadAssetAtPath<Material>(Plain);
        Transform root = new GameObject("Pixel").transform;
        root.gameObject.AddComponent<PixelWorld>();
        Transform Group(string title) { Transform t = new GameObject(title).transform; t.SetParent(root, false); return t; }
        SpriteRenderer Picture(Transform parent, string title, string file, Vector2 at, int order) {
            var r = new GameObject(title).AddComponent<SpriteRenderer>();
            r.transform.SetParent(parent, false);
            r.transform.position = at;
            r.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(file);
            r.sharedMaterial = plain;
            r.sortingOrder = order;
            return r;
        }
        Transform ground = Group("Ground");
        foreach (Square s in book.squares) Picture(ground, s.name, Art + name + "/" + s.name + ".png", new Vector2(s.at[0], s.at[1]), -10);
        // Rooms drawn as places (Tools/art/pixel/places.py): the hall behind him with the light in it, and what grows in front of him.
        string list0 = "Tools/art/pixel/places_" + name + ".json";
        if (File.Exists(list0)) {
            Transform places = Group("Places");
            foreach (Place p in JsonUtility.FromJson<Places>(File.ReadAllText(list0)).places) Picture(places, p.name, Art + name + "/" + p.name + ".png", new Vector2(p.at[0], p.at[1]), p.order);
        }
        // What holds the platforms up: no stone hangs in the air by itself. Only pictures.
        string held = "Tools/art/pixel/supports_" + name + ".json";
        if (File.Exists(held)) {
            Transform holders = Group("Supports");
            foreach (Support s in JsonUtility.FromJson<Supports>(File.ReadAllText(held)).supports)
                foreach (Piece p in s.pieces) {
                    // A turned picture turns round its left edge.
                    SpriteRenderer r = Picture(holders, p.file, Art + name + "/" + p.file + ".png", new Vector2(p.at[0] + (p.flip ? p.size[0] : 0f), p.at[1]), -11);
                    r.flipX = p.flip;
                    if (!p.tiled) continue;
                    r.drawMode = SpriteDrawMode.Tiled;
                    r.size = new Vector2(p.size[0], p.size[1]);
                }
        }
        // Single things that belong to the story: a light far away, the first washing of the town.
        string more = "Tools/art/pixel/extras_" + name + ".json";
        if (File.Exists(more)) {
            Transform extras = Group("Extras");
            foreach (Extra e in JsonUtility.FromJson<Extras>(File.ReadAllText(more)).pieces) {
                SpriteRenderer r = Picture(extras, e.file, Art + name + "/" + e.file + ".png", new Vector2(e.at[0], e.at[1]), e.order);
                if (e.size != null && e.size.Length == 2) { r.drawMode = SpriteDrawMode.Tiled; r.size = new Vector2(e.size[0], e.size[1]); }
                if (e.follow != null && e.follow.Length == 2) MireAssets.Set(r.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(e.follow[0], e.follow[1]), "anchor", new Vector2(e.anchor[0], e.anchor[1]));
                if (e.frames == null || e.frames.Length < 2) continue;
                MireAssets.Set(r.gameObject.AddComponent<FarLight>(), "target", r, "each", e.seconds, "frames", e.frames.Select(f => (Object)AssetDatabase.LoadAssetAtPath<Sprite>(Art + name + "/" + f + ".png")).ToArray());
            }
        }
        // What lies deeper than any picture is one dark colour, a bit bigger than the region, behind the ground and before the air.
        // It is left out where there is a picture: those pictures are partly clear.
        var dark = new Color32((byte)book.dark[0], (byte)book.dark[1], (byte)book.dark[2], 255);
        var kept = new HashSetLike(book.squares.Select(s => (s.at[0], s.at[1])));
        float x0 = book.box[0], y0 = book.box[1], x1 = book.box[2], y1 = book.box[3];
        Sprite block = AssetDatabase.LoadAssetAtPath<Sprite>(Art + "dark.png");
        for (float y = y1; y > y0; y -= 32f)
            for (float x = x0; x < x1; x += 32f) {
                float high = Mathf.Min(32f, y - y0), wide = Mathf.Min(32f, x1 - x);
                if (kept.Has(x, y - high)) continue;
                SpriteRenderer b = Picture(ground, "Deep", Art + "dark.png", new Vector2(x, y - high), -10);
                b.color = dark;
                b.transform.localScale = new Vector3(wide, high, 1f);
            }

        var air = root.gameObject.AddComponent<PixelAir>();
        var so = new SerializedObject(air);
        SerializedProperty list = so.FindProperty("sheets");
        list.arraySize = book.back.Length;
        Transform sheets = Group("Air");
        for (int i = 0; i < book.back.Length; i++) {
            Sheet s = book.back[i];
            SpriteRenderer r = Picture(sheets, s.name, Art + name + "/" + s.name + ".png", Vector2.zero, -60 + i);
            r.drawMode = SpriteDrawMode.Tiled;
            // Wide enough to cover the view wherever the pattern has slid to.
            int times = Mathf.CeilToInt((40f + s.w / Dots) / (s.w / Dots)) + 1;
            r.size = new Vector2(times * s.w / Dots, s.h / Dots);
            SerializedProperty p = list.GetArrayElementAtIndex(i);
            p.FindPropertyRelative("picture").objectReferenceValue = r;
            p.FindPropertyRelative("follow").floatValue = s.follow;
            p.FindPropertyRelative("width").floatValue = s.w / Dots;
            p.FindPropertyRelative("height").floatValue = s.h / Dots;
            p.FindPropertyRelative("under").boolValue = s.set == "under";
        }
        var rooms = new List<Rect>();
        foreach (CameraRoomBounds r in Object.FindObjectsByType<CameraRoomBounds>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            if (book.under == null || !book.under.Contains(r.name)) continue;
            Bounds b = r.GetComponent<Collider2D>().bounds;
            // The eye may stand a little outside a small room.
            rooms.Add(new Rect(b.min.x - 1f, b.min.y - 1f, b.size.x + 2f, b.size.y + 2f));
        }
        SerializedProperty under = so.FindProperty("underRooms");
        under.arraySize = rooms.Count;
        for (int i = 0; i < rooms.Count; i++) under.GetArrayElementAtIndex(i).rectValue = rooms[i];
        so.FindProperty("bottom").floatValue = y0;
        so.FindProperty("top").floatValue = y1;
        so.ApplyModifiedPropertiesWithoutUndo();
        foreach (Drift d in book.drift ?? Array.Empty<Drift>()) Motes(root, d, plain);
    }

    // A dozen tuples need no real set.
    private class HashSetLike {
        private readonly List<(float x, float y)> all;
        public HashSetLike(IEnumerable<(float, float)> from) => all = from.Select(f => (f.Item1, f.Item2)).ToList();
        public bool Has(float x, float y) => all.Any(a => Mathf.Abs(a.x - x) < 0.1f && Mathf.Abs(a.y - y) < 0.1f);
    }

    // Ash, seeds, sparks: square dots that drift through the picture. They hang on the camera and live in the world.
    internal static void Motes(Transform root, Drift d, Material plain) {
        var ps = new GameObject("Drift " + d.colour).AddComponent<ParticleSystem>();
        ps.transform.SetParent(root, false);
        ps.gameObject.AddComponent<FollowsEye>();
        ParticleSystem.MainModule main = ps.main;
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.startLifetime = 9f;
        main.startSpeed = 0f;
        main.startSize = new ParticleSystem.MinMaxCurve(d.size / Dots, (d.size + 1f) / Dots);
        ColorUtility.TryParseHtmlString("#" + d.colour, out Color c);
        main.startColor = c;
        main.maxParticles = 400;
        main.prewarm = true;
        ParticleSystem.EmissionModule emission = ps.emission;
        emission.rateOverTime = d.count / 9f;
        ParticleSystem.ShapeModule shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Box;
        shape.scale = new Vector3(52f, 30f, 0.1f);
        ParticleSystem.VelocityOverLifetimeModule go = ps.velocityOverLifetime;
        go.enabled = true;
        go.space = ParticleSystemSimulationSpace.World;
        go.x = new ParticleSystem.MinMaxCurve(d.x * 0.5f, d.x * 1.5f);
        go.y = new ParticleSystem.MinMaxCurve(d.y * 0.6f, d.y * 1.4f);
        go.z = new ParticleSystem.MinMaxCurve(0f, 0f);
        ParticleSystem.NoiseModule noise = ps.noise;
        noise.enabled = true;
        noise.strength = 0.5f;
        noise.frequency = 0.25f;
        ParticleSystem.ColorOverLifetimeModule fade = ps.colorOverLifetime;
        fade.enabled = true;
        var g = new Gradient();
        g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.15f), new GradientAlphaKey(1f, 0.8f), new GradientAlphaKey(0f, 1f) });
        fade.color = g;
        var r = ps.GetComponent<ParticleSystemRenderer>();
        r.sharedMaterial = plain;
        r.sortingOrder = 40;
    }

    // THE EYE

    internal static void View() {
        foreach (Light2D day in Object.FindObjectsByType<Light2D>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            if (day.lightType != Light2D.LightType.Global) continue;
            day.color = Color.white;
            day.intensity = 1f;
            EditorUtility.SetDirty(day);
        }
        GameObject ui = GameObject.Find("UI Canvas");
        Transform volume = ui != null ? ui.transform.Find("Global Volume") : null;
        if (volume != null) volume.gameObject.SetActive(false);
        GameObject edge = GameObject.Find("Camera/Camera Bounds");
        foreach (CinemachineVirtualCamera eye in Object.FindObjectsByType<CinemachineVirtualCamera>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            eye.m_Lens.OrthographicSize = 11.25f;
            if (eye.GetComponent<CinemachinePixelPerfect>() == null) eye.gameObject.AddComponent<CinemachinePixelPerfect>();
            if (eye.GetComponent<PixelFrame>() == null && eye.name == "VCam_Gameplay") eye.gameObject.AddComponent<PixelFrame>();
            if (edge != null && eye.TryGetComponent(out CinemachineConfiner hold) && hold.m_BoundingShape2D == null) hold.m_BoundingShape2D = edge.GetComponent<PolygonCollider2D>();
            EditorUtility.SetDirty(eye);
        }
        foreach (Camera cam in Object.FindObjectsByType<Camera>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            cam.orthographic = true;
            cam.orthographicSize = 11.25f;
            if (!cam.TryGetComponent(out PixelPerfectCamera sharp)) sharp = cam.gameObject.AddComponent<PixelPerfectCamera>();
            sharp.assetsPPU = (int)Dots;
            sharp.refResolutionX = 640;
            sharp.refResolutionY = 360;
            sharp.gridSnapping = PixelPerfectCamera.GridSnapping.UpscaleRenderTexture;
        }
    }
}

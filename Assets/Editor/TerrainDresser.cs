using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Tilemaps;

// Puts a TerrainSkin on a tilemap, and fills the air and the floors around it. Every region uses it.
public static class TerrainDresser {
    private const string Folder = "Assets/Sprites/World/Skin/";
    private static Dictionary<string, Sprite> shapes;

    // After the last room is described: the tiles, the rooms and the colours are all known now.
    public static void Finish() => Object.FindFirstObjectByType<TerrainSkin>().Build();

    public static Dictionary<string, Sprite> Shapes => shapes != null && shapes.Count > 0 && shapes["skull"] != null ? shapes : shapes = ArtSheetImporter.Load(Folder + "Depth.png");

    [MenuItem("Ashenlum/World/Import ground art")]
    public static void Import() {
        shapes = ArtSheetImporter.Import(Folder + "Depth.png", "Tools/art/GroundDepth.json", 64f, 1.5f, false, true);
        foreach (string n in new[] { "Rock", "Edges", "EdgesAsh", "EdgesFrost", "EdgesInk", "EdgesSilver" }) {
            var t = (TextureImporter)AssetImporter.GetAtPath(Folder + n + ".png");
            t.textureType = n == "Rock" ? TextureImporterType.Sprite : TextureImporterType.Default;
            if (n == "Rock") {
                t.spriteImportMode = SpriteImportMode.Single;
                t.spritePixelsPerUnit = 128f;
                var s = new TextureImporterSettings();
                t.ReadTextureSettings(s);
                s.spriteMeshType = SpriteMeshType.FullRect;
                t.SetTextureSettings(s);
            }
            t.alphaIsTransparency = true;
            // The stone is drawn twice as fine as the screen shows it. Without smaller copies it would shimmer.
            t.mipmapEnabled = n == "Rock";
            t.wrapModeU = TextureWrapMode.Repeat;
            t.wrapModeV = n == "Rock" ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
            t.textureCompression = TextureImporterCompression.CompressedHQ;
            t.SaveAndReimport();
            Look(n);
        }
        Props();
        AssetDatabase.SaveAssets();
    }

    // The things he touches get their picture in the prefab, so every region changes at once.
    private static void Props() {
        void Edit(string path, System.Action<GameObject> change) {
            GameObject go = PrefabUtility.LoadPrefabContents(path);
            change(go);
            PrefabUtility.SaveAsPrefabAsset(go, path);
            PrefabUtility.UnloadPrefabContents(go);
        }
        void Pad(GameObject go, string shape, Vector2 at) {
            // The old frames swapped the picture on every hit; now the picture is squeezed instead.
            go.GetComponent<SpriteRenderer>().enabled = false;
            go.GetComponent<Animator>().enabled = false;
            Transform t = go.transform.Find("Look");
            if (t == null) { t = new GameObject("Look").transform; t.SetParent(go.transform, false); t.gameObject.AddComponent<SpriteRenderer>(); }
            t.localPosition = at;
            var sr = t.GetComponent<SpriteRenderer>();
            sr.sprite = shapes[shape];
            sr.sortingOrder = 4;
            MireAssets.Set(go.GetComponent<PogoTarget>(), "squash", t);
        }
        Edit("Assets/prefabs/Builds/pogohit.prefab", go => Pad(go, "hooklantern", new Vector2(-0.25f, 0.51f)));
        Edit("Assets/prefabs/Builds/Mushroom.prefab", go => Pad(go, "sporecap", new Vector2(0f, -5.55f)));
        Edit("Assets/prefabs/Builds/MoneyBox.prefab", go => {
            var stages = new Object[4];
            for (int i = 0; i < 4; i++) stages[i] = shapes["lumenrock_" + i];
            go.GetComponent<SpriteRenderer>().sprite = shapes["lumenrock_0"];
            go.transform.Find("Lumens").GetComponent<SpriteRenderer>().enabled = false;
            MireAssets.Set(go.GetComponent<BreakableMoneyBox>(), "stages", stages);
        });
        Edit("Assets/prefabs/Award.prefab", go => {
            foreach (SpriteRenderer sr in go.GetComponentsInChildren<SpriteRenderer>(true))
                if (sr.name == "Prize") { sr.sprite = shapes["plinth"]; sr.color = Color.white; }
        });
    }

    private static Material Look(string n) {
        string path = Folder + n + ".mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (m == null) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Ashenlum/Terrain Lit")), path);
        m.shader = Shader.Find("Ashenlum/Terrain Lit");
        m.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(Folder + n + ".png");
        EditorUtility.SetDirty(m);
        return m;
    }

    public static void Skin(Tilemap map, params (Rect area, Color tint)[] moods) => Skin(map, "Edges", moods);

    // "Edges" is moss, "EdgesAsh" is ash and rust.
    public static void Skin(Tilemap map, string edges, params (Rect area, Color tint)[] moods) {
        var skin = map.GetComponent<TerrainSkin>();
        if (skin == null) skin = map.gameObject.AddComponent<TerrainSkin>();
        map.GetComponent<TilemapRenderer>().enabled = false;
        MireAssets.Set(skin, "rock", Look("Rock"), "edges", Look(edges));
        var so = new SerializedObject(skin);
        SerializedProperty list = so.FindProperty("moods");
        so.FindProperty("backs").arraySize = 0;
        list.arraySize = moods.Length;
        for (int i = 0; i < moods.Length; i++) {
            list.GetArrayElementAtIndex(i).FindPropertyRelative("area").rectValue = moods[i].area;
            list.GetArrayElementAtIndex(i).FindPropertyRelative("tint").colorValue = moods[i].tint;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        skin.Build();
    }

    // THE AIR BEHIND A ROOM

    // Three depths of the same stone, each darker as it comes closer. 'extras' are landmarks: name,
    // x, y, scale. A room gets one at most, or none of them is a landmark.
    public static void Cave(Transform parent, Rect room, Color mood, int seed, int shafts, bool open, params (string shape, float x, float y, float scale)[] extras) {
        var r = new System.Random(seed);
        float R(float a, float b) => Mathf.Lerp(a, b, (float)r.NextDouble());
        Transform cave = new GameObject("Cave " + seed).transform;
        cave.SetParent(parent, false);

        // An open room keeps its sky.
        if (!open) {
            var so = new SerializedObject(Object.FindFirstObjectByType<TerrainSkin>());
            SerializedProperty backs = so.FindProperty("backs");
            SerializedProperty back = backs.GetArrayElementAtIndex(backs.arraySize++);
            back.FindPropertyRelative("area").rectValue = room;
            Color dim = mood * 0.75f; dim.a = 1f;
            back.FindPropertyRelative("tint").colorValue = dim;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        for (int layer = 0; layer < 2; layer++) {
            Transform t = new GameObject(layer == 0 ? "Far stone" : "Near stone").transform;
            t.SetParent(cave, false);
            t.position = room.center;
            MireAssets.Set(t.gameObject.AddComponent<ParallaxLayer>(), "follow", layer == 0 ? new Vector2(0.2f, 0.08f) : new Vector2(0.09f, 0.03f), "anchor", room.center);
            Color c = mood * (layer == 0 ? 0.95f : 0.62f);
            float gap = layer == 0 ? 5.5f : 11f;
            for (float x = room.xMin + R(0.5f, 3f); x < room.xMax - 1f; x += gap * R(0.7f, 1.4f)) {
                float tall = room.height * (layer == 0 ? R(0.3f, 0.75f) : R(0.2f, 0.5f));
                Stand(t, new[] { "spire_a", "spire_b", "spire_c" }[r.Next(3)], new Vector2(x, room.yMin - 1.5f), tall, -18 + layer * 3, c, r.Next(2) == 0, false);
                tall = room.height * (layer == 0 ? R(0.2f, 0.5f) : R(0.12f, 0.4f));
                x += R(1f, 3f);
                // Nothing hangs from the sky.
                if (open) continue;
                if (r.Next(3) == 0) Stand(t, r.Next(2) == 0 ? "roots_a" : "roots_b", new Vector2(x, room.yMax + 1f), tall * 1.3f, -18 + layer * 3, c, r.Next(2) == 0, false);
                else Stand(t, new[] { "spire_a", "spire_b", "spire_c" }[r.Next(3)], new Vector2(x, room.yMax + 1.5f), tall, -18 + layer * 3, c, r.Next(2) == 0, true);
            }
            if (layer == 0) foreach (var (shape, x, y, scale) in extras) Piece(t, Shapes[shape], new Vector2(x, y), -17, mood * 1.35f, scale, x % 2f > 1f);
        }
        for (int i = 0; i < shafts; i++) {
            float x = Mathf.Lerp(room.xMin, room.xMax, (i + R(0.3f, 0.7f)) / shafts);
            Color light = Color.Lerp(mood * 3f, Color.white, 0.35f);
            light.a = R(0.14f, 0.24f);
            SpriteRenderer sr = Piece(cave, Shapes["shaft"], new Vector2(x, room.yMax + (open ? 12f : 1f)), -13, light, 1f, r.Next(2) == 0);
            sr.sharedMaterial = MireAssets.Unlit;
            sr.transform.localScale = new Vector3(R(0.9f, 1.7f), (room.height + (open ? 13f : 2f)) / sr.sprite.bounds.size.y, 1f);
            sr.transform.localRotation = Quaternion.Euler(0f, 0f, R(-10f, 10f));
        }
    }

    private static void Stand(Transform parent, string shape, Vector2 at, float tall, int order, Color c, bool flip, bool hanging) {
        SpriteRenderer sr = Piece(parent, Shapes[shape], at, order, c, 1f, flip);
        float s = tall / sr.sprite.bounds.size.y;
        sr.transform.localScale = new Vector3(Mathf.Clamp(s, 0.7f, 1.6f), hanging ? -s : s, 1f);
    }

    private static SpriteRenderer Piece(Transform parent, Sprite sprite, Vector2 at, int order, Color c, float scale, bool flip) {
        var go = new GameObject(sprite.name);
        go.transform.SetParent(parent, false);
        go.transform.position = at;
        go.transform.localScale = new Vector3(scale, scale, 1f);
        SpriteRenderer sr = MireAssets.Renderer(go, sprite, order, null);
        c.a = c.a > 0.99f || order != -13 ? 1f : c.a;
        sr.color = c;
        sr.flipX = flip;
        return sr;
    }

    // THE FLOORS AND THE STONE

    // Boulders in the crook of a step, small growth in clumps, and bones closed into the rock.
    public static void Strew(Transform parent, Tilemap map, int seed, System.Func<Vector2, bool> skip, Color? stone = null) {
        // Another stone means another region: nothing green grows there.
        Color tint = stone ?? Color.white;
        var r = new System.Random(seed);
        BoundsInt b = map.cellBounds;
        bool Solid(int x, int y) => map.HasTile(new Vector3Int(x, y, 0));
        bool Buried(int x, int y, int n) { for (int dy = -n; dy <= n; dy++) for (int dx = -n; dx <= n; dx++) if (!b.Contains(new Vector3Int(x + dx, y + dy, b.zMin)) || !Solid(x + dx, y + dy)) return false; return true; }
        var bones = new List<Vector2>();
        for (int x = b.xMin + 8; x < b.xMax - 8; x++)
            for (int y = b.yMin + 4; y < b.yMax - 4; y++) {
                if (!Solid(x, y)) continue;
                if (!Solid(x, y + 1) && !Solid(x, y + 2)) {
                    var at = new Vector2(x + 0.5f, y + 1f);
                    if (skip(at)) continue;
                    bool left = Solid(x - 1, y + 1), right = Solid(x + 1, y + 1);
                    if ((left || right) && r.Next(3) > 0) Piece(parent, Shapes[r.Next(2) == 0 ? "stones_a" : "stones_b"], at + new Vector2(right ? -0.2f : 0.2f, -0.12f), -1, tint, 0.8f + (float)r.NextDouble() * 0.5f, right);
                    else if (Mathf.PerlinNoise(x * 0.23f + seed, y * 0.7f) > 0.56f && r.Next(3) == 0) Piece(parent, Shapes[(stone == null ? new[] { "fern", "fern", "stones_b", "shrooms", "stones_a" } : new[] { "stones_a", "stones_b", "stones_a", "stones_b", "stones_b" })[r.Next(5)]], at + new Vector2(0f, -0.08f), -1, tint, 0.55f + (float)r.NextDouble() * 0.45f, r.Next(2) == 0);
                }
                else if (r.Next(60) == 0 && Buried(x, y, 2) && !Buried(x, y, 4)) {
                    var at = new Vector2(x + 0.5f, y + 0.5f);
                    if (bones.Exists(o => (o - at).sqrMagnitude < 24f * 24f)) continue;
                    bones.Add(at);
                    SpriteRenderer sr = Piece(parent, Shapes[r.Next(2) == 0 ? "fossil_a" : "fossil_b"], at, 1, stone == null ? new Color(0.13f, 0.16f, 0.24f) : new Color(tint.r * 0.21f, tint.g * 0.155f, tint.b * 0.17f), 0.85f, r.Next(2) == 0);
                    sr.transform.localRotation = Quaternion.Euler(0f, 0f, r.Next(-35, 35));
                }
            }
    }
}

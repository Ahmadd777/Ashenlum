using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

// The parts every region is built from, so a new one is only its rooms, its colours and its rules.
// CinderBuilder came first and has its own copy; the Spires, the Archive and the Lake use this.
public static class RegionKit {
    public const int PlayerMask = 1 << 7, GroundMask = 1 << 3;

    public static string Name;
    public static Scene Scene;
    public static Tilemap Map;
    public static Transform Root, Scenery, Hazards, Sky;
    public static Dictionary<string, Sprite> Art, Far;
    public static Color Glow = Color.white;
    // How a loose platform hangs: names of the pieces on the scenery sheet.
    public static string Plate = "plat", Post = "post", Chain = "chain";

    private static TileBase tile;
    private static readonly List<(int a, int b, int top)> platforms = new();

    // Opens the scene, making it from the Mire's if it is new: the player, cameras and managers are wired there.
    public static void Begin(string name, string sheets, Color glow, Rect rock) {
        Name = name;
        Glow = glow;
        string path = $"Assets/Scenes/{name}.unity";
        if (AssetDatabase.LoadAssetAtPath<SceneAsset>(path) == null) AssetDatabase.CopyAsset("Assets/Scenes/Mire.unity", path);
        Scene = EditorSceneManager.OpenScene(path);
        Art = ArtSheetImporter.Load(sheets + "Scenery.png");
        Far = ArtSheetImporter.Load(sheets + "Far.png");
        // Everything on the top level that is not part of the shared set-up was made by a builder.
        foreach (GameObject go in Scene.GetRootGameObjects())
            if (go.name == "Mire" || go.name == "Region" || go.name.StartsWith("[") || go.name.StartsWith("Life")) Object.DestroyImmediate(go);
        Sky = GameObject.Find("Grid").transform.Find("Background");
        for (int i = Sky.childCount - 1; i >= 0; i--) Object.DestroyImmediate(Sky.GetChild(i).gameObject);

        Root = new GameObject("Region").transform;
        Scenery = Child(Root, "Scenery");
        Hazards = Child(Root, "Hazards");
        platforms.Clear();

        Map = GameObject.Find("Grid/Tilemap").GetComponent<Tilemap>();
        tile = AssetDatabase.LoadAssetAtPath<TileBase>("Assets/Sprites/Tilemap/Square.asset");
        Map.transform.position = Vector3.zero;
        Map.ClearAllTiles();
        Fill((int)rock.xMin, (int)rock.yMin, (int)rock.xMax, (int)rock.yMax);
    }

    public static void End(Vector2 player, params (string id, string title)[] rests) {
        GameObject.Find("Player").transform.position = player;
        EditorSceneManager.MarkSceneDirty(Scene);
        EditorSceneManager.SaveScene(Scene);

        var scenes = new List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
        if (!scenes.Exists(s => s.path == Scene.path)) {
            scenes.Add(new EditorBuildSettingsScene(Scene.path, true));
            EditorBuildSettings.scenes = scenes.ToArray();
        }
        var so = new SerializedObject(AssetDatabase.LoadAssetAtPath<CheckpointDirectory>("Assets/Data/Checkpoint Directory.asset"));
        SerializedProperty list = so.FindProperty("entries");
        foreach ((string id, string title) in rests) {
            int at = -1;
            for (int i = 0; i < list.arraySize; i++) if (list.GetArrayElementAtIndex(i).FindPropertyRelative("id").stringValue == id) at = i;
            if (at < 0) at = list.arraySize++;
            SerializedProperty e = list.GetArrayElementAtIndex(at);
            e.FindPropertyRelative("id").stringValue = id;
            e.FindPropertyRelative("displayName").stringValue = title;
            e.FindPropertyRelative("scene").stringValue = Name;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.SaveAssets();
        Debug.Log($"[{Name}] built and saved");
    }

    // THE GROUND

    public static void Fill(int x1, int y1, int x2, int y2) => Paint(x1, y1, x2, y2, tile);
    public static void Carve(int x1, int y1, int x2, int y2) => Paint(x1, y1, x2, y2, null);
    private static void Paint(int x1, int y1, int x2, int y2, TileBase t) {
        var area = new BoundsInt(x1, y1, 0, x2 - x1 + 1, y2 - y1 + 1, 1);
        var tiles = new TileBase[area.size.x * area.size.y];
        for (int i = 0; i < tiles.Length; i++) tiles[i] = t;
        Map.SetTilesBlock(area, tiles);
    }

    public static bool Solid(int x, int y) => Map.HasTile(new Vector3Int(x, y, 0));

    // A loose platform over the cells a to b, its top at 'top'.
    public static void Ledge(int a, int b, int top) => platforms.Add((a, b, top));

    // After the last Carve: gives the rock its body and its skin, then hangs the platforms.
    public static void Skin(string edges, Color surface, Color deep, params (Rect, Color)[] moods) => Skin(edges, surface, deep, 1f, moods);
    public static void Skin(string edges, Color surface, Color deep, float falloff, params (Rect, Color)[] moods) {
        Map.CompressBounds();
        TilemapDresser.RebuildCollision(Map);
        var skin = new SerializedObject(Map.GetComponent<TerrainSkin>());
        skin.FindProperty("surface").colorValue = surface;
        skin.FindProperty("deep").colorValue = deep;
        skin.FindProperty("falloff").floatValue = falloff;
        skin.ApplyModifiedPropertiesWithoutUndo();
        TerrainDresser.Skin(Map, edges, moods);
        foreach ((int a, int b, int top) in platforms) Platform(a, b, top);
    }

    private static void Platform(int a, int b, int top) {
        if (!Solid(a - 1, top - 1)) Hold(a, a + 0.6f, top);
        if (!Solid(b + 1, top - 1)) Hold(b, b + 0.4f, top);
        Slab(Scenery, a, b, top).name = $"Platform {a}-{b} at {top}";
    }

    public static SpriteRenderer Slab(Transform parent, int a, int b, int top) {
        int w = b - a + 1, best = w < 5 ? 4 : w < 8 ? 6 : 9;
        SpriteRenderer sr = Picture(parent, Art[Plate + "_" + best], new Vector2((a + b + 1) * 0.5f, top), 4, Color.white, 1f);
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        sr.transform.localScale = new Vector3((float)w / best, 1f, 1f);
        MireAssets.Box(sr.gameObject, new Vector2(0f, -0.5f), new Vector2(best, 1f), false);
        return sr;
    }

    // A post down to the floor if it is near, or a chain up to the roof: nothing floats.
    private static void Hold(int cell, float x, int top) {
        int y = top - 1;
        while (y > top - 8 && !Solid(cell, y)) y--;
        if (Solid(cell, y)) { Pole(Post, x, y + 1, top - 0.5f, -3); return; }
        y = top;
        while (y < top + 60 && !Solid(cell, y)) y++;
        if (Solid(cell, y)) Pole(Chain, x, top - 0.4f, y + 0.2f, -3);
    }

    public static SpriteRenderer Pole(string kind, float x, float bottom, float up, int order) {
        SpriteRenderer sr = Prop(kind, x, (bottom + up) * 0.5f, order);
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(sr.sprite.bounds.size.x, up - bottom);
        return sr;
    }

    // BEHIND EVERYTHING

    public static void Heaven(Color sky, Vector2 middle, Color all) {
        var s = GameObject.Find("BackgroundForLight").GetComponent<SpriteRenderer>();
        s.color = sky;
        s.transform.position = new Vector3(middle.x, middle.y, s.transform.position.z);
        foreach (Light2D l in Object.FindObjectsByType<Light2D>(FindObjectsSortMode.None))
            if (l.lightType == Light2D.LightType.Global) l.color = all;
    }

    // A strip of far things, repeated, with its own ground under it.
    public static void Strip(string name, Vector2 anchor, float follow, int order, Color color, float scale, float down, bool ground = true) {
        Transform t = Child(Sky, name);
        t.position = anchor + new Vector2(0f, down);
        MireAssets.Set(t.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(follow, 0.88f), "anchor", anchor);
        float w = Far[name].bounds.size.x * scale;
        for (int i = -3; i <= 3; i++) Picture(t, Far[name], new Vector2(i * w, 0f), order, color, scale);
        if (ground) Picture(t, MireAssets.Square, new Vector2(0f, -Far[name].bounds.extents.y * scale - 14.9f), order, color, 1f).transform.localScale = new Vector3(w * 7f, 30f, 1f);
    }

    // SMALL THINGS

    public static Transform Child(Transform parent, string name) {
        Transform t = new GameObject(name).transform;
        t.SetParent(parent, false);
        return t;
    }

    public static SpriteRenderer Picture(Transform parent, Sprite sprite, Vector2 at, int order, Color color, float scale) {
        var go = new GameObject(sprite.name);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = at;
        go.transform.localScale = new Vector3(scale, scale, 1f);
        SpriteRenderer sr = MireAssets.Renderer(go, sprite, order, null);
        sr.color = color;
        return sr;
    }

    public static SpriteRenderer Prop(string name, float x, float y, int order, float scale = 1f, bool flip = false) {
        SpriteRenderer sr = Picture(Scenery, Art[name], new Vector2(x, y), order, Color.white, scale);
        sr.flipX = flip;
        return sr;
    }

    public static Light2D Light(Transform parent, Vector2 at, float radius, float intensity) {
        Light2D l = MireAssets.Light(parent, "Light", at, radius, intensity);
        l.color = Glow;
        return l;
    }

    // Something that hangs from the roof on its line and moves a little.
    public static void Hang(string line, string thing, float x, float roof, float drop, float angle = 2f) {
        Transform t = Child(Scenery, "Hanging " + thing);
        t.position = new Vector3(x, roof, 0f);
        Pole(line, x, roof - drop, roof + 0.2f, -4).transform.SetParent(t, true);
        Prop(thing, x, roof - drop + 0.2f, -4).transform.SetParent(t, true);
        MireAssets.Set(t.gameObject.AddComponent<Sway>(), "angle", angle, "speed", 0.6f + x % 1.7f * 0.2f);
    }

    public static ParticleSystem Particles(Transform parent, string name, Vector3 at, Vector3 area, Color a, Color b, Vector2 size, Vector2 life, float rate, int order, int most = 160) {
        Transform t = Child(parent, name);
        t.position = at;
        var ps = t.gameObject.AddComponent<ParticleSystem>();
        ParticleSystem.MainModule main = ps.main;
        main.startLifetime = new ParticleSystem.MinMaxCurve(life.x, life.y);
        main.startSpeed = 0f;
        main.startSize = new ParticleSystem.MinMaxCurve(size.x, size.y);
        main.startColor = new ParticleSystem.MinMaxGradient(a, b);
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.maxParticles = most;
        ParticleSystem.EmissionModule emission = ps.emission;
        emission.rateOverTime = rate;
        ParticleSystem.ShapeModule shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Box;
        shape.scale = area;
        ParticleSystem.ColorOverLifetimeModule fade = ps.colorOverLifetime;
        fade.enabled = true;
        var g = new Gradient();
        g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.15f), new GradientAlphaKey(0.6f, 0.7f), new GradientAlphaKey(0f, 1f) });
        fade.color = g;
        var look = t.GetComponent<ParticleSystemRenderer>();
        look.sharedMaterial = MireAssets.Unlit;
        look.sortingOrder = order;
        return ps;
    }

    public static void Drift(ParticleSystem ps, Vector2 x, Vector2 y) {
        ParticleSystem.VelocityOverLifetimeModule v = ps.velocityOverLifetime;
        v.enabled = true;
        v.space = ParticleSystemSimulationSpace.World;
        v.x = new ParticleSystem.MinMaxCurve(x.x, x.y);
        v.y = new ParticleSystem.MinMaxCurve(y.x, y.y);
        v.z = new ParticleSystem.MinMaxCurve(0f, 0f);
    }

    // Dust, ash or sparks in the air of one room.
    public static void Motes(Rect r, Color a, Color b, Vector2 x, Vector2 y) {
        ParticleSystem ps = Particles(Scenery, "Motes", r.center, new Vector3(r.width, r.height, 0.1f), a, b, new Vector2(0.05f, 0.14f), new Vector2(3f, 7f), Mathf.Clamp(r.width * r.height / 90f, 2f, 16f), 7);
        ParticleSystem.MainModule main = ps.main;
        main.prewarm = true;
        Drift(ps, x, y);
    }

    // WHAT IS PLACED

    public static GameObject Prefab(string path, string id) {
        var asset = AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if (asset == null) { Debug.LogError("[RegionKit] missing " + path); return new GameObject("[Region] missing"); }
        var go = (GameObject)PrefabUtility.InstantiatePrefab(asset, Scene.IsValid() ? Scene : SceneManager.GetActiveScene());
        go.name = "[Region] " + id;
        return go;
    }

    public static void Door(string name, Vector2 at, string id, string to, string target, Vector2 offset, Vector2 size) {
        Transform t = Child(Root, name);
        t.position = at;
        MireAssets.Set(t.gameObject.AddComponent<SceneEntrance>(), "entranceId", id);
        MireAssets.Set(t.gameObject.AddComponent<SceneTransition>(), "sceneToLoad", to, "targetEntranceId", target);
        MireAssets.Box(t.gameObject, offset, size, true);
    }

    // At the top of the hierarchy on purpose: hits push away from the root's position.
    public static GameObject Enemy(string kind, string id, float x, float y) {
        GameObject go = Prefab($"Assets/prefabs/{kind}.prefab", id);
        go.transform.position = new Vector3(x, y + 0.03f, 0f);
        MireAssets.Set(go.GetComponentInChildren<PersistentObject>(true), "id", id, "persistenceType", (int)PersistenceType.Temporary);
        return go;
    }

    public static GameObject Money(string id, float x, float floor) {
        GameObject go = Prefab("Assets/prefabs/Builds/MoneyBox.prefab", id);
        var box = go.GetComponent<BoxCollider2D>();
        go.transform.position = new Vector3(x, floor - box.offset.y + box.size.y * 0.5f, 0f);
        MireAssets.Set(go.GetComponent<PersistentObject>(), "id", id);
        return go;
    }

    public static void Rest(string id, float x, float floor, bool free = false) {
        GameObject go = Prefab("Assets/prefabs/CheckpointRelated/Checkpoint.prefab", id);
        go.transform.position = new Vector3(x, floor + 4.25f, 0f);
        MireAssets.Set(go.GetComponent<CheckPoint>(), "checkpointEntranceId", id);
        if (free) MireAssets.Set(go.GetComponent<CheckPoint>(), "price", 0);
    }

    // How far a creature goes, and where it notices him.
    public static void Zone(GameObject creature, float[] ends) {
        if (ends == null || ends.Length != 2) return;
        CombatZone zone = creature.GetComponentInChildren<CombatZone>(true);
        float from = ends[0], to = ends[1];
        zone.pointA.position = new Vector3(from, zone.pointA.position.y, 0f);
        zone.pointB.position = new Vector3(to, zone.pointB.position.y, 0f);
        PrefabUtility.RecordPrefabInstancePropertyModifications(zone.pointA);
        PrefabUtility.RecordPrefabInstancePropertyModifications(zone.pointB);
    }

    // Where he wakes if he dies before he has found a fire here. Standing anywhere between the ends is enough.
    public static void Return(string id, float x, float floor, float[] ends) {
        Transform t = Child(Root, "Return " + id);
        t.position = new Vector3(x, floor + 1f, 0f);
        var box = t.gameObject.AddComponent<BoxCollider2D>();
        box.isTrigger = true;
        box.offset = new Vector2((ends[0] + ends[1]) * 0.5f - x, 0.5f);
        box.size = new Vector2(ends[1] - ends[0], 3f);
        // From here up to there, where the ground under it is not level.
        if (ends.Length == 4) { box.offset = new Vector2(box.offset.x, (ends[2] + ends[3]) * 0.5f - floor - 1f); box.size = new Vector2(box.size.x, ends[3] - ends[2]); }
        MireAssets.Set(t.gameObject.AddComponent<ReturnPoint>(), "pointId", id);
    }

    public static void Prize(string id, float x, float floor, string field, string asset) {
        GameObject go = Prefab("Assets/prefabs/Award.prefab", id);
        go.transform.position = new Vector3(x, floor + 2.16f, 0f);
        MireAssets.Set(go.GetComponent<Reward>(), "rewardId", id, field, AssetDatabase.LoadAssetAtPath<Object>(asset));
        // A thing of the wrong kind does not fit the slot, and Unity says nothing about it.
        if (new SerializedObject(go.GetComponent<Reward>()).FindProperty(field)?.objectReferenceValue == null)
            Debug.LogError($"[REGION] the prize {id} is empty: {asset} is no {field}");
    }

    public static void Cracked(string id, int a, int b, int top) {
        SpriteRenderer sr = Picture(Scenery, MireAssets.Scenery["cracked"], new Vector2((a + b + 1) * 0.5f, top), 5, Color.white, 1f);
        sr.name = "Cracked floor " + id;
        sr.gameObject.layer = LayerMask.NameToLayer("Ground");
        MireAssets.Box(sr.gameObject, new Vector2(0f, -0.8f), new Vector2(5f, 1.6f), false);
        MireAssets.Set(sr.gameObject.AddComponent<CrackedFloor>(), "floorId", id);
    }

    // Strikes once and puts the player back on the bank he came from. 'y' is the surface.
    public static GameObject Pit(string name, float a, float b, float y, int damage, Vector2 backLeft, Vector2 backRight) {
        Transform t = Child(Hazards, "Pit " + name);
        t.gameObject.layer = LayerMask.NameToLayer("Spike");
        t.position = new Vector3((a + b) * 0.5f, y, 0f);
        MireAssets.Box(t.gameObject, new Vector2(0f, -0.9f), new Vector2(b - a, 1.6f), true);
        var points = new Object[2];
        for (int i = 0; i < 2; i++) {
            Transform p = Child(t, i == 0 ? "Back left" : "Back right");
            p.position = (i == 0 ? backLeft : backRight) + Vector2.up * 1.25f;
            points[i] = p;
        }
        MireAssets.Set(t.gameObject.AddComponent<Spike>(), "damageAmount", damage, "points", points);
        return t.gameObject;
    }

    // A strip of spikes in the cells a to b, its floor at 'y'. It puts him back on the bank he came from.
    public static void Spikes(int a, int b, int y, float left, float right, float bank, float bankRight = -999f) {
        GameObject pit = Pit("Spikes " + a, a, b, y + 1f, 15, new Vector2(left, bank), new Vector2(right, bankRight < -900f ? bank : bankRight));
        SpriteRenderer sr = Prop("spikes", (a + b) * 0.5f, y - 0.05f, 3);
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(b - a, sr.sprite.bounds.size.y);
        sr.transform.SetParent(pit.transform, true);
    }

    // A lamp to strike. Lit ones are part of the building and nobody puts them out.
    public static OilLamp Oil(float x, float floor, bool lit = false, bool wakes = true, float radius = 7f) {
        SpriteRenderer sr = Prop("lamp", x, floor - 0.04f, -1);
        sr.name = "Oil lamp " + x;
        sr.gameObject.layer = LayerMask.NameToLayer("Breakable");
        MireAssets.Box(sr.gameObject, new Vector2(0f, 1.6f), new Vector2(1.6f, 3.2f), true);
        SpriteRenderer flame = Picture(sr.transform, Art["flame"], Vector2.zero, 0, Color.white, 1f);
        flame.sharedMaterial = MireAssets.Unlit;
        Light2D l = Light(sr.transform, new Vector2(0f, 2.8f), radius + 3f, 1.7f);
        l.color = new Color(1f, 0.8f, 0.5f);
        OilLamp lamp = sr.gameObject.AddComponent<OilLamp>();
        MireAssets.Set(lamp, "glow", l, "flame", flame, "radius", radius, "startsLit", lit, "wakes", wakes);
        return lamp;
    }

    // Steps that are only there in the Lantern's light.
    public static void MirrorStep(int a, int b, int top) {
        string plate = Plate;
        Plate = "mirror";
        SpriteRenderer sr = Slab(Hazards, a, b, top);
        Plate = plate;
        sr.name = $"Mirror step {a} at {top}";
        sr.sharedMaterial = MireAssets.Unlit;
        sr.gameObject.AddComponent<MirrorStep>();
    }

    // A boss's room: two edges, a gate at each side, and the trigger that shuts them.
    public static GameObject Arena(string bossId, string prefab, string music, float left, float right, float floor, float tall, float bossX, string gate, int gateTall, params string[] gifts) {
        var arena = new GameObject("[Region] Arena");
        Transform l = Child(arena.transform, "Left edge"), r = Child(arena.transform, "Right edge");
        l.position = new Vector3(left, floor, 0f);
        r.position = new Vector3(right, floor, 0f);
        GameObject boss = Prefab(prefab, bossId);
        boss.transform.position = new Vector3(bossX, floor, 0f);
        MireAssets.Set(boss.GetComponent<RegionBoss>(), "leftEdge", l, "rightEdge", r, "ceiling", floor + tall);

        var gates = new Object[2];
        for (int i = 0; i < 2; i++) {
            var g = new GameObject(i == 0 ? "Gate in" : "Gate out") { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(arena.transform, false);
            g.transform.position = new Vector3(i == 0 ? left - 1f : right + 1f, floor, 0f);
            SpriteRenderer sr = MireAssets.Renderer(g, Art[gate], 7, null);
            sr.transform.localScale = new Vector3(1f, gateTall / sr.sprite.bounds.size.y, 1f);
            MireAssets.Box(g, new Vector2(0f, sr.sprite.bounds.size.y * 0.5f), new Vector2(1.7f, sr.sprite.bounds.size.y), false);
            gates[i] = g;
        }
        var start = arena.AddComponent<BoxCollider2D>();
        start.isTrigger = true;
        start.size = new Vector2(2f, tall);
        start.offset = new Vector2(left + 5f, floor + tall * 0.5f);
        var rewards = new Object[gifts.Length];
        for (int i = 0; i < gifts.Length; i++) rewards[i] = AssetDatabase.LoadAssetAtPath<Object>(gifts[i]);
        MireAssets.Set(arena.AddComponent<RegionEncounter>(), "bossId", bossId, "boss", boss.GetComponent<RegionBoss>(), "gates", gates, "music", music, "gifts", rewards);
        return boss;
    }

    // CAMERA

    public static void Cameras(Rect all, params (string name, Rect area)[] list) {
        Transform rooms = GameObject.Find("RoomBounds").transform, first = rooms.GetChild(0);
        for (int i = rooms.childCount - 1; i > 0; i--) Object.DestroyImmediate(rooms.GetChild(i).gameObject);
        for (int i = 0; i < list.Length; i++) {
            Transform t = i == 0 ? first : Object.Instantiate(first.gameObject, rooms).transform;
            t.name = list[i].name;
            Rect r = list[i].area;
            t.position = r.center;
            var b = t.GetComponent<BoxCollider2D>();
            b.offset = Vector2.zero;
            // Held a little apart, so a player in a doorway is in one room and not in two.
            b.size = new Vector2(r.width - 1.1f, r.height);
            MireAssets.Set(t.GetComponent<CameraRoomBounds>(), "trackedYOffset", 3f, "lockX", false, "lockY", false);
        }
        GameObject.Find("Camera/Camera Bounds").GetComponent<PolygonCollider2D>().SetPath(0, new[] { all.min, new Vector2(all.xMax, all.yMin), all.max, new Vector2(all.xMin, all.yMax) });
    }
}

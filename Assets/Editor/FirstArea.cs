using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Tilemaps;

// The first area after it was played from New Game (Docs/study/first_play.md, 2026-12-31). Changes the scene that is there:
//   Shape()   the ground and what stands on it, then writes the shape down for the painter
//   then      py -3 world.py Emberfall      (in the project folder: Tools/art/pixel/world.py)
//   Paint()   the new picture, and the way down into the town
public static class FirstArea {
    private const string Path = "Assets/Scenes/Emberfall.unity";

    [MenuItem("Ashenlum/First area/1 Shape")]
    public static void Shape() {
        var scene = EditorSceneManager.OpenScene(Path);
        var map = GameObject.Find("Grid/Tilemap").GetComponent<Tilemap>();
        TileBase rock = map.GetTile(new Vector3Int(95, -8, 0)) ?? map.GetTile(new Vector3Int(120, -8, 0));

        // The hole he fell into without seeing it. Two steps he can see lead down instead.
        Fill(map, rock, 92, -10, 101, -7);
        Fill(map, rock, 92, -6, 95, 0);
        Fill(map, rock, 96, -6, 99, -3);
        // The way into the cave under the start. It held a giant, and the only way out was back to the beginning.
        Fill(map, rock, -19, -3, -10, -1);
        TilemapDresser.RebuildCollision(map);

        // One gift in this area, not two: only the sleeping bird asks for life.
        foreach (HungryLamp lamp in Object.FindObjectsByType<HungryLamp>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            var so = new SerializedObject(lamp);
            string id = so.FindProperty("lampId").stringValue;
            if (id == "ember_road") { Object.DestroyImmediate(lamp.gameObject); continue; }
            if (id != "ember_bird") continue;
            so.FindProperty("verb").stringValue = "Wake the bird";
            so.FindProperty("gift").objectReferenceValue = Lumen();
            so.FindProperty("gifts").intValue = 20;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
        foreach (LampSleeper roots in Object.FindObjectsByType<LampSleeper>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (new SerializedObject(roots).FindProperty("lampId").stringValue == "ember_road") Object.DestroyImmediate(roots.gameObject);
        foreach (string gone in new[] { "[Region] ember_harpy_1", "[Region] ember_kiwi_3", "[Region] ember_money_2" }) {
            GameObject go = GameObject.Find(gone);
            if (go != null) Object.DestroyImmediate(go);
        }

        // The first fire is free.
        Put("[Region] ember_checkpoint", "price", 0f);
        // The first bird sees him from far off and comes: a warning is only a lesson if it is seen.
        Put("[Region] ember_kiwi_1", "playerCheckRange", 14f);
        Ground("[Region] ember_kiwi_1", 42f, 26f, 56f);
        // The thorns throw him out at x 112. Whoever waits there must leave him time to stand up.
        Ground("[Region] ember_kiwi_2", 123f, 114f, 133f);

        GameObject keys = GameObject.Find("[Region] Controls Hint");
        if (keys.TryGetComponent(out ControlsHint page)) Object.DestroyImmediate(page);
        if (!keys.TryGetComponent(out Lessons _)) keys.AddComponent<Lessons>();

        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        PixelGeo.Write("Emberfall");
        Debug.Log("[FIRST] shaped");
    }

    // The hook, part 1 (Docs/Studio/Design/04_hook.md): her new price, and the two pictures over the whole screen no longer come. Can be run again.
    [MenuItem("Ashenlum/First area/4 Hook one")]
    public static void Hook() {
        var scene = EditorSceneManager.OpenScene(Path);
        foreach (HungryLamp lamp in Object.FindObjectsByType<HungryLamp>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (new SerializedObject(lamp).FindProperty("lampId").stringValue == "ember_bird") MireAssets.Set(lamp, "price", 70, "leaves", 30);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        const string canvas = "Assets/prefabs/UI/UI Canvas.prefab";
        GameObject ui = PrefabUtility.LoadPrefabContents(canvas);
        foreach (StabilityOverlay o in ui.GetComponentsInChildren<StabilityOverlay>(true)) MireAssets.Set(o, "midAlpha", 0f, "lowAlpha", 0f);
        PrefabUtility.SaveAsPrefabAsset(ui, canvas);
        PrefabUtility.UnloadPrefabContents(ui);
        Debug.Log("[FIRST] hook one");
    }

    // Design step 2 (Docs/Studio/Design/01_maps.md b, 02_foes.md g): who he is, where he goes, and why less life is worth something.
    // Foes first (PixelFoes.Build), then this, then world.py Emberfall ground, then Paint. Can be run again.
    [MenuItem("Ashenlum/First area/3 Step two")]
    public static void StepTwo() {
        Birds();
        var scene = EditorSceneManager.OpenScene(Path);
        var map = GameObject.Find("Grid/Tilemap").GetComponent<Tilemap>();
        TileBase rock = map.GetTile(new Vector3Int(95, -8, 0)) ?? map.GetTile(new Vector3Int(120, -8, 0));

        // The thorns: a longer bank to land on, a stone lip that stops a runner, and they lie where he can see them.
        Fill(map, rock, 104, -9, 106, -7);
        Fill(map, rock, 107, -9, 110, -8);
        Fill(map, rock, 106, -6, 106, -6);
        // A rim before the shaft: nobody is pushed in, and it looks like a well and not like a trap.
        Fill(map, rock, 174, -6, 175, -5);
        // Past the shaft there was a ledge with nothing on it, and a long jump ended there: now it is a wall, and he drops in (01_maps.md E-a2).
        Fill(map, rock, 184, -6, 188, 9);
        TilemapDresser.RebuildCollision(map);
        foreach (Transform t in Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (t != null && t.name.StartsWith("Platform 105-109")) Object.DestroyImmediate(t.gameObject);
        foreach (Spike bed in Object.FindObjectsByType<Spike>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (bed.name is "Pit Spikes 104" or "Pit Spikes 107") Thorns(bed);

        // One bird, seen from far, whose first blow is warned of even for a runner.
        MireAssets.Set(Brain("[Region] ember_kiwi_1"), "playerCheckRange", 14f, "firstWarnRange", 9f);
        Ground("[Region] ember_kiwi_2", 126f, 118f, 133f);
        Walk("[Region] ember_kiwi_2", 124f, 131f);
        // The same bird once more, behind the roots: now it falls in one opening.
        if (GameObject.Find("[Region] ember_kiwi_4") == null) RegionKit.Enemy("Enemies/Scavenger/Scavenger", "ember_kiwi_4", 171f, -4.8f);
        Ground("[Region] ember_kiwi_4", 171f, 166f, 173f);
        Walk("[Region] ember_kiwi_4", 166f, 173f);
        Transform pigeon = GameObject.Find("[Region] ember_pigeon_1").transform;
        pigeon.position = new Vector3(80f, 13f, 0f);
        Walk("[Region] ember_pigeon_1", 76f, 84f);

        foreach (HungryLamp lamp in Object.FindObjectsByType<HungryLamp>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            if (new SerializedObject(lamp).FindProperty("lampId").stringValue != "ember_bird") continue;
            MireAssets.Set(lamp, "price", 70, "leaves", 30);
            Sleeper(lamp);
            // As far as the roots: her words stand over her while he strikes them.
            var reach = lamp.GetComponent<BoxCollider2D>();
            reach.size = new Vector2(11f, 4.6f);
            reach.offset = new Vector2(1.5f, 2.3f);
        }
        foreach (LampSleeper roots in Object.FindObjectsByType<LampSleeper>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            if (roots.transform.position.x < 100f || new SerializedObject(roots).FindProperty("lampId").stringValue != "ember_bird") continue;
            MireAssets.Set(roots, "byBlow", true);
            var wall = roots.GetComponent<BoxCollider2D>();
            // At her side: sixteen units away nobody saw that the blow and the bird belong together.
            const float tall = 17.5f;
            roots.transform.position = new Vector3(154f, -6f, 0f);
            wall.size = new Vector2(2f, tall);
            wall.offset = new Vector2(0f, tall * 0.5f);
            MireAssets.Set(roots, "hotFrames", Shots("gate_hot_", 2, new Vector2(0.49479166f, 1f)), "dust", Shots("dust_", 4, new Vector2(0.8667f, 0.5f)));
            foreach (SpriteRenderer look in roots.GetComponentsInChildren<SpriteRenderer>(true)) {
                // Behind him: he stood hidden in it while he struck.
                look.sortingOrder = -1;
                look.size = new Vector2(look.size.x, tall);
                look.transform.localPosition = new Vector3(0f, tall, 0f);
            }
            Transform skin = roots.transform.Find("Skin");
            if (skin == null) { skin = new GameObject("Skin").transform; skin.SetParent(roots.transform, false); skin.gameObject.AddComponent<BoxCollider2D>(); }
            skin.gameObject.layer = LayerMask.NameToLayer("Breakable");
            var box = skin.GetComponent<BoxCollider2D>();
            box.isTrigger = true;
            box.offset = wall.offset;
            box.size = wall.size + new Vector2(0.3f, 0f);
        }
        var fire = GameObject.Find("[Region] ember_checkpoint").GetComponent<CheckPoint>();
        MireAssets.Set(fire, "price", 0, "lightFirst", true);
        PrefabUtility.RecordPrefabInstancePropertyModifications(fire);

        Transform region = GameObject.Find("Region").transform;
        Old(region);
        // Warm light out of the well: a hole with light in it is a way.
        Transform well = Fresh(region, "Light from below");
        MireAssets.Light(well, "Light", new Vector2(179.5f, -14f), 9f, 1.6f).color = new Color(0.95f, 0.72f, 0.35f);
        Transform told = Fresh(region, "Hook told");
        MireAssets.Set(told.gameObject.AddComponent<HookTold>(), "bird", GameObject.Find("[Region] ember_kiwi_4").GetComponentInChildren<EnemyState>(true));

        // The list lies in the scene, so the new words have to be put there.
        var so = new SerializedObject(GameObject.Find("[Region] Controls Hint").GetComponent<Lessons>());
        SerializedProperty road = so.FindProperty("road");
        for (int i = 0; i < road.arraySize; i++) {
            SerializedProperty l = road.GetArrayElementAtIndex(i);
            if (l.FindPropertyRelative("id").stringValue == "lesson_strike") l.FindPropertyRelative("at").vector2Value = new Vector2(40f, 9.5f);
            if (l.FindPropertyRelative("id").stringValue == "lesson_down") { l.FindPropertyRelative("after").stringValue = "hook_seen"; l.FindPropertyRelative("words").stringValue = "Jump in."; }
        }
        so.ApplyModifiedPropertiesWithoutUndo();

        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        PixelGeo.Write("Emberfall");
        Debug.Log("[FIRST] step two is in");
    }

    private static void Birds() {
        void Change(string path, System.Action<GameObject> how) {
            GameObject root = PrefabUtility.LoadPrefabContents(path);
            how(root);
            PrefabUtility.SaveAsPrefabAsset(root, path);
            PrefabUtility.UnloadPrefabContents(root);
        }
        T One<T>(GameObject root) where T : Component => root.GetComponentInChildren<T>(true);
        Change("Assets/prefabs/Enemies/Scavenger/Scavenger.prefab", r => {
            MireAssets.Set(One<EnemyHealth>(r), "hp", 15, "knockbackStrength", 0f);
            // One button must not win: a beak that misses sticks in the floor, one that hits is free at once.
            if (r.GetComponentInChildren<StuckBeak>(true) == null) One<BasicEnemyAttack>(r).gameObject.AddComponent<StuckBeak>();
            MireAssets.Set(One<BasicEnemyAI>(r), "playerStopCheckRange", 3.4f, "playerCheckRange", 14f);
            MireAssets.Set(One<BasicEnemyAttack>(r), "attackCooldown", 2.3f, "lungeForce", 1.5f);
            foreach (EnemyHitbox h in r.GetComponentsInChildren<EnemyHitbox>(true)) if (h.name == "BodyHit") MireAssets.Set(h, "push", true);
        });
        Change("Assets/prefabs/Enemies/Pegion/Pegion.prefab", r => {
            MireAssets.Set(One<EnemyHealth>(r), "hp", 2);
            MireAssets.Set(One<FlyingEnemyAI>(r), "chaseSpeed", 9f, "recoverSpeed", 8f, "recoverDuration", 1f);
            foreach (EnemyHitbox h in r.GetComponentsInChildren<EnemyHitbox>(true)) MireAssets.Set(h, "damage", h.name == "BodyHit" ? 6 : 12);
        });
    }

    private static BasicEnemyAI Brain(string bird) => GameObject.Find(bird).GetComponentInChildren<BasicEnemyAI>(true);

    // Between which two points it goes to and fro.
    private static void Walk(string bird, float from, float to) {
        foreach (MonoBehaviour m in GameObject.Find(bird).GetComponentsInChildren<MonoBehaviour>(true)) {
            if (m is not (BasicEnemyAI or FlyingEnemyAI)) continue;
            var so = new SerializedObject(m);
            string first = m is FlyingEnemyAI ? "patrolPointA" : "pointA", second = m is FlyingEnemyAI ? "patrolPointB" : "pointB";
            if (so.FindProperty(first)?.objectReferenceValue is not Transform a || so.FindProperty(second)?.objectReferenceValue is not Transform b) { Debug.LogError("[FIRST] " + bird + " has no points to walk between"); return; }
            a.position = new Vector3(from, m.transform.position.y, 0f);
            b.position = new Vector3(to, m.transform.position.y, 0f);
            PrefabUtility.RecordPrefabInstancePropertyModifications(a);
            PrefabUtility.RecordPrefabInstancePropertyModifications(b);
        }
    }

    private static Transform Fresh(Transform parent, string name) {
        Transform old = parent.Find(name);
        if (old != null) Object.DestroyImmediate(old.gameObject);
        return RegionKit.Child(parent, name);
    }

    private static Sprite World(string file) {
        string path = "Assets/Sprites/Pixel/World/Emberfall/" + file + ".png";
        AssetDatabase.ImportAsset(path);
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        if (importer.spritePixelsPerUnit != 16f) PixelWorldBuilder.Sharp(importer, SpriteAlignment.BottomLeft);
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    private static void Thorns(Spike bed) {
        bed.name = "Pit Spikes 107";
        bed.transform.position = new Vector3(109f, -6f, 0f);
        foreach (BoxCollider2D box in bed.GetComponents<BoxCollider2D>()) { box.offset = new Vector2(0f, -0.1f); box.size = new Vector2(4f, 1.6f); }
        SerializedProperty points = new SerializedObject(bed).FindProperty("points");
        for (int i = 0; i < points.arraySize; i++) ((Transform)points.GetArrayElementAtIndex(i).objectReferenceValue).position = new Vector3(i == 0 ? 104.5f : 112.5f, -4.75f, 0f);
        foreach (SpriteRenderer old in bed.GetComponentsInChildren<SpriteRenderer>(true)) Object.DestroyImmediate(old.gameObject == bed.gameObject ? old : old.gameObject);
        var r = new GameObject("Thorns").AddComponent<SpriteRenderer>();
        r.transform.SetParent(bed.transform, false);
        r.transform.position = new Vector3(107f, -7f, 0f);
        r.sprite = World("thorns");
        r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        r.sortingOrder = 3;
    }

    [System.Serializable] private class Turn { public string sheet, name; public bool loop; public string[] frames; public int[] ms; }
    [System.Serializable] private class Turns { public Turn[] items; }

    private static TimedClips Alive(GameObject go, SpriteRenderer target, string sheet, string first) {
        const string notes = "Tools/art/pixel/sheets/people/";
        string png = "Assets/Sprites/Pixel/People/" + sheet + ".png";
        AssetDatabase.ImportAsset(png);
        ArtSheetImporter.Import(png, notes + sheet + ".json", 16f);
        PixelThings.Sharp((TextureImporter)AssetImporter.GetAtPath(png));
        var art = ArtSheetImporter.Load(png);
        var clips = go.TryGetComponent(out TimedClips had) ? had : go.AddComponent<TimedClips>();
        var so = new SerializedObject(clips);
        so.FindProperty("target").objectReferenceValue = target;
        so.FindProperty("first").stringValue = first;
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = 0;
        foreach (Turn t in JsonUtility.FromJson<Turns>(System.IO.File.ReadAllText(notes + "Clips.json")).items) {
            if (t.sheet != sheet) continue;
            SerializedProperty c = list.GetArrayElementAtIndex(list.arraySize++);
            c.FindPropertyRelative("name").stringValue = t.name;
            c.FindPropertyRelative("loop").boolValue = t.loop;
            SerializedProperty frames = c.FindPropertyRelative("frames"), ms = c.FindPropertyRelative("ms");
            frames.arraySize = ms.arraySize = t.frames.Length;
            for (int i = 0; i < t.frames.Length; i++) {
                frames.GetArrayElementAtIndex(i).objectReferenceValue = art[t.frames[i]];
                ms.GetArrayElementAtIndex(i).intValue = t.ms[i];
            }
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        target.sprite = art[sheet == "OldBird" ? "frozen" : "sleeper"];
        target.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        return clips;
    }

    // The bird that is given life. It keeps its place and its size; its range was measured in the old scale.
    private static void Sleeper(HungryLamp lamp) {
        var r = lamp.GetComponent<SpriteRenderer>();
        TimedClips clips = Alive(lamp.gameObject, r, "SleepingBird", "sleep");
        if (!lamp.TryGetComponent(out SleepingBird bird)) bird = lamp.gameObject.AddComponent<SleepingBird>();
        // Exactly one: at 1.15 her dots were bigger than all others.
        lamp.transform.localScale = Vector3.one;
        lamp.transform.position = new Vector3(147f, -6f, 0f);
        if (!lamp.TryGetComponent(out SleeperBreath breath)) breath = lamp.gameObject.AddComponent<SleeperBreath>();
        MireAssets.Set(breath, "breath", AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Sound/Effects/SleeperBreath_1.wav"));

        // Under her and not beside her: the painter empties "Scenery" of everything it did not hang there itself.
        Transform floor = Fresh(lamp.transform, "Floor root");
        floor.position = new Vector3(148.5f, -6.125f, 0f);
        var root = floor.gameObject.AddComponent<SpriteRenderer>();
        root.sharedMaterial = r.sharedMaterial;
        root.sortingOrder = 0;
        root.sprite = (Sprite)Shots("root_cold", 0, Vector2.zero)[0];
        MireAssets.Set(bird, "clips", clips, "breath", breath, "root", root, "cold", root.sprite, "heat", Shots("root_heat_", 4, Vector2.zero), "hot", Shots("root_hot_", 2, Vector2.zero));
        // The colour is in the pictures now.
        MireAssets.Set(lamp, "sprite", null);
        r.color = Color.white;
        Debug.Log("[FIRST] the sleeping bird stands at " + lamp.transform.position + " in the size " + lamp.transform.lossyScale);
    }

    // Pictures of Docs/Studio/Art/samer/roots, each a whole file.
    private static Object[] Shots(string name, int n, Vector2 pivot) {
        var all = new Object[Mathf.Max(1, n)];
        for (int i = 0; i < all.Length; i++) {
            string path = "Assets/Sprites/Pixel/World/Emberfall/" + name + (n > 0 ? i.ToString() : "") + ".png";
            PixelThings.Whole(path, 16f, pivot);
            all[i] = AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }
        return all;
    }

    private static void Old(Transform region) {
        const string file = "Assets/Data/Dialogue/OldBird.asset";
        System.IO.Directory.CreateDirectory("Assets/Data/Dialogue");
        var words = AssetDatabase.LoadAssetAtPath<Conversation>(file);
        if (words == null) { words = ScriptableObject.CreateInstance<Conversation>(); AssetDatabase.CreateAsset(words, file); }
        words.speakerName = "Old Bird";
        words.voice = SoundId.VoiceOld;
        words.sentences = new[] { "The King took our fire.", "Bring it back, or your daughter freezes." };
        EditorUtility.SetDirty(words);

        Transform t = Fresh(region, "Old Bird");
        t.position = new Vector3(66f, 5f, 0f);
        var box = t.gameObject.AddComponent<BoxCollider2D>();
        box.isTrigger = true;
        // Only on her far side: nearer the fire the same key is the fire's.
        box.offset = new Vector2(2f, 1.25f);
        box.size = new Vector2(2.6f, 2.5f);
        var prompt = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/UI/InteractPrompt.prefab"), t);
        prompt.transform.localPosition = new Vector3(0f, 3.6f, 0f);
        var r = new GameObject("Picture").AddComponent<SpriteRenderer>();
        r.transform.SetParent(t, false);
        r.transform.localPosition = new Vector3(0f, 13f / 16f, 0f);
        r.flipX = true;
        r.sortingOrder = 2;
        TimedClips clips = Alive(t.gameObject, r, "OldBird", "habit");
        MireAssets.Set(t.gameObject.AddComponent<OldBird>(), "clips", clips, "words", words);
    }

    [MenuItem("Ashenlum/First area/2 Paint")]
    public static void Paint() {
        PixelHud.Build();
        PixelWorldBuilder.Build("Emberfall");
        ThroatBuilder.FromEmberfall();
        Debug.Log("[FIRST] painted");
    }

    private static void Fill(Tilemap map, TileBase tile, int x0, int y0, int x1, int y1) {
        for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) map.SetTile(new Vector3Int(x, y, 0), tile);
    }

    // Where it stands, and how far it goes to look for him.
    private static void Ground(string bird, float x, float from, float to) {
        Transform t = GameObject.Find(bird).transform;
        t.position = new Vector3(x, t.position.y, t.position.z);
        CombatZone zone = t.GetComponentInChildren<CombatZone>(true);
        zone.pointA.position = new Vector3(from, t.position.y, 0f);
        zone.pointB.position = new Vector3(to, t.position.y, 0f);
        PrefabUtility.RecordPrefabInstancePropertyModifications(t);
        PrefabUtility.RecordPrefabInstancePropertyModifications(zone.pointA);
        PrefabUtility.RecordPrefabInstancePropertyModifications(zone.pointB);
    }

    private static Object Lumen() {
        var dropper = GameObject.Find("[Region] ember_kiwi_1").GetComponentInChildren<LumenDropper>(true);
        return new SerializedObject(dropper).FindProperty("lumenPrefab").objectReferenceValue;
    }

    private static void Put(string thing, string field, float value) {
        GameObject go = GameObject.Find(thing);
        if (go == null) { Debug.LogError("[FIRST] nothing is called " + thing); return; }
        foreach (MonoBehaviour m in go.GetComponentsInChildren<MonoBehaviour>(true)) {
            if (m == null) continue;
            var so = new SerializedObject(m);
            SerializedProperty p = so.FindProperty(field);
            if (p == null) continue;
            if (p.propertyType == SerializedPropertyType.Integer) p.intValue = (int)value; else p.floatValue = value;
            so.ApplyModifiedProperties();
            return;
        }
        Debug.LogError("[FIRST] " + thing + " has no " + field);
    }
}

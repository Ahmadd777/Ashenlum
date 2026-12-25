using System.Collections.Generic;
using System.IO;
using Cinemachine;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.Tilemaps;

// The first room in dots (Docs/study/pixel.md), as a scene of its own: the real hero, the real enemy code, new pictures.
// The game does not know it: it is not in the build and no door leads here. Pictures: Tools/art/pixel, brought over by unity.py.
public static class PixelRoomBuilder {
    private const string Sheets = "Assets/Sprites/Pixel/", Hero = "Assets/Resources/Pixel/", Path = "Assets/Scenes/PixelRoom.unity";
    private const string Foe = "Assets/prefabs/Enemies/Mourner.prefab", Skin = "Assets/mats/PixelFoe.mat", Plain = "Assets/mats/Pixel.mat", Glow = "Assets/mats/PixelLight.mat";
    private const float Dots = PixelWorld.DotsPerUnit;

    [MenuItem("Ashenlum/Pixel room/1 Import the pictures")]
    public static void Import() {
        foreach (string sheet in new[] { Hero + "Hero", Hero + "HeroHot", Hero + "Hit", Sheets + "Mourner", Sheets + "Fx" }) {
            ArtSheetImporter.Import(sheet + ".png", "Tools/art/pixel/" + System.IO.Path.GetFileName(sheet) + ".json", Dots);
            Sharp((TextureImporter)AssetImporter.GetAtPath(sheet + ".png"));
        }
        foreach (string file in Directory.GetFiles(Sheets, "*.png")) {
            string name = System.IO.Path.GetFileNameWithoutExtension(file);
            if (!name.StartsWith("Room_") && !name.StartsWith("Light_")) continue;
            var importer = (TextureImporter)AssetImporter.GetAtPath(Sheets + name + ".png");
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = SpriteImportMode.Single;
            importer.spritePixelsPerUnit = Dots;
            importer.maxTextureSize = 8192;
            var how = new TextureImporterSettings();
            importer.ReadTextureSettings(how);
            how.spriteMeshType = SpriteMeshType.FullRect;
            how.spriteAlignment = (int)(name.StartsWith("Room_") ? SpriteAlignment.BottomLeft : SpriteAlignment.Center);
            importer.SetTextureSettings(how);
            Sharp(importer);
        }
        Debug.Log("[PIXEL] pictures in");
    }

    // Every dot stays the colour it was given.
    private static void Sharp(TextureImporter importer) {
        importer.filterMode = FilterMode.Point;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.mipmapEnabled = false;
        importer.alphaIsTransparency = true;
        importer.SaveAndReimport();
    }

    [MenuItem("Ashenlum/Pixel room/2 Build the Mourner")]
    public static void BuildFoe() {
        Dictionary<string, Sprite> art = ArtSheetImporter.Load(Sheets + "Mourner.png");
        if (AssetDatabase.LoadAssetAtPath<Material>(Skin) == null) AssetDatabase.CopyAsset("Assets/mats/ScavengerLit.mat", Skin);
        var skin = AssetDatabase.LoadAssetAtPath<Material>(Skin);
        skin.SetFloat("_Own", 1f);
        skin.SetFloat("_EdgeLight", 0f);
        EditorUtility.SetDirty(skin);

        AnimationClip Clip(string name, bool loop, float last, params (string picture, float at)[] keys) {
            string path = Sheets + "Mourner" + name + ".anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (clip == null) AssetDatabase.CreateAsset(clip = new AnimationClip(), path);
            clip.frameRate = 100f;
            var frames = new ObjectReferenceKeyframe[keys.Length + 1];
            for (int i = 0; i < keys.Length; i++) frames[i] = new ObjectReferenceKeyframe { time = keys[i].at, value = art[keys[i].picture] };
            frames[keys.Length] = new ObjectReferenceKeyframe { time = last, value = art[keys[^1].picture] };
            AnimationUtility.SetObjectReferenceCurve(clip, EditorCurveBinding.PPtrCurve("", typeof(SpriteRenderer), "m_Sprite"), frames);
            AnimationClipSettings set = AnimationUtility.GetAnimationClipSettings(clip);
            set.loopTime = loop;
            AnimationUtility.SetAnimationClipSettings(clip, set);
            EditorUtility.SetDirty(clip);
            return clip;
        }
        // One round of its steps is 40 dots long.
        AnimationClip Steps(string name, float speed) {
            float each = 40f / Dots / speed / 8f;
            var keys = new (string, float)[8];
            for (int i = 0; i < 8; i++) keys[i] = ("walk_" + i, i * each);
            return Clip(name, true, 8 * each, keys);
        }
        const float Stroll = 1.4f, Hunt = 2.3f;
        var clips = new Dictionary<string, AnimationClip> {
            ["Walk"] = Steps("Walk", Stroll),
            ["Chase"] = Steps("Chase", Hunt),
            ["Prepare"] = Clip("Prepare", false, 0.6f, ("strike_0", 0f), ("strike_1", 0.09f), ("strike_2", 0.22f), ("strike_1", 0.38f)),
            ["attack"] = Clip("Strike", false, 0.75f, ("strike_4", 0f), ("strike_5", 0.05f), ("strike_6", 0.11f), ("strike_7", 0.42f), ("walk_0", 0.55f)),
        };
        string mindPath = Sheets + "Mourner.controller";
        if (AssetDatabase.LoadAssetAtPath<AnimatorController>(mindPath) == null) AssetDatabase.CopyAsset("Assets/Sprites/Enemies/Kiwi/Kiwi.controller", mindPath);
        var mind = AssetDatabase.LoadAssetAtPath<AnimatorController>(mindPath);
        foreach (ChildAnimatorState s in mind.layers[0].stateMachine.states) { s.state.motion = clips[s.state.name]; s.state.speed = 1f; }
        EditorUtility.SetDirty(mind);
        AssetDatabase.SaveAssets();

        GameObject root = PrefabUtility.LoadPrefabContents("Assets/prefabs/Enemies/Kiwi/Kiwi.prefab");
        root.name = "Mourner";
        GameObject bird = root.GetComponentInChildren<EnemyHealth>(true).gameObject;
        bird.name = "Mourner";
        var sr = bird.GetComponent<SpriteRenderer>();
        sr.sprite = art["walk_0"];
        sr.sharedMaterial = skin;
        bird.GetComponent<Animator>().runtimeAnimatorController = mind;
        // The pictures stand on their feet, so the middle of its box is half its height up.
        void Area(string name, Vector2 middle, Vector2 size) {
            foreach (BoxCollider2D c in root.GetComponentsInChildren<BoxCollider2D>(true)) {
                if (c.name != name) continue;
                c.offset = middle - (c.gameObject == bird ? Vector2.zero : (Vector2)c.transform.localPosition);
                c.size = size;
            }
        }
        Area("Mourner", new Vector2(0f, 1.4f), new Vector2(1.5f, 2.8f));
        Area("BodyHit", new Vector2(0f, 1.4f), new Vector2(1.6f, 2.7f));
        // The arc of the hook: from over its head to the floor in front of it.
        Area("AttackPointRight", new Vector2(2.9f, 1.7f), new Vector2(3.8f, 3.4f));
        Area("AttackPointLeft", new Vector2(-2.9f, 1.7f), new Vector2(3.8f, 3.4f));
        // Bent over, it can be hit where it is seen: the hump and the hanging head as well as the legs.
        var turning = new GameObject("Turning");
        turning.transform.SetParent(bird.transform, false);
        MireAssets.Set(turning.AddComponent<FollowsFacing>(), "sprite", sr);
        var head = new GameObject("Head") { layer = bird.layer };
        head.transform.SetParent(turning.transform, false);
        var skinBox = head.AddComponent<BoxCollider2D>();
        skinBox.isTrigger = true;
        skinBox.offset = new Vector2(1.1f, 2.5f);
        skinBox.size = new Vector2(2.4f, 1.6f);
        MireAssets.Set(bird.GetComponent<EnemyHealth>(), "deadPicture", art["death_5"]);
        MireAssets.Set(bird.GetComponent<BasicEnemyAI>(), "speed", Hunt, "patrolSpeed", Stroll, "playerCheckRange", 10f, "playerStopCheckRange", 4.3f, "headAhead", 2.4f);
        MireAssets.Set(bird.GetComponent<BasicEnemyAttack>(), "attackWindup", 0.54f, "attackDuration", 0.12f, "pictureLead", 0.02f, "attackCooldown", 1.7f, "lungeForce", 4f);
        PrefabUtility.SaveAsPrefabAsset(root, Foe);
        PrefabUtility.UnloadPrefabContents(root);
        Debug.Log("[PIXEL] the Mourner is built");
    }

    [MenuItem("Ashenlum/Pixel room/3 Build the scene")]
    public static void Build() {
        // The Mire carries the hero, the cameras and the managers already wired.
        if (AssetDatabase.LoadAssetAtPath<SceneAsset>(Path) == null) AssetDatabase.CopyAsset("Assets/Scenes/Mire.unity", Path);
        UnityEngine.SceneManagement.Scene scene = EditorSceneManager.OpenScene(Path);
        foreach (GameObject go in scene.GetRootGameObjects())
            if (go.name == "Mire" || go.name == "Region" || go.name.StartsWith("[") || go.name.StartsWith("Life") || go.name == "SeedsParticles" || go.name == "BackgroundForLight" || go.name == "Pixel") Object.DestroyImmediate(go);
        Transform old = GameObject.Find("Grid").transform.Find("Background");
        for (int i = old.childCount - 1; i >= 0; i--) Object.DestroyImmediate(old.GetChild(i).gameObject);
        foreach (Tilemap map in Object.FindObjectsByType<Tilemap>(FindObjectsSortMode.None)) {
            map.ClearAllTiles();
            // Empty, it still kept the walls of the Mire. The floor here is made of plain boxes.
            foreach (Collider2D wall in map.GetComponents<Collider2D>()) wall.enabled = false;
        }

        if (AssetDatabase.LoadAssetAtPath<Material>(Plain) == null) AssetDatabase.CreateAsset(new Material(Shader.Find("Sprites/Default")), Plain);
        var plain = AssetDatabase.LoadAssetAtPath<Material>(Plain);
        Transform root = new GameObject("Pixel").transform;
        root.gameObject.AddComponent<PixelWorld>();
        const float Bottom = -4f;
        SpriteRenderer Picture(string name, Sprite sprite, Vector2 at, int order) {
            var r = new GameObject(name).AddComponent<SpriteRenderer>();
            r.transform.SetParent(root, false);
            r.transform.position = at;
            r.sprite = sprite;
            r.sharedMaterial = plain;
            r.sortingOrder = order;
            return r;
        }
        Sprite One(string name) => AssetDatabase.LoadAssetAtPath<Sprite>(Sheets + name + ".png");
        // How far each sheet goes with the camera: what is far goes with it, what is near runs past.
        foreach ((string name, float follow, int order) in new[] { ("sky", 1f, -60), ("far", 0.85f, -50), ("mid", 0.68f, -40), ("near", 0.32f, -30), ("game", 0f, -10), ("front", -0.55f, 60) }) {
            SpriteRenderer r = Picture("Room " + name, One("Room_" + name), new Vector2(0f, Bottom), order);
            if (follow != 0f) MireAssets.Set(r.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(follow, 0f), "anchor", new Vector2(20f, 7.25f));
        }
        GameObject.Find("UI Canvas").transform.Find("Global Volume").gameObject.SetActive(false);
        Dictionary<string, Sprite> fx = ArtSheetImporter.Load(Sheets + "Fx.png");
        const float Hearth = 65f;
        if (AssetDatabase.LoadAssetAtPath<Material>(Glow) == null) AssetDatabase.CreateAsset(new Material(Shader.Find("Ashenlum/PixelLight")), Glow);
        SpriteRenderer light = Picture("Hearth light", One("Light_warm"), new Vector2(Hearth, 2.1f), -9);
        light.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(Glow);
        light.color = new Color(1f, 1f, 1f, 0.6f);
        SpriteRenderer fire = Picture("Hearth fire", fx["mid_0"], new Vector2(Hearth, 1.06f), -8);
        var burn = fire.gameObject.AddComponent<SpriteClips>();
        var so = new SerializedObject(burn);
        so.FindProperty("target").objectReferenceValue = fire;
        SerializedProperty clips = so.FindProperty("clips");
        clips.arraySize = 1;
        SerializedProperty clip = clips.GetArrayElementAtIndex(0);
        clip.FindPropertyRelative("name").stringValue = "idle";
        clip.FindPropertyRelative("frameTime").floatValue = 0.085f;
        clip.FindPropertyRelative("loop").boolValue = true;
        SerializedProperty frames = clip.FindPropertyRelative("frames");
        frames.arraySize = 8;
        for (int i = 0; i < 8; i++) frames.GetArrayElementAtIndex(i).objectReferenceValue = fx["mid_" + i];
        so.ApplyModifiedPropertiesWithoutUndo();

        void Block(string name, float x1, float y1, float x2, float y2, bool through = false) {
            var go = new GameObject(name) { layer = LayerMask.NameToLayer("Ground") };
            go.transform.SetParent(root, false);
            go.transform.position = new Vector2((x1 + x2) / 2f, (y1 + y2) / 2f);
            var box = go.AddComponent<BoxCollider2D>();
            box.size = new Vector2(x2 - x1, y2 - y1);
            if (!through) return;
            box.usedByEffector = true;
            var way = go.AddComponent<PlatformEffector2D>();
            way.surfaceArc = 160f;
            way.useSideFriction = way.useSideBounce = false;
        }
        Block("Floor", 0f, -6f, 80f, 0f);
        Block("Step", 470f / Dots, -1f, 640f / Dots, 2f);
        Block("Left wall", -2f, 0f, 2f, 20f);
        Block("Right wall", 1172f / Dots, 0f, 80f, 20f);
        Block("Roof", 0f, 17f, 80f, 20f);
        Block("Ledge 1", 300f / Dots, 4f, 396f / Dots, 4.38f, true);
        Block("Ledge 2", 700f / Dots, 4.5f, 812f / Dots, 4.88f, true);

        var foe = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Foe), scene);
        foe.transform.SetParent(root, false);
        foe.transform.position = new Vector3(55f, 0.05f, 0f);
        // Some old materials ask for a lamp. One even light, so that none of them changes a colour.
        foreach (Light2D day in Object.FindObjectsByType<Light2D>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            if (day.lightType != Light2D.LightType.Global) continue;
            day.color = Color.white;
            day.intensity = 1f;
            EditorUtility.SetDirty(day);
        }

        // A hair more than the view is tall, or the camera has no place where it may stand.
        RegionKit.Cameras(new Rect(0f, Bottom - 0.02f, 80f, 22.54f), ("The Burnt Hall", new Rect(0f, Bottom, 80f, 22.5f)));
        foreach (CinemachineVirtualCamera eye in Object.FindObjectsByType<CinemachineVirtualCamera>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            eye.m_Lens.OrthographicSize = 11.25f;
            if (eye.GetComponent<CinemachinePixelPerfect>() == null) eye.gameObject.AddComponent<CinemachinePixelPerfect>();
            if (eye.TryGetComponent(out CinemachineConfiner hold)) hold.m_BoundingShape2D = GameObject.Find("Camera/Camera Bounds").GetComponent<PolygonCollider2D>();
            EditorUtility.SetDirty(eye);
        }
        Camera cam = Object.FindFirstObjectByType<Camera>();
        // The painted rooms are filmed with depth (a lens of 100 degrees). Dots stay even only without it.
        cam.orthographic = true;
        cam.orthographicSize = 11.25f;
        if (!cam.TryGetComponent(out PixelPerfectCamera sharp)) sharp = cam.gameObject.AddComponent<PixelPerfectCamera>();
        sharp.assetsPPU = (int)Dots;
        sharp.refResolutionX = 640;
        sharp.refResolutionY = 360;
        sharp.gridSnapping = PixelPerfectCamera.GridSnapping.UpscaleRenderTexture;
        GameObject.Find("Player").transform.position = new Vector3(6f, 1.25f, 0f);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[PIXEL] the room is built");
    }
}

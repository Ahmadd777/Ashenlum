using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Imports the Mire's drawings and builds its prefabs from them. Safe to run again after a redraw:
// prefabs are rewritten in place, so scenes keep their links.
public static class MireAssets {
    public const string Art = "Assets/Sprites/Mire/";
    public const string Prefabs = "Assets/prefabs/Mire/";
    public static readonly Color MarshLight = new Color(0.85f, 0.96f, 0.42f);

    private const int EnemyLayer = 6, EnemyAttackLayer = 9, GroundLayer = 3;
    private const int PlayerMask = 1 << 7, GroundMask = 1 << GroundLayer;

    public static Dictionary<string, Sprite> Scenery => ArtSheetImporter.Load(Art + "MireScenery.png");
    public static Dictionary<string, Sprite> Far => ArtSheetImporter.Load(Art + "MireFar.png");
    public static Material Unlit => AssetDatabase.GetBuiltinExtraResource<Material>("Sprites-Default.mat");
    public static Sprite Square => AssetDatabase.LoadAssetAtPath<Sprite>("Packages/com.unity.2d.sprite/Editor/ObjectMenuCreation/DefaultAssets/Textures/v2/Square.png");

    [MenuItem("Ashenlum/Mire/1 Import art and build prefabs")]
    public static void BuildAll() {
        var mother = ArtSheetImporter.Import(Art + "MireMother.png", "Tools/art/MireMother.json", 80f);
        var gulper = ArtSheetImporter.Import(Art + "Gulper.png", "Tools/art/Gulper.json", 88f);
        var moth = ArtSheetImporter.Import(Art + "Gloommoth.png", "Tools/art/Gloommoth.json", 100f);
        var scenery = ArtSheetImporter.Import(Art + "MireScenery.png", "Tools/art/MireScenery.json", 64f, 1.5f);
        ArtSheetImporter.Import(Art + "MireFar.png", "Tools/art/MireFar.json", 40f, 1f, false, true);
        Directory.CreateDirectory(Prefabs);

        Material flash = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Kiwi/Kiwi.prefab")
            .GetComponentInChildren<EnemyHealth>(true).GetComponent<SpriteRenderer>().sharedMaterial;

        BuildGulper(gulper, flash);
        BuildMoth(moth, flash);
        MireQuill quill = BuildQuill(scenery);
        MireReed reed = BuildReed(scenery);
        MireWisp wisp = BuildWisp(scenery);
        BuildMother(mother, flash, quill, reed, wisp);
        BuildVineGate(scenery);
        AssetDatabase.SaveAssets();
        Debug.Log("[MireAssets] done");
    }

    // CREATURES

    private static void BuildGulper(Dictionary<string, Sprite> art, Material flash) {
        var go = new GameObject("Gulper") { layer = EnemyLayer };
        SpriteRenderer sr = Renderer(go, art["hide_0"], 2, flash);
        Rigidbody2D rb = Body(go, 3f);
        BoxCollider2D solid = Box(go, new Vector2(0f, 0.86f), new Vector2(2.4f, 1.7f), false);
        var state = go.AddComponent<EnemyState>();
        Health(go, 14, true, 5f);
        go.AddComponent<PersistentObject>();
        SpriteClips clips = Clips(go, sr, art, "hide", new Dictionary<string, (float, bool)> {
            ["hide"] = (1.1f, true), ["emerge"] = (0.15f, false), ["idle"] = (0.16f, true), ["puff"] = (0.2f, false),
            ["leap"] = (0.25f, false), ["land"] = (0.15f, false), ["gape"] = (0.25f, false), ["lash"] = (0.15f, false), ["hit"] = (0.1f, false) });
        EnemyHitbox contact = Hitbox(go.transform, "Body", EnemyLayer, new Vector2(0f, 0.86f), new Vector2(2.4f, 1.6f), 15);
        EnemyHitbox tongue = Hitbox(go.transform, "Tongue", EnemyAttackLayer, new Vector2(2.6f, 0.72f), new Vector2(3f, 0.8f), 20);
        Light2D throat = Light(go.transform, "Throat", new Vector2(0f, 0.7f), 3.2f, 0f);
        Dropper(go.transform, 5, 8);

        var ai = go.AddComponent<GulperAI>();
        Set(ai, "clips", clips, "sprite", sr, "state", state, "body", rb, "solid", solid, "contact", contact, "tongue", tongue, "throat", throat, "groundLayers", GroundMask);
        Save(go);
    }

    private static void BuildMoth(Dictionary<string, Sprite> art, Material flash) {
        var go = new GameObject("Gloommoth") { layer = EnemyLayer };
        SpriteRenderer sr = Renderer(go, art["fly_0"], 2, flash);
        Rigidbody2D rb = Body(go, 0f);
        Box(go, new Vector2(0f, 0f), new Vector2(1.5f, 1.5f), false);
        var state = go.AddComponent<EnemyState>();
        Health(go, 9, true, 7f);
        go.AddComponent<PersistentObject>();
        SpriteClips clips = Clips(go, sr, art, "fly", new Dictionary<string, (float, bool)> {
            ["fly"] = (0.09f, true), ["stare"] = (0.2f, false), ["burst"] = (0.2f, false), ["dive"] = (0.1f, false), ["hit"] = (0.1f, false) });
        Hitbox(go.transform, "Body", EnemyLayer, Vector2.zero, new Vector2(1.4f, 1.3f), 10);
        Light2D glow = Light(go.transform, "Glow", Vector2.zero, 5f, 0f);
        Dropper(go.transform, 4, 6);

        var ring = new GameObject("Ring") { layer = EnemyLayer }.AddComponent<LineRenderer>();
        ring.transform.SetParent(go.transform, false);
        ring.sharedMaterial = Unlit;
        ring.sortingOrder = 12;
        ring.enabled = false;

        var ai = go.AddComponent<GloommothAI>();
        Set(ai, "clips", clips, "state", state, "body", rb, "glow", glow, "ring", ring, "groundLayers", GroundMask);
        Save(go);
    }

    private static void BuildMother(Dictionary<string, Sprite> art, Material flash, MireQuill quill, MireReed reed, MireWisp wisp) {
        var go = new GameObject("Mire Mother") { layer = EnemyLayer };
        var visual = new GameObject("Visual") { layer = EnemyLayer };
        visual.transform.SetParent(go.transform, false);
        SpriteRenderer sr = Renderer(visual, art["idle_0"], 0, flash);
        SpriteClips clips = Clips(visual, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.17f, true), ["coil"] = (0.15f, false), ["thrust"] = (0.05f, false), ["stuck"] = (0.22f, true), ["free"] = (0.12f, false),
            ["call"] = (0.15f, false), ["fan"] = (0.15f, false), ["sink"] = (0.12f, false), ["surge"] = (0.1f, false), ["stagger"] = (0.12f, false), ["dead"] = (0.35f, false) });

        var hurt = new GameObject("Hurtbox") { layer = EnemyLayer };
        hurt.transform.SetParent(go.transform, false);
        hurt.transform.localPosition = new Vector3(0.2f, 3.5f, 0f);
        BoxCollider2D hurtbox = Box(hurt, Vector2.zero, new Vector2(3.4f, 6f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        Set(health, "sprite", sr);

        EnemyHitbox contact = Hitbox(go.transform, "Contact", EnemyLayer, new Vector2(0f, 3f), new Vector2(2.4f, 4.6f), 15);
        // Children of the visual, so they turn with her.
        EnemyHitbox beak = Hitbox(visual.transform, "Beak", EnemyAttackLayer, new Vector2(5f, 1f), new Vector2(6.4f, 1.7f), 20);
        EnemyHitbox beakUp = Hitbox(visual.transform, "Beak Up", EnemyAttackLayer, new Vector2(1f, 4f), new Vector2(2.6f, 8f), 20);

        var warn = new GameObject("Beak Warning");
        warn.transform.SetParent(visual.transform, false);
        warn.transform.localPosition = new Vector3(4.2f, 0.12f, 0f);
        warn.transform.localScale = new Vector3(8f, 0.14f, 1f);
        SpriteRenderer warning = Renderer(warn, Square, 11, Unlit);
        warning.color = new Color(MarshLight.r, MarshLight.g, MarshLight.b, 0f);

        Light2D lantern = Light(go.transform, "Lantern", new Vector2(1.3f, 3.95f), 8f, 1.6f);
        LumenDropper lumens = Dropper(go.transform, 40, 50);

        var ai = go.AddComponent<MireMother>();
        Set(ai, "clips", clips, "visual", visual.transform, "sprite", sr, "health", health, "hurtbox", hurtbox, "contact", contact, "beak", beak, "beakUp", beakUp,
            "beakWarning", warning, "lantern", lantern, "lumens", lumens, "quillPrefab", quill, "reedPrefab", reed, "wispPrefab", wisp);
        Save(go);
    }

    // WHAT SHE THROWS

    private static MireQuill BuildQuill(Dictionary<string, Sprite> art) {
        var go = new GameObject("Mire Quill") { layer = EnemyAttackLayer };
        Renderer(go, art["quill"], 6, null);
        Light(go.transform, "Glow", Vector2.zero, 1.6f, 0.8f);
        var q = go.AddComponent<MireQuill>();
        Set(q, "playerLayers", PlayerMask, "groundLayers", GroundMask);
        return Save(go).GetComponent<MireQuill>();
    }

    private static MireReed BuildReed(Dictionary<string, Sprite> art) {
        var go = new GameObject("Mire Reed") { layer = EnemyAttackLayer };
        var bub = new GameObject("Bubbles");
        bub.transform.SetParent(go.transform, false);
        bub.transform.localPosition = new Vector3(0f, -0.12f, 0f);
        SpriteRenderer bubbles = Renderer(bub, art["bubbles_0"], 9, null);
        var thorns = new GameObject("Thorns");
        thorns.transform.SetParent(go.transform, false);
        Renderer(thorns, art["spear"], 8, null);
        thorns.transform.localScale = new Vector3(1f, 0f, 1f);
        Light(go.transform, "Glow", new Vector2(0f, 0.6f), 2.6f, 1.3f);
        var r = go.AddComponent<MireReed>();
        Set(r, "bubbles", bubbles, "bubbleFrames", new Object[] { art["bubbles_0"], art["bubbles_1"] }, "thorns", thorns.transform, "playerLayers", PlayerMask);
        return Save(go).GetComponent<MireReed>();
    }

    private static MireWisp BuildWisp(Dictionary<string, Sprite> art) {
        var go = new GameObject("Mire Wisp") { layer = EnemyLayer };
        SpriteRenderer sr = Renderer(go, art["wisp_0"], 10, Unlit);
        var c = go.AddComponent<CircleCollider2D>();
        c.isTrigger = true;
        // Wider than it looks: the hit has to feel generous, it is the lesson of the fight.
        c.radius = 0.75f;
        Light(go.transform, "Glow", Vector2.zero, 5f, 1.6f);
        var w = go.AddComponent<MireWisp>();
        Set(w, "sprite", sr, "frames", new Object[] { art["wisp_0"], art["wisp_1"] }, "playerLayers", PlayerMask);
        return Save(go).GetComponent<MireWisp>();
    }

    private static void BuildVineGate(Dictionary<string, Sprite> art) {
        // On the Enemy layer because that is what the Light Bolt looks for.
        var go = new GameObject("Vine Gate") { layer = EnemyLayer };
        var pic = new GameObject("Vines");
        pic.transform.SetParent(go.transform, false);
        SpriteRenderer sr = Renderer(pic, art["gate"], 5, null);
        BoxCollider2D block = Box(go, new Vector2(0f, 2.6f), new Vector2(1.4f, 5.2f), false);
        var g = go.AddComponent<VineGate>();
        Set(g, "sprite", sr, "blocker", block);
        Save(go);
    }

    // PARTS

    public static SpriteRenderer Renderer(GameObject go, Sprite sprite, int order, Material material) {
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = sprite;
        sr.sortingOrder = order;
        if (material != null) sr.sharedMaterial = material;
        return sr;
    }

    public static Light2D Light(Transform parent, string name, Vector2 at, float radius, float intensity) {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = at;
        var l = go.AddComponent<Light2D>();
        l.lightType = Light2D.LightType.Point;
        l.color = MarshLight;
        l.intensity = intensity;
        l.pointLightInnerRadius = 0f;
        l.pointLightOuterRadius = radius;
        return l;
    }

    private static BoxCollider2D Box(GameObject go, Vector2 offset, Vector2 size, bool trigger) {
        var b = go.AddComponent<BoxCollider2D>();
        b.offset = offset;
        b.size = size;
        b.isTrigger = trigger;
        return b;
    }

    private static Rigidbody2D Body(GameObject go, float gravity) {
        var rb = go.AddComponent<Rigidbody2D>();
        rb.gravityScale = gravity;
        rb.freezeRotation = true;
        rb.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        return rb;
    }

    private static EnemyHitbox Hitbox(Transform parent, string name, int layer, Vector2 at, Vector2 size, int damage) {
        var go = new GameObject(name) { layer = layer };
        go.transform.SetParent(parent, false);
        go.transform.localPosition = at;
        Box(go, Vector2.zero, size, true);
        var h = go.AddComponent<EnemyHitbox>();
        Set(h, "damage", damage, "hitCooldown", 0.5f, "playerLayer", PlayerMask);
        return h;
    }

    private static void Health(GameObject go, int hp, bool knockable, float knock) {
        var h = go.AddComponent<EnemyHealth>();
        Set(h, "hp", hp, "knockbackable", knockable, "knockbackStrength", knock,
            "corpsePrefab", AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Corpse.prefab"));
    }

    private static LumenDropper Dropper(Transform parent, int min, int max) {
        var go = new GameObject("LumenDropper");
        go.transform.SetParent(parent, false);
        go.transform.localPosition = new Vector3(0f, 1f, 0f);
        var d = go.AddComponent<LumenDropper>();
        Set(d, "lumenPrefab", AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Lumen.prefab"), "minDrop", min, "maxDrop", max);
        return d;
    }

    private static SpriteClips Clips(GameObject go, SpriteRenderer target, Dictionary<string, Sprite> art, string first, Dictionary<string, (float time, bool loop)> clips) {
        var c = go.AddComponent<SpriteClips>();
        var so = new SerializedObject(c);
        so.FindProperty("target").objectReferenceValue = target;
        so.FindProperty("playOnEnable").stringValue = first;
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = clips.Count;
        int i = 0;
        foreach (var pair in clips) {
            SerializedProperty e = list.GetArrayElementAtIndex(i++);
            e.FindPropertyRelative("name").stringValue = pair.Key;
            e.FindPropertyRelative("frameTime").floatValue = pair.Value.time;
            e.FindPropertyRelative("loop").boolValue = pair.Value.loop;
            SerializedProperty frames = e.FindPropertyRelative("frames");
            frames.arraySize = 0;
            for (int n = 0; art.TryGetValue($"{pair.Key}_{n}", out Sprite s); n++) {
                frames.arraySize = n + 1;
                frames.GetArrayElementAtIndex(n).objectReferenceValue = s;
            }
            if (frames.arraySize == 0) Debug.LogError($"[MireAssets] no frames for {pair.Key}");
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        return c;
    }

    // Name, value, name, value: private serialized fields can only be reached this way.
    public static void Set(Object target, params object[] pairs) {
        var so = new SerializedObject(target);
        for (int i = 0; i < pairs.Length; i += 2) {
            SerializedProperty p = so.FindProperty((string)pairs[i]);
            if (p == null) { Debug.LogError($"[MireAssets] {target.GetType().Name} has no field {pairs[i]}"); continue; }
            switch (pairs[i + 1]) {
                case Object[] list:
                    p.arraySize = list.Length;
                    for (int n = 0; n < list.Length; n++) p.GetArrayElementAtIndex(n).objectReferenceValue = list[n];
                    break;
                case int v when p.propertyType == SerializedPropertyType.Float: p.floatValue = v; break;
                case int v: p.intValue = v; break;
                case float v: p.floatValue = v; break;
                case bool v: p.boolValue = v; break;
                case string v: p.stringValue = v; break;
                case Vector2 v: p.vector2Value = v; break;
                case Object v: p.objectReferenceValue = v; break;
                case null: p.objectReferenceValue = null; break;
            }
        }
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static GameObject Save(GameObject go) {
        GameObject prefab = PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
        return prefab;
    }
}

using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using M = MireAssets;

// The creatures of the Cinder Works. Built the same way as the Mire's, from Tools/art/cinder.js.
public static class CinderAssets {
    private const string Art = "Assets/Sprites/Cinder/", Prefabs = "Assets/prefabs/Cinder/";
    private const int EnemyLayer = 6, EnemyAttackLayer = 9, GroundMask = 1 << 3;
    // Iron does not slide when somebody runs into it.
    private const float Heavy = 400f;
    private static readonly Color Ember = new Color(1f, 0.62f, 0.25f);

    [MenuItem("Ashenlum/Cinder Works/1 Import art and build enemies")]
    public static void BuildAll() {
        Directory.CreateDirectory(Prefabs);
        Material flash = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Kiwi/Kiwi.prefab")
            .GetComponentInChildren<EnemyHealth>(true).GetComponent<SpriteRenderer>().sharedMaterial;
        Grub(ArtSheetImporter.Import(Art + "FurnaceGrub.png", "Tools/art/FurnaceGrub.json", 88f), flash);
        Bat(ArtSheetImporter.Import(Art + "SparkBat.png", "Tools/art/SparkBat.json", 130f), flash);
        Golem(ArtSheetImporter.Import(Art + "BellowsGolem.png", "Tools/art/BellowsGolem.json", 118f), flash);
        Warden(ArtSheetImporter.Import(Art + "ForgeWarden.png", "Tools/art/ForgeWarden.json", 84f), flash);
        AssetDatabase.SaveAssets();
        Debug.Log("[CinderAssets] done");
    }

    // Meets them before their region exists: in play mode, puts one lot in front of the player.
    [MenuItem("Ashenlum/Cinder Works/Meet the Furnace Grub (play mode)")] private static void MeetGrub() => Meet("Furnace Grub", 1);
    [MenuItem("Ashenlum/Cinder Works/Meet the Spark Bats (play mode)")] private static void MeetBats() => Meet("Spark Bat", 3);
    [MenuItem("Ashenlum/Cinder Works/Meet the Bellows Golem (play mode)")] private static void MeetGolem() => Meet("Bellows Golem", 1);

    public static List<GameObject> Meet(string name, int count) {
        var made = new List<GameObject>();
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        if (!Application.isPlaying || player == null) { Debug.LogWarning("Press Play and enter a level first."); return made; }
        Vector2 at = player.transform.position;
        for (int i = 0; i < count; i++) {
            Vector2 spot = at + new Vector2(8f, 0f);
            if (count > 1) spot = at + new Vector2(3f + i * 2.5f, 5f);
            else {
                RaycastHit2D floor = Physics2D.Raycast(spot + Vector2.up * 2f, Vector2.down, 20f, GroundMask);
                if (floor) spot = floor.point + Vector2.up * 0.05f;
            }
            made.Add(Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + name + ".prefab"), spot, Quaternion.identity));
        }
        return made;
    }

    // The hurting area is always a little wider than the solid one, or bodies that touch never overlap.
    private static GameObject Begin(string name, Sprite first, Material flash, float gravity, out SpriteRenderer sr, out Rigidbody2D rb) {
        var go = new GameObject(name) { layer = EnemyLayer };
        sr = M.Renderer(go, first, 2, flash);
        rb = M.Body(go, gravity);
        return go;
    }

    private static Light2D Glow(Transform parent, string name, Vector2 at, float radius, float intensity) {
        Light2D l = M.Light(parent, name, at, radius, intensity);
        l.color = Ember;
        return l;
    }

    private static void Save(GameObject go) {
        PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
    }

    private static void Grub(Dictionary<string, Sprite> art, Material flash) {
        GameObject go = Begin("Furnace Grub", art["walk_0"], flash, 3f, out SpriteRenderer sr, out Rigidbody2D rb);
        rb.mass = Heavy;
        M.Box(go, new Vector2(0f, 0.9f), new Vector2(4.4f, 1.8f), false);
        go.AddComponent<EnemyState>();
        M.Health(go, 26, false, 0f);
        go.AddComponent<PersistentObject>();
        SpriteClips clips = M.Clips(go, sr, art, "walk", new Dictionary<string, (float, bool)> {
            ["walk"] = (0.13f, true), ["turn"] = (0.14f, false), ["open"] = (0.2f, false), ["fire"] = (0.07f, true), ["pant"] = (0.22f, true), ["clang"] = (0.08f, false) });
        M.Hitbox(go.transform, "Body", EnemyLayer, new Vector2(0f, 0.95f), new Vector2(4.6f, 1.9f), 15);
        EnemyHitbox flame = M.Hitbox(go.transform, "Flame", EnemyAttackLayer, new Vector2(4.05f, 0.75f), new Vector2(3.3f, 1.3f), 25);
        Glow(flame.transform, "Fire light", Vector2.zero, 5f, 3f);
        Light2D furnace = Glow(go.transform, "Furnace", new Vector2(-2.2f, 0.8f), 4f, 1.1f);
        M.Dropper(go.transform, 9, 13);
        M.Set(go.AddComponent<FurnaceGrubAI>(), "clips", clips, "sprite", sr, "body", rb, "flame", flame, "furnace", furnace, "groundLayers", GroundMask);
        Save(go);
    }

    private static void Bat(Dictionary<string, Sprite> art, Material flash) {
        GameObject go = Begin("Spark Bat", art["fly_0"], flash, 0f, out SpriteRenderer sr, out Rigidbody2D rb);
        M.Box(go, Vector2.zero, new Vector2(1.1f, 0.9f), false);
        var state = go.AddComponent<EnemyState>();
        M.Health(go, 5, true, 9f);
        go.AddComponent<PersistentObject>();
        SpriteClips clips = M.Clips(go, sr, art, "fly", new Dictionary<string, (float, bool)> {
            ["fly"] = (0.07f, true), ["spark"] = (0.1f, false), ["dive"] = (0.06f, true), ["tired"] = (0.14f, true) });
        EnemyHitbox contact = M.Hitbox(go.transform, "Body", EnemyLayer, Vector2.zero, new Vector2(1.4f, 1.2f), 12);
        Light2D glow = Glow(go.transform, "Glow", Vector2.zero, 3.6f, 0.8f);
        M.Dropper(go.transform, 2, 4);
        M.Set(go.AddComponent<SparkBatAI>(), "clips", clips, "state", state, "body", rb, "glow", glow, "contact", contact, "groundLayers", GroundMask);
        Save(go);
    }

    private static void Golem(Dictionary<string, Sprite> art, Material flash) {
        GameObject go = Begin("Bellows Golem", art["idle_0"], flash, 3f, out SpriteRenderer sr, out Rigidbody2D rb);
        rb.mass = Heavy;
        M.Box(go, new Vector2(0f, 1.6f), new Vector2(2.3f, 3.2f), false);
        go.AddComponent<EnemyState>();
        M.Health(go, 34, false, 0f);
        go.AddComponent<PersistentObject>();
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.2f, true), ["walk"] = (0.18f, true), ["inhale"] = (0.22f, false), ["blow"] = (0.4f, false), ["empty"] = (0.2f, false), ["raise"] = (0.2f, false), ["slam"] = (0.1f, false) });
        M.Hitbox(go.transform, "Body", EnemyLayer, new Vector2(0f, 1.6f), new Vector2(2.5f, 3.3f), 15);
        EnemyHitbox hammer = M.Hitbox(go.transform, "Hammer", EnemyAttackLayer, new Vector2(2.1f, 1.1f), new Vector2(2.8f, 2.4f), 25);
        Light2D belly = Glow(go.transform, "Belly", new Vector2(0f, 1.7f), 4.5f, 0.8f);
        M.Dropper(go.transform, 12, 16);
        M.Set(go.AddComponent<BellowsGolemAI>(), "clips", clips, "sprite", sr, "body", rb, "hammer", hammer, "belly", belly, "wind", Wind(go.transform), "groundLayers", GroundMask);
        Save(go);
    }

    // The boss. His shock and his coals are drawn on the scenery sheet, so that is imported first.
    private static void Warden(Dictionary<string, Sprite> art, Material flash) {
        Dictionary<string, Sprite> works = ArtSheetImporter.Import(Art + "WorksScenery.png", "Tools/art/WorksScenery.json", 64f, 1.5f);

        var shock = new GameObject("Warden Shock");
        M.Renderer(shock, works["shock"], 6, M.Unlit);
        Glow(shock.transform, "Light", new Vector2(0f, 0.7f), 4.5f, 1.2f);
        M.Set(shock.AddComponent<WardenShock>(), "playerLayers", 1 << 7);
        Save(shock);

        var ember = new GameObject("Warden Ember");
        SpriteRenderer Part(string name, Sprite s, int order) {
            var p = new GameObject(name);
            p.transform.SetParent(ember.transform, false);
            return M.Renderer(p, s, order, M.Unlit);
        }
        SpriteRenderer coal = Part("Coal", works["ember"], 7), fire = Part("Fire", works["shock"], 6), mark = Part("Mark", M.Square, 5);
        mark.transform.localScale = new Vector3(1.3f, 0.16f, 1f);
        mark.color = new Color(Ember.r, Ember.g, Ember.b, 0f);
        Glow(ember.transform, "Light", new Vector2(0f, 0.4f), 3.5f, 0.9f);
        M.Set(ember.AddComponent<WardenEmber>(), "coal", coal, "fire", fire, "mark", mark, "playerLayers", 1 << 7);
        Save(ember);

        var go = new GameObject("Forge Warden") { layer = EnemyLayer };
        var visual = new GameObject("Visual") { layer = EnemyLayer };
        visual.transform.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual, art["idle_0"], 1, flash);
        SpriteClips clips = M.Clips(visual, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.2f, true), ["walk"] = (0.17f, true), ["raise"] = (0.2f, false), ["slam"] = (0.05f, false), ["stuck"] = (0.3f, true), ["stoke"] = (0.25f, false), ["blast"] = (0.25f, false),
            ["crouch"] = (0.2f, false), ["air"] = (0.2f, false), ["land"] = (0.15f, false), ["roar"] = (0.2f, false), ["stagger"] = (0.2f, false), ["dead"] = (0.5f, false) });

        var hurt = new GameObject("Hurtbox") { layer = EnemyLayer };
        hurt.transform.SetParent(go.transform, false);
        BoxCollider2D hurtbox = M.Box(hurt, new Vector2(0.1f, 2.9f), new Vector2(3.6f, 5.8f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 230);

        EnemyHitbox contact = M.Hitbox(go.transform, "Contact", EnemyLayer, new Vector2(0f, 2.4f), new Vector2(2.6f, 4.6f), 15);
        EnemyHitbox hammer = M.Hitbox(visual.transform, "Hammer", EnemyAttackLayer, new Vector2(3.6f, 1.6f), new Vector2(3.4f, 3.2f), 24);
        EnemyHitbox landing = M.Hitbox(go.transform, "Landing", EnemyAttackLayer, new Vector2(0f, 1.6f), new Vector2(4.6f, 3.2f), 24);
        var m = new GameObject("Marker");
        m.transform.SetParent(go.transform, false);
        m.transform.localScale = new Vector3(4.6f, 0.2f, 1f);
        SpriteRenderer marker = M.Renderer(m, M.Square, 11, M.Unlit);

        Light2D forge = Glow(go.transform, "Forge", new Vector2(0.4f, 2.7f), 8f, 0.9f);
        LumenDropper lumens = M.Dropper(go.transform, 55, 65);
        M.Set(go.AddComponent<ForgeWarden>(), "clips", clips, "visual", visual.transform, "sprite", sr, "health", health, "hurtbox", hurtbox, "contact", contact, "hammer", hammer, "landing", landing,
            "marker", marker, "forge", forge, "lumens", lumens, "shockPrefab", Load<WardenShock>("Warden Shock"), "emberPrefab", Load<WardenEmber>("Warden Ember"));
        Save(go);
    }

    private static T Load<T>(string name) where T : Component => AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + name + ".prefab").GetComponent<T>();

    // Streaks of ash and a few live embers. The player has to see exactly how far the air reaches.
    private static ParticleSystem Wind(Transform parent) {
        var go = new GameObject("Wind");
        go.transform.SetParent(parent, false);
        go.transform.localPosition = new Vector3(1.7f, 1.9f, 0f);
        go.transform.localRotation = Quaternion.Euler(0f, 90f, 0f);
        var ps = go.AddComponent<ParticleSystem>();
        ps.Stop();
        ParticleSystem.MainModule main = ps.main;
        main.playOnAwake = false;
        main.startLifetime = new ParticleSystem.MinMaxCurve(0.42f, 0.55f);
        main.startSpeed = new ParticleSystem.MinMaxCurve(17f, 23f);
        main.startSize = new ParticleSystem.MinMaxCurve(0.04f, 0.11f);
        main.startColor = new ParticleSystem.MinMaxGradient(new Color(0.72f, 0.7f, 0.74f, 0.55f), new Color(1f, 0.66f, 0.3f, 0.95f));
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        ParticleSystem.EmissionModule emit = ps.emission;
        emit.rateOverTime = 90f;
        ParticleSystem.ShapeModule shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Box;
        shape.scale = new Vector3(0.01f, 3.4f, 0.01f);
        ParticleSystem.ColorOverLifetimeModule fade = ps.colorOverLifetime;
        fade.enabled = true;
        var g = new Gradient();
        g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
            new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.15f), new GradientAlphaKey(1f, 0.6f), new GradientAlphaKey(0f, 1f) });
        fade.color = g;
        var r = go.GetComponent<ParticleSystemRenderer>();
        r.renderMode = ParticleSystemRenderMode.Stretch;
        r.lengthScale = 1f;
        r.velocityScale = 0.07f;
        r.sharedMaterial = M.Unlit;
        r.sortingOrder = 12;
        return ps;
    }
}

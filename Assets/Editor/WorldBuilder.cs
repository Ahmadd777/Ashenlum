using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using M = MireAssets;

// What stands in the world and belongs to no region's builder: the graves that hold the weapons, the
// smith, and the door with five seals. Everything it makes is named "[World] ...", so running it
// again replaces only its own. Run it after a region is rebuilt.
public static class WorldBuilder {
    private const string Sheet = "Assets/Sprites/World/World.png";
    private static Dictionary<string, Sprite> art;
    private static readonly Color Pale = new Color(0.86f, 0.92f, 1f), Ember = new Color(1f, 0.72f, 0.4f);

    [MenuItem("Ashenlum/World/Place graves, smith and seal gate")]
    public static void Build() {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        art = ArtSheetImporter.Import(Sheet, "Tools/art/World.json", 64f, 1.5f);

        Open("Right");
        Grave("Lumen Spear", 263f, "Enemies/Kiwi/Kiwi|Enemies/Kiwi/Kiwi", "Enemies/Harpy/Harpy|Enemies/Kiwi/Kiwi", -36f);
        Gate(322f, 10f);
        Save();

        Open("Mire");
        Grave("Moonless Katana", 101f, "Mire/Gulper|Mire/Gulper", "Mire/Gloommoth|Mire/Gloommoth", -32f);
        Save();

        Open("CinderWorks");
        Grave("Cinder Fists", 3f, "Cinder/Furnace Grub", "Cinder/Spark Bat|Cinder/Spark Bat|Cinder/Spark Bat", -18f);
        Smithy(209f, 32f);
        Save();
        Debug.Log("[WorldBuilder] done");
    }

    private static Scene scene;

    private static void Open(string name) {
        scene = EditorSceneManager.OpenScene($"Assets/Scenes/{name}.unity");
        foreach (GameObject go in scene.GetRootGameObjects()) if (go.name.StartsWith("[World]")) Object.DestroyImmediate(go);
    }

    private static void Save() {
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
    }

    // The floor under a point, so a few tiles moved do not leave a statue in the air.
    private static float Floor(float x, float above) {
        RaycastHit2D hit = Physics2D.Raycast(new Vector2(x, above), Vector2.down, 40f, 1 << 3);
        if (!hit) Debug.LogError($"[WorldBuilder] no floor under {x}, {above} in {scene.name}");
        return hit ? hit.point.y : above;
    }

    private static GameObject Prompt(Transform parent, Vector2 at) {
        var award = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Award.prefab");
        GameObject p = Object.Instantiate(award.GetComponentInChildren<InteractPrompt>(true).gameObject, parent);
        p.name = "Prompt";
        p.transform.localPosition = at;
        return p;
    }

    private static SpriteRenderer Picture(Transform parent, string name, Sprite sprite, Vector2 at, int order, Material material = null) {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = at;
        return M.Renderer(go, sprite, order, material);
    }

    // Foes are prefab paths, '|' between them.
    private static void Grave(string weapon, float x, string first, string second, float above) {
        var go = new GameObject("[World] Grave of the " + weapon);
        go.transform.position = new Vector3(x, Floor(x, above), 0f);
        Picture(go.transform, "Statue", art["grave"], Vector2.zero, -2);
        var w = AssetDatabase.LoadAssetAtPath<Weapon>($"Assets/Data/Weapons/{weapon}.asset");
        SpriteRenderer halo = Picture(go.transform, "Halo", art["halo"], new Vector2(0f, 3f), -3, M.Unlit);
        halo.color = new Color(1f, 1f, 1f, 0.55f);
        SpriteRenderer blade = Picture(go.transform, "Weapon", w.held, new Vector2(0f, 3.9f), -1);
        blade.transform.localRotation = Quaternion.Euler(0f, 0f, weapon == "Cinder Fists" ? 0f : -90f);
        blade.transform.localScale = Vector3.one * 1.25f;
        Light2D glow = M.Light(go.transform, "Light", new Vector2(0f, 3f), 9f, 1.3f);
        glow.color = Pale;
        M.Box(go, new Vector2(0f, 1.5f), new Vector2(5f, 3f), true);
        Prompt(go.transform, new Vector2(0f, 8.6f));

        Object[] Foes(string list) {
            var made = new List<Object>();
            foreach (string f in list.Split('|')) {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/prefabs/{f}.prefab");
                if (prefab == null) Debug.LogError("[WorldBuilder] missing " + f);
                made.Add(prefab);
            }
            return made.ToArray();
        }
        Object[] Spots(int n) {
            var spots = new Object[n];
            for (int i = 0; i < n; i++) {
                var s = new GameObject("Spot");
                s.transform.SetParent(go.transform, false);
                s.transform.localPosition = new Vector3((i % 2 == 0 ? 8f : -8f) + (i / 2) * 2f, 0.6f, 0f);
                spots[i] = s.transform;
            }
            return spots;
        }
        Object[] a = Foes(first), b = Foes(second);
        M.Set(go.AddComponent<WeaponShrine>(), "weapon", w, "blade", blade, "halo", halo, "glow", glow, "first", a, "firstSpots", Spots(a.Length), "second", b, "secondSpots", Spots(b.Length));
    }

    private static void Smithy(float x, float above) {
        var go = new GameObject("[World] Smith");
        go.transform.position = new Vector3(x, Floor(x, above), 0f);
        SpriteRenderer sr = Picture(go.transform, "Owl", art["smith_idle_0"], Vector2.zero, -1);
        // Its frames share a sheet with everything else here, so they carry its name.
        var own = new Dictionary<string, Sprite>();
        foreach (var pair in art) if (pair.Key.StartsWith("smith_")) own[pair.Key.Substring(6)] = pair.Value;
        SpriteClips clips = M.Clips(sr.gameObject, sr, own, "idle", new Dictionary<string, (float, bool)> { ["idle"] = (0.35f, true), ["work"] = (0.18f, false) });
        Light2D fire = M.Light(go.transform, "Forge light", new Vector2(2.6f, 2f), 7f, 1.2f);
        fire.color = Ember;
        M.Set(go.AddComponent<Smith>(), "clips", clips);
        M.Box(go, new Vector2(0f, 1.5f), new Vector2(4.6f, 3f), true);
        Prompt(go.transform, new Vector2(0f, 7.4f));

        const string talk = "Assets/Data/Dialogue/Smith.asset";
        var words = AssetDatabase.LoadAssetAtPath<Conversation>(talk);
        if (words == null) AssetDatabase.CreateAsset(words = ScriptableObject.CreateInstance<Conversation>(), talk);
        words.speakerName = "Old Smith";
        words.voice = SoundId.VoiceSmith;
        words.sentences = new[] { "I made blades for a king once. He put them in the hands of children.", "They are out there still, those blades. In stone hands. I will not sell what belongs to the dead.", "But yours I can temper. Sit. It will hurt it a little." };
        EditorUtility.SetDirty(words);

        var shop = go.AddComponent<Shop>();
        var so = new SerializedObject(shop);
        so.FindProperty("shopId").stringValue = "smith";
        so.FindProperty("greeting").objectReferenceValue = words;
        SerializedProperty stock = so.FindProperty("stock");
        stock.arraySize = 1;
        stock.GetArrayElementAtIndex(0).FindPropertyRelative("good").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ShopGood>("Assets/Data/Strengths/StrengthUpgrade.asset");
        stock.GetArrayElementAtIndex(0).FindPropertyRelative("limit").intValue = 0;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Gate(float x, float above) {
        var go = new GameObject("[World] Seal gate");
        go.transform.position = new Vector3(x, Floor(x, above), 0f);
        SpriteRenderer door = Picture(go.transform, "Door", art["seal_gate"], Vector2.zero, 6);
        var wall = new GameObject("Wall") { layer = LayerMask.NameToLayer("Ground") };
        wall.transform.SetParent(go.transform, false);
        // Far taller than the picture: nobody jumps over the end of the game.
        BoxCollider2D block = M.Box(wall, new Vector2(0f, 12f), new Vector2(3f, 24f), false);
        Light2D glow = M.Light(go.transform, "Light", new Vector2(0f, 5.2f), 11f, 0f);
        glow.color = Ember;
        var seals = new Object[5];
        for (int i = 0; i < 5; i++) {
            float a = (90f - i * 72f) * Mathf.Deg2Rad;
            seals[i] = Picture(go.transform, "Seal " + SealGate.Holders[i], art["seal"], new Vector2(Mathf.Cos(a) * 150f / 64f, (330f + Mathf.Sin(a) * 150f) / 64f), 7, M.Unlit);
        }
        M.Set(go.AddComponent<SealGate>(), "door", door, "blocker", block, "seals", seals, "glow", glow);
    }
}

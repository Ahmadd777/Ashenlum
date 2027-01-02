using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Docs/Studio/Art/HANDOFF.md, eighth delivery: the shop's own fire, candles and counter, its prompt, and the menu picture at whole dots. Can be run again.
public static class ArtEight {
    private const string Shop = "Assets/Sprites/Pixel/World/Shop/";

    [MenuItem("Ashenlum/Art/Eighth delivery")]
    public static void Build() {
        // It was still cut to the size of the picture before it, and the piece was stretched over the whole screen.
        PixelThings.Whole("Assets/Sprites/Background/Temp-MenuBG.png", 100f, new Vector2(0.5f, 0.5f));

        var pieces = new (string[] files, int[] ms, Vector2 at)[] {
            (new[] { "lamp_0", "lamp_1", "lamp_2", "lamp_3" }, new[] { 110, 90, 130, 100 }, new Vector2(195.05f, 36.525f)),
            (new[] { "candles_a_0", "candles_a_1", "candles_a_2" }, new[] { 140, 120, 160 }, new Vector2(189.925f, 31.4f)),
            (new[] { "candles_b_0", "candles_b_1", "candles_b_2" }, new[] { 120, 150, 130 }, new Vector2(197.3f, 31.4f)),
            (new[] { "counter" }, new[] { 1000 }, new Vector2(204.175f, 31.4f))
        };
        foreach (var p in pieces) foreach (string f in p.files) PixelThings.Whole(Shop + f + ".png", PixelWorld.DotsPerUnit, Vector2.zero);

        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Shop.unity");
        GameObject old = GameObject.Find("Shop pieces");
        if (old != null) Object.DestroyImmediate(old);
        Transform all = new GameObject("Shop pieces").transform;
        foreach (var p in pieces) {
            var go = new GameObject(p.files[0]);
            go.transform.SetParent(all, false);
            go.transform.position = p.at;
            var r = go.AddComponent<SpriteRenderer>();
            r.sharedMaterial = PixelWorld.Plain;
            r.sortingOrder = -5;
            var pictures = new Sprite[p.files.Length];
            for (int i = 0; i < pictures.Length; i++) pictures[i] = AssetDatabase.LoadAssetAtPath<Sprite>(Shop + p.files[i] + ".png");
            r.sprite = pictures[0];
            if (pictures.Length > 1) Burns(go.AddComponent<TimedClips>(), r, pictures, p.ms);
        }

        // It hung on the big lamp: now over the trader, a little above his goods.
        foreach (Shop s in Object.FindObjectsByType<Shop>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            Transform prompt = s.GetComponentInChildren<InteractPrompt>(true).transform;
            // The plate is only made when the game runs, around the middle of the words.
            var words = prompt.GetComponentInChildren<TMPro.TMP_Text>(true).transform;
            Vector3 off = new Vector3(203f, 31.4f + 3.4f, 0f) - words.position;
            prompt.position += new Vector3(off.x, off.y, 0f);
            PrefabUtility.RecordPrefabInstancePropertyModifications(prompt);
            Debug.Log("[ART8] prompt at " + prompt.position);
        }
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[ART8] done");
    }

    private static void Burns(TimedClips clips, SpriteRenderer target, Sprite[] pictures, int[] each) {
        var so = new SerializedObject(clips);
        so.FindProperty("target").objectReferenceValue = target;
        so.FindProperty("first").stringValue = "burns";
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = 1;
        SerializedProperty c = list.GetArrayElementAtIndex(0), f = c.FindPropertyRelative("frames"), ms = c.FindPropertyRelative("ms");
        c.FindPropertyRelative("name").stringValue = "burns";
        c.FindPropertyRelative("loop").boolValue = true;
        f.arraySize = ms.arraySize = pictures.Length;
        for (int i = 0; i < pictures.Length; i++) {
            f.GetArrayElementAtIndex(i).objectReferenceValue = pictures[i];
            ms.GetArrayElementAtIndex(i).intValue = each[i];
        }
        so.ApplyModifiedPropertiesWithoutUndo();
    }
}

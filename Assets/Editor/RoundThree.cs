using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Docs/Studio/Design/02_foes.md b, round 3, and the trader's words (03_story.md e). Can be run again.
public static class RoundThree {
    [MenuItem("Ashenlum/First area/4 Round three")]
    public static void Build() {
        const string path = "Assets/prefabs/Enemies/Scavenger/Scavenger.prefab";
        GameObject root = PrefabUtility.LoadPrefabContents(path);
        MireAssets.Set(root.GetComponentInChildren<StuckBeak>(true), "worth", 3, "stuckTime", 1.5f, "pictureTime", 1.5f);
        // Same lower edge, far higher: the head comes down from above, and a hop beside it let the beak pass under him.
        var so = new SerializedObject(root.GetComponentInChildren<BasicEnemyAttack>(true));
        foreach (string side in new[] { "attackColliderRight", "attackColliderLeft" }) {
            if (so.FindProperty(side).objectReferenceValue is not BoxCollider2D box) { Debug.LogError("[ROUND3] no box: " + side); continue; }
            float low = box.offset.y - box.size.y * 0.5f;
            box.size = new Vector2(box.size.x, 3f);
            box.offset = new Vector2(box.offset.x, low + 1.5f);
            Debug.Log($"[ROUND3] {side} offset y {box.offset.y}, scale {box.transform.lossyScale.y}");
        }
        PrefabUtility.SaveAsPrefabAsset(root, path);
        PrefabUtility.UnloadPrefabContents(root);

        Words("Shop", "You again. Show me your sparks.");
        Words("Shop_first", "You still burn. Then we can trade.", "The dead left these. I carry them.", "I take sparks. They keep me warm.");
        Words("Shop_burning", "So little left of you. And so bright.");
        AssetDatabase.SaveAssets();
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Shop.unity");
        // Asked for only now: whatever was new before a scene is opened is thrown out with the old one, and two of the three were written in as nothing.
        Conversation Said(string name) => AssetDatabase.LoadAssetAtPath<Conversation>("Assets/Data/Dialogue/" + name + ".asset");
        Conversation later = Said("Shop"), first = Said("Shop_first"), burning = Said("Shop_burning");
        if (later == null || first == null || burning == null) { Debug.LogError("[ROUND3] the trader has no words"); return; }
        foreach (Shop s in Object.FindObjectsByType<Shop>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            MireAssets.Set(s, "greeting", later, "first", first, "burning", burning, "metEvent", "met_trader");
            PrefabUtility.RecordPrefabInstancePropertyModifications(s);
        }
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[ROUND3] done");
    }

    private static Conversation Words(string name, params string[] lines) {
        string path = "Assets/Data/Dialogue/" + name + ".asset";
        var c = AssetDatabase.LoadAssetAtPath<Conversation>(path);
        if (c == null) AssetDatabase.CreateAsset(c = ScriptableObject.CreateInstance<Conversation>(), path);
        c.speakerName = "Trader";
        c.voice = SoundId.VoiceDealer;
        c.sentences = lines;
        EditorUtility.SetDirty(c);
        return c;
    }
}

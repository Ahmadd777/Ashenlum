# First fight, round 3 (Design/02_foes.md b) and the trader's words (03_story.md e). Same use as apply.py: out <folder> | go.
# Then in Unity: RoundThree.Build()
import os, sys, uuid
files = {}
def edit(path, *pairs):
    t = files.get(path) or open(path, encoding='utf-8-sig', newline='').read().replace('\r\n', '\n')
    for a, b in pairs:
        assert t.count(a) == 1, (path, t.count(a), a[:90])
        t = t.replace(a, b)
    files[path] = t
edit('Assets/Scripts/Enemy/StuckBeak.cs',
('stuckTime = 1.17f', 'stuckTime = 1.5f'), ('int worth = 2', 'int worth = 3'),
('every blow on it then counts double', 'every blow on it then counts three times'),
('    [SerializeField] private float freeTime', '    [Tooltip("How long its picture of being stuck runs. Stuck for longer, it holds the last one")] [SerializeField] private float pictureTime = 1.17f;\n    [SerializeField] private float freeTime'),
('Tugs = { 0.24f, 0.5f, 0.87f, 0.96f }', 'Tugs = { 0.24f, 0.5f, 1.2f, 1.29f }'), ('Stamp = 0.82f', 'Stamp = 1.15f'),
('animator.Play("Stuck", 0, t / stuckTime)', 'animator.Play("Stuck", 0, Mathf.Min(t / pictureTime, 0.999f))'),
('a blow last counted double', 'a blow last counted for more'))
edit('Assets/Scripts/Shop/Shop.cs',
('    [SerializeField] private Conversation greeting;\n', '''    [Header("What he says")]
    [SerializeField] private Conversation greeting;
    [Tooltip("Only once, before the two have met")] [SerializeField] private Conversation first;
    [Tooltip("To somebody who is near death")] [SerializeField] private Conversation burning;
    [SerializeField] private string metEvent;

'''),
('''        if (greeting != null && DialogueManager.Instance != null)
            DialogueManager.Instance.StartDialogue(greeting, OpenShop);
        else
            OpenShop();
''', '''        Conversation words = Words();
        if (words == null || DialogueManager.Instance == null) { OpenShop(); return; }
        // Known only once he has been heard to the end.
        bool meets = words == first;
        DialogueManager.Instance.StartDialogue(words, () => {
            if (meets && GameManager.Instance != null) GameManager.Instance.RegisterEvent(metEvent);
            OpenShop();
        });
'''),
('    private void OpenShop() {\n', '''    private Conversation Words() {
        if (first != null && GameManager.Instance != null && !string.IsNullOrEmpty(metEvent) && !GameManager.Instance.HasSeenEvent(metEvent)) return first;
        GameObject hero = GameObject.FindGameObjectWithTag("Player");
        if (burning != null && hero != null && hero.TryGetComponent(out PlayerCombat he) && he.CurrentStability == PlayerHealth.StabilityState.Low) return burning;
        return greeting;
    }

    private void OpenShop() {
'''))
edit('Assets/Editor/Rig.cs',
('    // stay: stands at the distance and does nothing. back: goes away from that distance when it warns.\n', '''    // stay: stands at the distance and does nothing. back: goes away from that distance when it warns.
    // hop: presses and hops beside it all the time. over: jumps over it in the warning and answers from behind.
'''),
('            bool attacking = false;\n', '            bool attacking = false;\n            float warns = 0f, past = 0f, hop = 0f;\n'),
('                float want = 0f;\n                if (how == "stay")', '''                warns = warn ? warns + Time.deltaTime : 0f;
                float want = 0f;
                if (how == "over" && warns > 0.1f && past == 0f && gap < 4.5f) { past = dir; hop = 0.3f; }
                if (how == "over" && !state.IsAttacking) past = 0f;
                if (how == "hop" && hop <= -0.55f) hop = 0.25f;
                hop -= Time.deltaTime;
                if (past != 0f) want = (Spot.x - foe.transform.position.x) * past < 1.8f ? past : 0f;
                else if (how == "hop") want = gap > 1.4f ? dir : 0f;
                else if (how == "over") want = gap > (beak.Stuck ? 1.6f : 3f) ? dir : 0f;
                else if (how == "stay")'''),
('move = new Vector2(want, 0f) };\n                // He strikes', 'move = new Vector2(want, 0f), jump = hop > 0f && how is "hop" or "over" };\n                // He strikes'),
('(how == "press" || (how == "answer" && !warn))', '(how is "press" or "hop" || (how == "answer" && !warn) || (how == "over" && beak.Stuck))'))
files['Assets/Editor/RoundThree.cs'] = '''using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Docs/Studio/Design/02_foes.md b, round 3, and the trader's words (03_story.md e). Can be run again.
public static class RoundThree {
    [MenuItem("Ashenlum/First area/4 Round three")]
    public static void Build() {
        const string path = "Assets/prefabs/Enemies/Scavenger/Scavenger.prefab";
        GameObject root = PrefabUtility.LoadPrefabContents(path);
        MireAssets.Set(root.GetComponentInChildren<StuckBeak>(true), "worth", 3, "stuckTime", 1.5f);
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

        Conversation later = Words("Shop", "You again. Show me your sparks.");
        Conversation first = Words("Shop_first", "You still burn. Then we can trade.", "The dead left these. I carry them.", "I take sparks. They keep me warm.");
        Conversation burning = Words("Shop_burning", "So little left of you. And so bright.");
        AssetDatabase.SaveAssets();
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Shop.unity");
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
'''
for p, t in files.items():
    to = os.path.join(sys.argv[2], os.path.basename(p)) if sys.argv[1] == 'out' else p
    crlf = os.path.exists(p) and b'\r\n' in open(p, 'rb').read()
    os.makedirs(os.path.dirname(to), exist_ok=True)
    open(to, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n') if crlf else t)
    if sys.argv[1] == 'go' and not os.path.exists(p + '.meta'): open(p + '.meta', 'w', newline='\n').write('fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
    print(to)

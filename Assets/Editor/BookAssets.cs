using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// Who lives in the painted book (Tools/art/pixel/book_foes.py draws them). Sizes in units from the soles, looking right.
public static partial class BookAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Book/", Place = "Assets/Sprites/Pixel/Places/Book/";
    private static int Foe => LayerMask.NameToLayer("Enemy");
    private static int Blow => LayerMask.NameToLayer("EnemyAttack");

    [MenuItem("Ashenlum/Places/Who lives in the book")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Blot();
        Heron();
        Letters();
        Clerk();
        Debug.Log("[BOOK] blot, ink heron, letters and the Librarian are ready");
    }

    // Held by the left end of the line it lies on.
    private static Sprite Strip(string name, float above) {
        string path = Place + name + ".png";
        AssetDatabase.ImportAsset(path);
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        PixelWorldBuilder.Sharp(importer, SpriteAlignment.Custom, true);
        var how = new TextureImporterSettings();
        importer.ReadTextureSettings(how);
        how.spritePivot = new Vector2(0f, above);
        importer.SetTextureSettings(how);
        importer.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    // A line that can still be written: letters, golden bar, quill, and the ground it becomes.
    public static Sentence Writes(Transform parent) {
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Material flat = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        Dictionary<string, Sprite> signs = G.Sheet("Words");
        var sentence = new GameObject("What it writes");
        sentence.transform.SetParent(parent, false);
        var line = sentence.AddComponent<Sentence>();
        SpriteRenderer bar = Look(sentence.transform, "Bar", One("strip_bar", new Vector2(0f, 4f / 6f), true), -1), slash = Look(sentence.transform, "Slash", One("strip_slash", new Vector2(0f, 0.5f), true), 1),
            pen = Look(sentence.transform, "Quill", AssetDatabase.LoadAssetAtPath<Sprite>(Place + "quill.png"), 3);
        bar.drawMode = slash.drawMode = SpriteDrawMode.Tiled;
        var under = new GameObject("Ground") { layer = LayerMask.NameToLayer("Ground") };
        under.transform.SetParent(sentence.transform, false);
        var edge = under.AddComponent<EdgeCollider2D>();
        edge.usedByEffector = true;
        var once = under.AddComponent<PlatformEffector2D>();
        once.useOneWay = true;
        once.surfaceArc = 150f;
        once.useSideFriction = once.useSideBounce = false;
        M.Set(line, "bar", bar, "slash", slash, "quill", pen, "ground", edge, "material", flat);
        var wide = JsonUtility.FromJson<Wide>(File.ReadAllText("Tools/art/pixel/sheets/foes/WordsWide.json"));
        G.List(line, "ink", wide.letters.Select(c => signs[c + "_0"]).ToArray());
        G.List(line, "red", wide.letters.Select(c => signs[c + "_1"]).ToArray());
        var so = new SerializedObject(line);
        SerializedProperty widths = so.FindProperty("wide");
        widths.arraySize = wide.wide.Length;
        for (int i = 0; i < wide.wide.Length; i++) widths.GetArrayElementAtIndex(i).floatValue = wide.wide[i];
        so.ApplyModifiedPropertiesWithoutUndo();
        return line;
    }

    private static GameObject Save(GameObject go) {
        GameObject made = PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
        return made;
    }

    private static SpriteRenderer Look(Transform parent, string name, Sprite sprite, int order) {
        SpriteRenderer r = M.Renderer(new GameObject(name), sprite, order, AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat"));
        r.transform.SetParent(parent, false);
        return r;
    }

    private static void Blot() {
        Dictionary<string, Sprite> art = G.Sheet("Blot");
        GameObject go = G.Creature("Blot", art["pool_0"], 14, true, 6f, new Vector2(0f, 0.8f), new Vector2(0.9f, 1.6f), false, 4, 7, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "pool", new Dictionary<string, (float, bool)> {
            ["pool"] = (0.13f, true), ["rise"] = (0.14f, false), ["idle"] = (0.16f, true), ["tell"] = (0.2f, false), ["strike"] = (0.07f, false), ["sink"] = (0.1f, false) });
        EnemyHitbox blade = M.Hitbox(sided, "Blade", Blow, new Vector2(1.35f, 1f), new Vector2(2.3f, 1.9f), 12);
        var ai = go.AddComponent<BlotAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 20f);
        M.Set(ai, "blade", blade);
        Save(go);
    }

    private static void Heron() {
        Dictionary<string, Sprite> art = G.Sheet("InkHeron");
        GameObject go = G.Creature("Ink Heron", art["idle_0"], 20, false, 6f, new Vector2(0f, 1.5f), new Vector2(1.2f, 3f), false, 7, 10, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.45f, true), ["walk"] = (0.16f, true), ["tell"] = (0.28f, false), ["cross"] = (0.12f, false), ["wipe"] = (0.22f, true) });
        SpriteRenderer red = Look(go.transform, "Stroke", Strip("strip_stroke", 22f / 30f), 3), black = Look(go.transform, "Thorns", Strip("strip_thorns_0", 1f / 30f), 3);
        red.drawMode = black.drawMode = SpriteDrawMode.Tiled;
        red.enabled = false;
        EnemyHitbox prick = M.Hitbox(black.transform, "Prick", Blow, Vector2.zero, new Vector2(1f, 1.1f), 14);
        black.gameObject.SetActive(false);
        var ai = go.AddComponent<InkHeronAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 26f);
        M.Set(ai, "stroke", red, "thorns", black, "prick", prick, "pricks", prick.GetComponent<BoxCollider2D>());
        G.List(ai, "grows", Enumerable.Range(0, 3).Select(i => Strip("strip_thorns_" + i, 1f / 30f)).ToArray());
        Save(go);
    }

    public const string Boss = Prefabs + "The Librarian.prefab";

    [System.Serializable] private class Wide { public string letters; public float[] wide; }

    private static Sprite One(string name, Vector2 hold, bool repeat = false) {
        string path = Place + name + ".png";
        AssetDatabase.ImportAsset(path);
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        PixelWorldBuilder.Sharp(importer, SpriteAlignment.Custom, repeat);
        var how = new TextureImporterSettings();
        importer.ReadTextureSettings(how);
        how.spritePivot = hold;
        importer.SetTextureSettings(how);
        importer.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    private static void Clerk() {
        Material flat = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        var thrown = new GameObject("Ink Quill") { layer = Foe };
        SpriteRenderer feather = Look(thrown.transform, "Look", One("ink_quill", new Vector2(0.5f, 0.5f)), 4), spot = Look(thrown.transform, "Mark", One("quill_mark", new Vector2(0.5f, 0f)), 43);
        EnemyHitbox point = M.Hitbox(feather.transform, "Point", Blow, new Vector2(0.2f, 0f), new Vector2(2.6f, 0.5f), 12);
        var flies = thrown.AddComponent<InkQuill>();
        M.Set(flies, "look", feather, "mark", spot, "hit", point, "groundLayers", LayerMask.GetMask("Ground"));
        InkQuill quill = Save(thrown).GetComponent<InkQuill>();

        Dictionary<string, Sprite> art = G.Sheet("Librarian");
        var go = new GameObject("The Librarian") { layer = Foe };
        Transform visual = new GameObject("Visual") { layer = Foe }.transform;
        visual.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(visual.gameObject, art["idle_0"], 2, G.skin);
        SpriteClips clips = M.Clips(visual.gameObject, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.26f, true), ["walk"] = (0.17f, true), ["write"] = (0.08f, true), ["cross"] = (0.12f, false), ["read"] = (0.2f, false), ["tell"] = (0.26f, false), ["lunge"] = (0.09f, true), ["snap"] = (0.12f, false), ["leap"] = (0.3f, false),
            ["stuck"] = (0.16f, true), ["cry"] = (0.25f, false), ["stagger"] = (0.3f, true), ["bow"] = (1f, false), ["dead"] = (0.4f, false) });
        var hurt = new GameObject("Hurtbox") { layer = Foe };
        hurt.transform.SetParent(visual, false);
        BoxCollider2D box = M.Box(hurt, new Vector2(0.4f, 3.3f), new Vector2(3.6f, 6f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 380, "staggeredMultiplier", 2f, "flash0", 0.3f);
        EnemyHitbox contact = M.Hitbox(visual, "Contact", Foe, new Vector2(0f, 2.8f), new Vector2(2.2f, 4.6f), 10), bill = M.Hitbox(visual, "Bill", Blow, new Vector2(3f, 1.9f), new Vector2(4.6f, 2.8f), 16);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), null, 4, flat);
        marker.transform.SetParent(go.transform, false);

        // What it writes with, and what comes of it.
        SpriteRenderer red = Look(go.transform, "Stroke", Strip("strip_stroke", 22f / 30f), 3), black = Look(go.transform, "Thorns", Strip("strip_thorns_0", 1f / 30f), 3);
        red.drawMode = black.drawMode = SpriteDrawMode.Tiled;
        EnemyHitbox prick = M.Hitbox(black.transform, "Prick", Blow, Vector2.zero, new Vector2(1f, 1.1f), 14);
        Sentence line = Writes(go.transform);
        var word = new GameObject("The last word") { layer = Foe };
        word.transform.SetParent(go.transform, false);
        var dead = word.AddComponent<DeadWord>();
        M.Set(dead, "box", M.Box(word, Vector2.zero, new Vector2(6f, 3f), true));

        var boss = go.AddComponent<Librarian>();
        M.Set(boss, "clips", clips, "visual", visual, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker,
            "glow", M.Light(go.transform, "Glow", new Vector2(0f, 3f), 7f, 0.2f), "lumens", M.Dropper(go.transform, 90, 110), "title", "The Librarian", "cry", (int)SoundId.LibrarianCry,
            "line", line, "dead", dead, "quillPrefab", quill, "bill", bill, "stroke", red, "thorns", black, "prick", prick, "pricks", prick.GetComponent<BoxCollider2D>());
        G.List(boss, "grows", Enumerable.Range(0, 3).Select(i => Strip("strip_thorns_" + i, 1f / 30f)).ToArray());
        Save(go);
    }

    private static void Letters() {
        Dictionary<string, Sprite> art = G.Sheet("Letters");
        var go = new GameObject("Letters") { layer = Foe };
        go.AddComponent<PersistentObject>();
        var four = new Object[4];
        for (int i = 0; i < 4; i++) {
            var one = new GameObject("Letter " + i) { layer = Foe };
            one.transform.SetParent(go.transform, false);
            one.transform.localPosition = new Vector3((i - 1.5f) * 2f, 0f, 0f);
            SpriteRenderer look = M.Renderer(one, art["JUMP"[i] + "_0"], 2, G.skin);
            Rigidbody2D rb = M.Body(one, 0f);
            rb.bodyType = RigidbodyType2D.Kinematic;
            M.Box(one, new Vector2(0f, 1f), new Vector2(1.4f, 1.9f), true);
            EnemyHitbox bite = M.Hitbox(one.transform, "Bite", Blow, new Vector2(0f, 0.9f), new Vector2(1.1f, 1.3f), 9);
            LumenDropper lumens = M.Dropper(one.transform, 1, 2);
            var letter = one.AddComponent<Letter>();
            M.Set(letter, "sprite", look, "bite", bite, "body", one.GetComponent<Collider2D>(), "lumens", lumens);
            four[i] = letter;
        }
        var ai = go.AddComponent<LettersAI>();
        M.Set(ai, "letters", four, "groundLayers", LayerMask.GetMask("Ground"));
        var so = new SerializedObject(ai);
        SerializedProperty shapes = so.FindProperty("shapes");
        const string all = "JUMPBITEHD";
        shapes.arraySize = all.Length;
        for (int i = 0; i < all.Length; i++) {
            SerializedProperty e = shapes.GetArrayElementAtIndex(i);
            e.FindPropertyRelative("sign").stringValue = all[i].ToString();
            SerializedProperty looks = e.FindPropertyRelative("looks");
            looks.arraySize = 6;
            for (int k = 0; k < 6; k++) looks.GetArrayElementAtIndex(k).objectReferenceValue = art[all[i] + "_" + k];
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        Save(go);
    }
}

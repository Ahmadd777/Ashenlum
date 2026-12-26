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

        Dictionary<string, Sprite> art = G.Sheet("GreatLibrarian");
        // Her place on the page never changes. What moves is her head.
        var go = new GameObject("The Librarian") { layer = Foe };
        Transform nothing = new GameObject("Visual").transform, head = new GameObject("Head") { layer = Foe }.transform;
        nothing.SetParent(go.transform, false);
        head.SetParent(go.transform, false);
        SpriteRenderer sr = M.Renderer(head.gameObject, art["idle_0"], -3, G.skin);
        SpriteClips clips = M.Clips(head.gameObject, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.3f, true), ["idle2"] = (0.3f, true), ["blink"] = (0.08f, false), ["write"] = (0.12f, true), ["read"] = (0.2f, false), ["cry"] = (0.25f, false), ["tell"] = (0.15f, false), ["hurt"] = (0.3f, false), ["bow"] = (0.9f, false) });
        SpriteRenderer pupil = Look(go.transform, "Pupil", One("great_pupil", new Vector2(0.5f, 0.5f)), -3);
        pupil.sortingOrder = -2;
        // He can strike at her. It rings, and that is all.
        var hurt = new GameObject("Hurtbox") { layer = Foe };
        hurt.transform.SetParent(head, false);
        BoxCollider2D box = M.Box(hurt, new Vector2(9f, -6.4f), new Vector2(11f, 5f), true);
        var health = hurt.AddComponent<MireMotherHealth>();
        M.Set(health, "sprite", sr, "maxHp", 380, "flash0", 0.3f);
        EnemyHitbox contact = M.Hitbox(nothing, "Contact", Foe, new Vector2(0f, 60f), Vector2.one, 1);
        SpriteRenderer marker = M.Renderer(new GameObject("Shadow"), One("great_shadow", new Vector2(0.5f, 0.5f)), 43, flat);
        marker.transform.SetParent(go.transform, false);

        var hold = JsonUtility.FromJson<Hold>(File.ReadAllText("Tools/art/pixel/great_pen.json"));
        SpriteRenderer pen = Look(go.transform, "Pen", One("great_pen", new Vector2(hold.pen[0], hold.pen[1])), -2), bill = Look(go.transform, "Bill", One("great_bill", new Vector2(0.5f, 2f / 304f)), 3);
        EnemyHitbox peck = M.Hitbox(bill.transform, "Peck", Blow, new Vector2(0f, 4.4f), new Vector2(2.6f, 8.6f), 16);

        // What comes of it.
        SpriteRenderer red = Look(go.transform, "Stroke", Strip("strip_stroke", 22f / 30f), 3), black = Look(go.transform, "Thorns", Strip("strip_thorns_0", 1f / 30f), 3), edge = Look(go.transform, "Thorns at the edge", Strip("strip_thorns_0", 1f / 30f), 3),
            glint = Look(go.transform, "Glint", One("great_glint", new Vector2(0.5f, 0.5f)), 47);
        red.drawMode = black.drawMode = edge.drawMode = SpriteDrawMode.Tiled;
        EnemyHitbox prick = M.Hitbox(black.transform, "Prick", Blow, Vector2.zero, new Vector2(1f, 1.1f), 14), prick2 = M.Hitbox(edge.transform, "Prick", Blow, new Vector2(1.5f, 0.55f), new Vector2(3f, 1.1f), 14);
        Sentence line = Writes(go.transform);
        RedWord first = Reds(go.transform, "The red word"), next = Reds(go.transform, "The other red word");
        var word = new GameObject("The full stop") { layer = Foe };
        word.transform.SetParent(go.transform, false);
        Look(word.transform, "Look", One("great_stop", new Vector2(0.5f, 0.5f)), 0);
        var stop = word.AddComponent<DeadWord>();
        M.Set(stop, "box", M.Box(word, Vector2.zero, new Vector2(2f, 2f), true));

        var blows = new GameObject("Wind");
        blows.transform.SetParent(go.transform, false);
        var wind = blows.AddComponent<PageWind>();
        M.Set(wind, "streak", One("great_streak", new Vector2(0.5f, 0.5f)), "material", flat);
        blows.SetActive(false);

        var falls = new GameObject("Night");
        falls.transform.SetParent(go.transform, false);
        SpriteRenderer dark = Look(falls.transform, "Dark", M.Square, 45);
        dark.color = new Color(0.05f, 0.045f, 0.12f, 1f);
        dark.maskInteraction = SpriteMaskInteraction.VisibleOutsideMask;
        dark.transform.localPosition = new Vector3(14.2f, 6.5f, 0f);
        dark.transform.localScale = new Vector3(56f, 36f, 1f);
        var hole = new GameObject("His flame").AddComponent<SpriteMask>();
        hole.transform.SetParent(falls.transform, false);
        hole.sprite = One("great_round", new Vector2(0.5f, 0.5f));
        var night = falls.AddComponent<PageNight>();
        M.Set(night, "dark", dark, "flame", hole);
        falls.SetActive(false);

        var boss = go.AddComponent<Librarian>();
        M.Set(boss, "clips", clips, "visual", nothing, "sprite", sr, "health", health, "hurtbox", box, "contact", contact, "marker", marker,
            "glow", M.Light(go.transform, "Glow", new Vector2(0f, 3f), 7f, 0f), "lumens", M.Dropper(go.transform, 90, 110), "title", "The Librarian", "cry", (int)SoundId.LibrarianCry,
            "head", head, "pupil", pupil, "pen", pen, "bill", bill, "peck", peck, "line", line, "red", first, "second", next, "stop", stop, "quillPrefab", quill, "wind", wind, "night", night, "glint", glint,
            "stroke", red, "thorns", black, "margin", edge, "pricks", prick.GetComponent<BoxCollider2D>(), "marginPricks", prick2.GetComponent<BoxCollider2D>());
        G.List(boss, "grows", Enumerable.Range(0, 3).Select(i => Strip("strip_thorns_" + i, 1f / 30f)).ToArray());
        var seen = JsonUtility.FromJson<Eyes>(File.ReadAllText("Tools/art/pixel/great_eyes.json"));
        G.List(boss, "poses", seen.eyes.Select(e => art[e.name]).ToArray());
        var so = new SerializedObject(boss);
        SerializedProperty at = so.FindProperty("eyes");
        at.arraySize = seen.eyes.Length;
        for (int i = 0; i < seen.eyes.Length; i++) at.GetArrayElementAtIndex(i).vector2Value = new Vector2(seen.eyes[i].x, seen.eyes[i].y);
        so.ApplyModifiedPropertiesWithoutUndo();
        Save(go);
    }

    [System.Serializable] private class Hold { public float[] pen; }
    [System.Serializable] private class Eye { public string name; public float x, y; }
    [System.Serializable] private class Eyes { public Eye[] eyes; }

    // A word that is true while it stands. Its letters are cracked by the first blow and fall by the second.
    private static RedWord Reds(Transform parent, string name) {
        Dictionary<string, Sprite> signs = G.Sheet("GreatWords");
        var wide = JsonUtility.FromJson<Wide>(File.ReadAllText("Tools/art/pixel/great_words.json"));
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        var word = go.AddComponent<RedWord>();
        M.Set(word, "signs", wide.letters, "material", AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat"));
        G.List(word, "whole", wide.letters.Select(c => signs[c + "_0"]).ToArray());
        G.List(word, "cracked", wide.letters.Select(c => signs[c + "_1"]).ToArray());
        var so = new SerializedObject(word);
        SerializedProperty widths = so.FindProperty("wide");
        widths.arraySize = wide.wide.Length;
        for (int i = 0; i < wide.wide.Length; i++) widths.GetArrayElementAtIndex(i).floatValue = wide.wide[i];
        so.ApplyModifiedPropertiesWithoutUndo();
        return word;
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

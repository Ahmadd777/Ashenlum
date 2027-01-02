using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

// The living things in dots (Tools/art/pixel/foes.py). Run it again after every drawing: names, foot points and sizes are those of
// the painted ones, so the prefabs keep their boxes and their brains and only change their looks.
public static class PixelFoes {
    private const string Art = "Assets/Sprites/Pixel/Foes/", Notes = "Tools/art/pixel/sheets/foes/", Old = "Assets/Sprites/Enemies/", Skin = "Assets/mats/PixelFoe.mat";

    // Those that play their frames through SpriteClips: the new sheet lies over the painted file.
    private static readonly (string name, string over)[] Sheets = {
        ("FurnaceGrub", "Cinder"), ("SparkBat", "Cinder"), ("BellowsGolem", "Cinder"), ("ForgeWarden", "Cinder"), ("Gulper", "Mire"), ("Gloommoth", "Mire"), ("MireMother", "Mire"),
        ("GaleKite", "Spires"), ("StoneSentinel", "Spires"), ("HarpyMatriarch", "Spires"), ("Archivist", "DimArchive"), ("InkWraith", "DimArchive"), ("HollowLibrarian", "DimArchive"),
        ("GlassCrane", "MirrorLake"), ("DrownedKnight", "MirrorLake"), ("MirrorKnight", "MirrorLake"),
    };

    // Those with an Animator: their clips get new frames and honest times.
    private static readonly (string name, string prefab, string first)[] Animated = {
        ("Kiwi", "Kiwi/Kiwi", "walk_0"), ("Pegion", "Pegion/Pegion", "fly_0"), ("Harpy", "Harpy/Harpy", "idle_0"), ("Witch", "Witch/Witch", "idle_0"),
        ("Scavenger", "Scavenger/Scavenger", "walk_0"), ("CeilingShooter", "CeilingShooter/CeilingShooter", "idle_0"),
    };

    [Serializable] private class Clip { public string sheet, clip; public bool loop; public int end; public string[] frames; public int[] at; }
    [Serializable] private class Book { public Clip[] items; }
    // k: its size beside its painted self, 0 is as before. reach: how far the blow goes from its middle, in dots. below, above: where it lands, from the middle down and up.
    [Serializable] private class Size { public float k, reach, below, above; }

    // Distances of a brain that grow and shrink with the body. How far it sees does not.
    private static readonly string[] Distances = { "playerStopCheckRange", "headAhead" };

    private static Size SizeOf(string name) {
        var size = JsonUtility.FromJson<Size>(File.ReadAllText(Notes + name + ".json"));
        if (size.k <= 0f) size.k = 1f;
        return size;
    }

    [MenuItem("Ashenlum/Pixel world/Foes: bring them in and dress the prefabs")]
    public static void Build() {
        int n = 0;
        foreach ((string name, string over) in Sheets) {
            if (!File.Exists(Art + name + ".png")) continue;
            string path = $"Assets/Sprites/{over}/{name}.png";
            File.Copy(Art + name + ".png", path, true);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            Cut(path, name);
            n++;
        }
        var art = new Dictionary<string, Dictionary<string, Sprite>>();
        foreach ((string name, _, _) in Animated) {
            AssetDatabase.ImportAsset(Art + name + ".png");
            art[name] = Cut(Art + name + ".png", name);
            n++;
        }
        foreach (Clip c in JsonUtility.FromJson<Book>(File.ReadAllText(Notes + "Clips.json")).items) Write(c, art[c.sheet]);
        Prefabs(art);
        Beak(art["Scavenger"]);
        AssetDatabase.SaveAssets();
        Debug.Log($"[FOES] {n} creatures are in");
    }

    // The two clips of a bird that feeds, and nothing else of them (Feeding calls them by name).
    public static void Feeds() {
        Dictionary<string, Sprite> art = ArtSheetImporter.Load(Art + "Scavenger.png");
        foreach (Clip c in JsonUtility.FromJson<Book>(File.ReadAllText(Notes + "Clips.json")).items) if (c.clip is "Scavenger/Feed" or "Scavenger/Notice") Write(c, art);
        Beak(art);
        AssetDatabase.SaveAssets();
    }

    private static Dictionary<string, Sprite> Cut(string png, string name) {
        ArtSheetImporter.Import(png, Notes + name + ".json", PixelWorld.DotsPerUnit);
        var importer = (TextureImporter)AssetImporter.GetAtPath(png);
        PixelThings.Sharp(importer);
        // The root of a small creature is small too, so that its boxes follow. Its dots must stay as big as all others.
        importer.spritePixelsPerUnit = PixelWorld.DotsPerUnit * SizeOf(name).k;
        importer.SaveAndReimport();
        return ArtSheetImporter.Load(png);
    }

    private static void Write(Clip c, Dictionary<string, Sprite> art) {
        string path = Old + c.clip + ".anim";
        var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
        if (clip == null) AssetDatabase.CreateAsset(clip = new AnimationClip(), path);
        clip.frameRate = 100f;
        var keys = new ObjectReferenceKeyframe[c.frames.Length + 1];
        for (int i = 0; i < c.frames.Length; i++) keys[i] = new ObjectReferenceKeyframe { time = c.at[i] * 0.01f, value = art[c.frames[i]] };
        keys[c.frames.Length] = new ObjectReferenceKeyframe { time = (c.end - 1) * 0.01f, value = art[c.frames[^1]] };
        AnimationUtility.SetObjectReferenceCurve(clip, EditorCurveBinding.PPtrCurve("", typeof(SpriteRenderer), "m_Sprite"), keys);
        AnimationClipSettings set = AnimationUtility.GetAnimationClipSettings(clip);
        set.loopTime = c.loop;
        AnimationUtility.SetAnimationClipSettings(clip, set);
        EditorUtility.SetDirty(clip);
    }

    // The states of the beak in the floor, which StuckBeak calls by name, and the two ways down. Out of the last two it walks on by itself.
    private static void Beak(Dictionary<string, Sprite> art) {
        var brain = AssetDatabase.LoadAssetAtPath<AnimatorController>(Old + "Scavenger/Scavenger.controller");
        AnimatorStateMachine m = brain.layers[0].stateMachine;
        AnimatorState State(string name) => m.states.Select(s => s.state).FirstOrDefault(s => s.name == name);
        foreach (string name in new[] { "Stuck", "StuckHurt", "LiftOff", "Free", "Feed", "Notice" }) {
            AnimatorState s = State(name) ?? m.AddState(name);
            s.motion = AssetDatabase.LoadAssetAtPath<AnimationClip>(Old + "Scavenger/" + name + ".anim");
            if (s.transitions.Length > 0 || name.StartsWith("Stuck")) continue;
            foreach ((string when, string to) in new[] { ("IsPatroling", "Walk"), ("IsChasing", "Chase"), ("IsPreparing", "Prepare") }) {
                AnimatorStateTransition t = s.AddTransition(State(to));
                t.hasExitTime = false;
                t.duration = 0f;
                t.AddCondition(AnimatorConditionMode.If, 0f, when);
            }
        }
        EditorUtility.SetDirty(brain);

        Clip[] all = JsonUtility.FromJson<Book>(File.ReadAllText(Notes + "Clips.json")).items;
        const string Path = "Assets/prefabs/Enemies/Scavenger/Scavenger.prefab";
        GameObject root = PrefabUtility.LoadPrefabContents(Path);
        var so = new SerializedObject(root.GetComponentInChildren<StuckBeak>(true));
        foreach ((string clip, string pictures, string times) in new[] { ("Scavenger/Dead", "falls", "fallTimes"), ("Scavenger/StuckDead", "hangs", "hangTimes") }) {
            Clip c = all.First(x => x.clip == clip);
            SerializedProperty p = so.FindProperty(pictures), t = so.FindProperty(times);
            p.arraySize = t.arraySize = c.frames.Length;
            for (int i = 0; i < c.frames.Length; i++) {
                p.GetArrayElementAtIndex(i).objectReferenceValue = art[c.frames[i]];
                t.GetArrayElementAtIndex(i).floatValue = c.at[i] * 0.01f;
            }
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        PrefabUtility.SaveAsPrefabAsset(root, Path);
        PrefabUtility.UnloadPrefabContents(root);
    }

    [MenuItem("Ashenlum/Pixel world/Spark of a double blow")]
    public static void Spark() {
        const string Png = "Assets/Resources/Pixel/HitDouble.png";
        ArtSheetImporter.Import(Png, "Tools/art/pixel/HitDouble.json", PixelWorld.DotsPerUnit);
        var importer = (TextureImporter)AssetImporter.GetAtPath(Png);
        PixelThings.Sharp(importer);
        importer.SaveAndReimport();
    }

    private static void Prefabs(Dictionary<string, Dictionary<string, Sprite>> art) {
        var skin = AssetDatabase.LoadAssetAtPath<Material>(Skin);
        foreach (string guid in AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/prefabs" })) {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            var asset = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (asset.GetComponentInChildren<EnemyHealth>(true) == null) continue;
            GameObject root = PrefabUtility.LoadPrefabContents(path);
            foreach (EnemyHealth life in root.GetComponentsInChildren<EnemyHealth>(true)) {
                var r = life.GetComponentInChildren<SpriteRenderer>(true);
                if (r == null || r.sprite == null) continue;
                foreach ((string name, string prefab, string first) in Animated) {
                    if (path != "Assets/prefabs/Enemies/" + prefab + ".prefab") continue;
                    r.sprite = art[name][first];
                    Fit(root, SizeOf(name));
                    r.color = Color.white;
                    if (life.TryGetComponent(out Animator animator) && animator.runtimeAnimatorController is AnimatorController brain)
                        foreach (AnimatorControllerLayer layer in brain.layers)
                            foreach (ChildAnimatorState s in layer.stateMachine.states) s.state.speed = 1f;
                    if (name == "CeilingShooter" && !life.TryGetComponent(out SpriteClips _))
                        MireAssets.Clips(life.gameObject, r, art[name], "idle", new Dictionary<string, (float, bool)> { ["idle"] = (0.24f, true), ["shoot"] = (0.12f, true) });
                }
                if (AssetDatabase.GetAssetPath(r.sprite) is string file && (file.StartsWith(Art) || Sheets.Any(s => File.Exists(Art + s.name + ".png") && file == $"Assets/Sprites/{s.over}/{s.name}.png"))) r.sharedMaterial = skin;
            }
            PrefabUtility.SaveAsPrefabAsset(root, path);
            PrefabUtility.UnloadPrefabContents(root);
        }
    }

    // Can be run again: what was already made small is measured against what it is now.
    private static void Fit(GameObject root, Size size) {
        float grow = size.k / root.transform.localScale.x;
        root.transform.localScale = new Vector3(size.k, size.k, 1f);
        if (!Mathf.Approximately(grow, 1f))
            foreach (MonoBehaviour part in root.GetComponentsInChildren<MonoBehaviour>(true)) {
                if (part == null) continue;
                var so = new SerializedObject(part);
                foreach (string name in Distances)
                    if (so.FindProperty(name) is { propertyType: SerializedPropertyType.Float } p) p.floatValue *= grow;
                so.ApplyModifiedPropertiesWithoutUndo();
            }
        if (size.reach <= 0f) return;
        // The box that hits ends where the picture of the blow ends, a little before it.
        foreach (BoxCollider2D box in root.GetComponentsInChildren<BoxCollider2D>(true)) {
            if (box.name != "AttackPointRight" && box.name != "AttackPointLeft") continue;
            float side = box.name == "AttackPointRight" ? 1f : -1f, at = box.transform.localPosition.x;
            float near = side * (at + box.offset.x) - box.size.x * 0.5f, far = size.reach / PixelWorld.DotsPerUnit / size.k;
            float dot = 1f / PixelWorld.DotsPerUnit / size.k;
            box.size = new Vector2(far - near, (size.above + size.below) * dot);
            box.offset = new Vector2(side * (far + near) * 0.5f - at, (size.above - size.below) * 0.5f * dot - box.transform.localPosition.y);
        }
    }

    // The hero at his small size (Tools/art/pixel/small_hero.py, brought in by small_in.py). What he can jump and how fast he runs stays as it was.
    private const float HeroSize = 0.68f;

    [MenuItem("Ashenlum/Pixel world/Hero: bring the small one in")]
    public static void Hero() {
        foreach (string sheet in new[] { "Hero", "HeroHot" }) {
            string png = "Assets/Resources/Pixel/" + sheet + ".png";
            AssetDatabase.ImportAsset(png, ImportAssetOptions.ForceUpdate);
            ArtSheetImporter.Import(png, "Tools/art/pixel/" + sheet + ".json", PixelWorld.DotsPerUnit);
            var importer = (TextureImporter)AssetImporter.GetAtPath(png);
            PixelThings.Sharp(importer);
            importer.spritePixelsPerUnit = PixelWorld.DotsPerUnit * HeroSize;
            importer.SaveAndReimport();
        }
        const string Path = "Assets/prefabs/Player.prefab";
        GameObject root = PrefabUtility.LoadPrefabContents(Path);
        float grow = HeroSize / root.transform.localScale.x;
        root.transform.localScale = new Vector3(HeroSize, HeroSize, 1f);
        var so = new SerializedObject(root.GetComponent<PlayerMovement>());
        foreach (string name in new[] { "_groundCheckSize", "_wallCheckSize" }) so.FindProperty(name).vector2Value *= grow;
        so.ApplyModifiedPropertiesWithoutUndo();
        PrefabUtility.SaveAsPrefabAsset(root, Path);
        PrefabUtility.UnloadPrefabContents(root);
        AssetDatabase.SaveAssets();
        Debug.Log($"[HERO] {HeroSize}, was {HeroSize / grow}");
    }
}

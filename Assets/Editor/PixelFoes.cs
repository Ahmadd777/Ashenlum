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
        AssetDatabase.SaveAssets();
        Debug.Log($"[FOES] {n} creatures are in");
    }

    private static Dictionary<string, Sprite> Cut(string png, string name) {
        ArtSheetImporter.Import(png, Notes + name + ".json", PixelWorld.DotsPerUnit);
        PixelThings.Sharp((TextureImporter)AssetImporter.GetAtPath(png));
        return ArtSheetImporter.Load(png);
    }

    private static void Write(Clip c, Dictionary<string, Sprite> art) {
        string path = Old + c.clip + ".anim";
        var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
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
}

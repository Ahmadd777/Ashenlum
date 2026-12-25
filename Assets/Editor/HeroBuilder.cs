using System.Linq;
using UnityEditor;
using UnityEngine;

// Puts the drawings of Tools/art/dark/player.py into the hero: import settings of the fire, and the time of every frame.
// The animator plays these clips at its own speeds, so the time that counts is divided by them here.
public static class HeroBuilder {
    private const string Root = "Assets/Sprites/Player/";

    [MenuItem("Ashenlum/Build the hero")]
    public static void Build() {
        for (int i = 0; i < 8; i++) {
            var importer = AssetImporter.GetAtPath($"Assets/Resources/Player/Fire/frame{i:0000}.png") as TextureImporter;
            if (importer == null) { Debug.LogError("[HeroBuilder] no fire, run Tools/art/dark/player.py Fire"); return; }
            var settings = new TextureImporterSettings();
            importer.ReadTextureSettings(settings);
            settings.textureType = TextureImporterType.Sprite;
            settings.spriteMode = (int)SpriteImportMode.Single;
            settings.spriteAlignment = (int)SpriteAlignment.Custom;
            settings.spritePivot = new Vector2(0.5f, 28f / 260f);
            settings.spritePixelsPerUnit = 100f;
            settings.spriteMeshType = SpriteMeshType.FullRect;
            settings.mipmapEnabled = false;
            settings.alphaIsTransparency = true;
            settings.wrapMode = TextureWrapMode.Clamp;
            importer.SetTextureSettings(settings);
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.SaveAndReimport();
        }

        Clip("Idle/Idle.anim", "Idle", 0.13f, 0.22f, true, 0, 1, 2, 3);
        Clip("Run/Running.anim", "Run", 0.13f, 0.058f, true, 0, 1, 2, 3, 4, 5, 6, 7);
        Clip("Jump/jump.anim", "Jump", 0.13f, 0.12f, true, 0, 1, 2);
        Clip("Fall/Fall.anim", "Fall", 0.13f, 0.09f, true, 0, 1, 2);
        Clip("Run/DashPrep.anim", "Run", 1f, 1f, true, 3);
        AssetDatabase.SaveAssets();
        Debug.Log("[HeroBuilder] done");
    }

    // seconds: how long one frame is really seen, at the speed the animator plays it.
    private static void Clip(string path, string folder, float speed, float seconds, bool loop, params int[] frames) {
        var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(Root + path);
        var binding = EditorCurveBinding.PPtrCurve("", typeof(SpriteRenderer), "m_Sprite");
        float step = seconds * speed;
        var keys = frames.Select((f, i) => new ObjectReferenceKeyframe { time = i * step, value = Frame(folder, f) }).ToList();
        // The last frame has to be held as long as the others, or the step limps.
        keys.Add(new ObjectReferenceKeyframe { time = frames.Length * step, value = Frame(folder, frames[^1]) });
        clip.frameRate = 1f / step;
        AnimationUtility.SetObjectReferenceCurve(clip, binding, keys.ToArray());
        AnimationClipSettings settings = AnimationUtility.GetAnimationClipSettings(clip);
        settings.loopTime = loop;
        settings.stopTime = frames.Length * step;
        AnimationUtility.SetAnimationClipSettings(clip, settings);
        EditorUtility.SetDirty(clip);
    }

    private static Sprite Frame(string folder, int i) {
        string path = $"{Root}{folder}/frame{i:0000}.png";
        Sprite sprite = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().FirstOrDefault();
        if (sprite == null) Debug.LogError($"[HeroBuilder] no sprite in {path}");
        return sprite;
    }
}

using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

// Puts Assets/Sound/Effects into the bank: Dash_1.wav and Dash_2.wav become two takes of SoundId.Dash.
// How loud each one is was settled when it was made (Tools/audio/effects.py), so they all go in at one volume.
public static class AudioBuilder {
    private const string Effects = "Assets/Sound/Effects", Music = "Assets/Resources/Music", BankPath = "Assets/Sound/Sound Bank.asset";

    // Asked for every frame, or by a whole row of things at once.
    private static readonly Dictionary<string, float> gaps = new() {
        { "WallSlide", 0.32f }, { "KingWarn", 0.12f }, { "KingBeam", 0.08f }, { "Interact", 0.15f }, { "WardenFloor", 0.6f }, { "Steam", 0.2f }, { "MotherReed", 0.08f },
    };

    // The recordings that were here first, set against everything new.
    private static readonly Dictionary<SoundId, float> recorded = new() {
        { SoundId.Footstep, 0.4f }, { SoundId.Jump, 0.75f }, { SoundId.Land, 0.5f }, { SoundId.UIClick, 0.9f },
    };

    // What his own hands do: never drowned by the music.
    private static readonly HashSet<string> hands = new() { "Attack", "HitDealt", "Kill", "SwingFist", "SwingSpear", "SwingKatana", "DrawCut", "Lance" };

    [MenuItem("Ashenlum/Build the sound bank")]
    public static void Build() {
        Import(Music, true);
        Import(Effects, false);

        var bank = AssetDatabase.LoadAssetAtPath<SoundBank>(BankPath);
        var so = new SerializedObject(bank);
        SerializedProperty entries = so.FindProperty("entries");
        int made = 0;

        foreach (IGrouping<string, string> takes in Files(Effects).GroupBy(p => Path.GetFileNameWithoutExtension(p).Split('_')[0])) {
            if (!System.Enum.TryParse(takes.Key, out SoundId id)) { Debug.LogError($"[AudioBuilder] No SoundId called {takes.Key}."); continue; }

            SerializedProperty e = null;
            for (int i = 0; i < entries.arraySize; i++)
                if (entries.GetArrayElementAtIndex(i).FindPropertyRelative("id").intValue == (int)id) e = entries.GetArrayElementAtIndex(i);
            if (e == null) {
                entries.arraySize++;
                e = entries.GetArrayElementAtIndex(entries.arraySize - 1);
            }

            e.FindPropertyRelative("id").intValue = (int)id;
            e.FindPropertyRelative("volume").floatValue = hands.Contains(takes.Key) ? 1f : takes.Key.StartsWith("Voice") ? 0.8f : 0.6f;
            e.FindPropertyRelative("pitchVariance").floatValue = 0.05f;
            e.FindPropertyRelative("minInterval").floatValue = gaps.TryGetValue(takes.Key, out float gap) ? gap : 0.05f;
            SerializedProperty clips = e.FindPropertyRelative("clips");
            string[] files = takes.OrderBy(p => p).ToArray();
            clips.arraySize = files.Length;
            for (int i = 0; i < files.Length; i++) clips.GetArrayElementAtIndex(i).objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>(files[i]);
            made++;
        }

        for (int i = 0; i < entries.arraySize; i++) {
            SerializedProperty e = entries.GetArrayElementAtIndex(i);
            if (recorded.TryGetValue((SoundId)e.FindPropertyRelative("id").intValue, out float volume)) e.FindPropertyRelative("volume").floatValue = volume;
        }

        so.ApplyModifiedPropertiesWithoutUndo();
        EditorUtility.SetDirty(bank);
        AssetDatabase.SaveAssets();
        Debug.Log($"[AudioBuilder] {made} sounds in the bank.");
    }

    private static IEnumerable<string> Files(string folder) => AssetDatabase.FindAssets("t:AudioClip", new[] { folder }).Select(AssetDatabase.GUIDToAssetPath).Distinct();

    private static void Import(string folder, bool music) {
        foreach (string path in Files(folder)) {
            var importer = (AudioImporter)AssetImporter.GetAtPath(path);
            AudioImporterSampleSettings s = importer.defaultSampleSettings;
            // Music is read from disk as it plays; a hit has to be ready the moment it lands.
            AudioClipLoadType load = music ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad;
            AudioCompressionFormat format = music ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM;
            if (s.loadType == load && s.compressionFormat == format) continue;
            s.loadType = load;
            s.compressionFormat = format;
            s.quality = 0.6f;
            importer.defaultSampleSettings = s;
            importer.SaveAndReimport();
        }
    }
}

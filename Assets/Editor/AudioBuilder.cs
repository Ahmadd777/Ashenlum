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
        { "Footstep", 0.12f }, { "FootstepStone", 0.12f }, { "FootstepWood", 0.12f }, { "Jump", 0.08f }, { "Land", 0.1f }, { "LandHard", 0.2f },
        { "Pickup", 0.03f }, { "UIClick", 0f }, { "WallSlide", 0.24f }, { "Interact", 0.15f }, { "RunStop", 0.3f }, { "ClothTurn", 0.12f },
        { "ScavengerAlert", 1f }, { "PegionAlert", 1f }, { "KiwiAlert", 1f }, { "WeaverAlert", 3f }, { "WeaverSway", 2f }, { "PanCreak", 1.4f },
        { "WeigherStuck", 0.3f }, { "WeigherStuckLong", 0.8f }, { "WeigherCount", 1f }, { "WeigherCountTwo", 1f }, { "WeigherEye", 1f }, { "WeigherStep", 0.1f }, { "WeigherSpent", 0.5f }, { "VoiceSoft", 0.12f }, { "VoiceDealer", 0.11f }, { "VoiceBird", 0.11f }, { "VoiceSmith", 0.13f }, { "VoiceOld", 0.13f },
        { "VoiceWeigher", 0.16f }, { "Break", 0.08f }, { "Ignite", 0.1f }, { "Heal", 0.5f }, { "Death", 1f }, { "Arrive", 1f },
        { "Rest", 1f }, { "DoubleJump", 0.08f }, { "Dash", 0.1f }, { "Attack", 0.06f }, { "SwingFist", 0.06f }, { "SwingSpear", 0.06f },
        { "SwingKatana", 0.06f }, { "HitFleshHeavy", 0.06f }, { "HitFleshLast", 0.06f }, { "HitBoneHeavy", 0.06f }, { "HitBoneLast", 0.06f }, { "HitWoodHeavy", 0.06f },
        { "HitWoodLast", 0.06f }, { "HitStoneHeavy", 0.06f }, { "HitStoneLast", 0.06f }, { "Clang", 0.08f }, { "ClangWall", 0.15f }, { "HitTaken", 0.1f },
        { "Kill", 0.08f }, { "ScavengerStep", 0.15f }, { "ScavengerTell", 0.1f }, { "ScavengerAttack", 0.1f }, { "ScavengerHurt", 0.1f }, { "ScavengerDeath", 0.1f },
        { "PegionWing", 0.12f }, { "PegionTell", 0.1f }, { "PegionAttack", 0.1f }, { "PegionHurt", 0.1f }, { "PegionDeath", 0.1f }, { "KiwiStep", 0.1f },
        { "KiwiTell", 0.1f }, { "KiwiAttack", 0.1f }, { "KiwiHurt", 0.1f }, { "KiwiDeath", 0.1f }, { "WeaverTell", 0.1f }, { "WeaverAttack", 0.1f },
        { "WeaverStick", 0.1f }, { "WeaverHurt", 0.1f }, { "WeaverDeath", 0.1f }, { "TextOpen", 0.1f }, { "TextNext", 0.08f }, { "TextClose", 0.1f },
        { "WeigherHurt", 0.6f }, { "PanRise", 0.3f }, { "KiwiRun", 0.3f }, { "KiwiSkid", 0.3f }, { "KiwiTurn", 0.2f }, { "HitDouble", 0.1f }, { "HitUnder", 0.06f },
        { "ScavengerStuck", 0.3f }, { "ScavengerTug", 0.05f }, { "KingWarn", 0.12f }, { "KingBeam", 0.08f }, { "WardenFloor", 0.6f }, { "Steam", 0.2f },
        { "MotherReed", 0.08f }, { "SleeperBreath", 0f }, { "SleeperTwitch", 0.4f }, { "SleeperStir", 3f }, { "ColdRoots", 0.1f }, { "FireTongue", 0.2f }, { "FlameUp", 0.5f }, { "FlameDown", 0.5f },
    };

    // What his own hands do: never drowned by the music.
    private static readonly HashSet<string> hands = new() { "Attack", "HitDealt", "Kill", "SwingFist", "SwingSpear", "SwingKatana", "DrawCut", "Lance", "FireTongue" };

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
            e.FindPropertyRelative("volume").floatValue = hands.Contains(takes.Key) || takes.Key.StartsWith("Hit") || takes.Key.StartsWith("Weigher") || takes.Key.Contains("Tell") ? 1f : takes.Key.StartsWith("Voice") ? 0.8f : 0.6f;
            e.FindPropertyRelative("pitchVariance").floatValue = Pitch(takes.Key);
            e.FindPropertyRelative("minInterval").floatValue = gaps.TryGetValue(takes.Key, out float gap) ? gap : 0.05f;
            SerializedProperty clips = e.FindPropertyRelative("clips");
            string[] files = takes.OrderBy(p => p).ToArray();
            clips.arraySize = files.Length;
            for (int i = 0; i < files.Length; i++) clips.GetArrayElementAtIndex(i).objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>(files[i]);
            made++;
        }

        so.ApplyModifiedPropertiesWithoutUndo();
        EditorUtility.SetDirty(bank);
        AssetDatabase.SaveAssets();
        Debug.Log($"[AudioBuilder] {made} sounds in the bank.");
    }

    private static IEnumerable<string> Files(string folder) => AssetDatabase.FindAssets("t:AudioClip", new[] { folder }).Select(AssetDatabase.GUIDToAssetPath).Distinct();

    // A warning is as long as its wind-up, and pitch changes length. Scenes and single notes do not vary at all.
    private static readonly string[] exact = { "Tell", "KiwiRun", "WeigherSquat", "WeigherDraw", "WeigherShadow" }, still = { "Bird", "Flame", "Hearth", "Frost", "GoalNote", "TuneNote", "WeigherEnd", "WeigherTurn", "WeigherCount", "WeigherEye", "WeigherOutwitted", "Arrive", "Rest", "Death", "BurstCharge", "GateShut" };
    private static float Pitch(string q) => exact.Any(q.Contains) ? 0.02f : still.Any(q.StartsWith) ? 0f : q.StartsWith("Voice") ? 0.03f : 0.05f;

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

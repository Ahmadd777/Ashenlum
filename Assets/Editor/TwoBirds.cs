using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

// The Weaver's clips as they were filmed (Docs/Studio/Animation/foes/Clips_weaver.json), laid into her prefab. Everything else about her stays. Can be run again.
public static class TwoBirds {
    private const string Png = "Assets/Sprites/Pixel/Foes/Weaver.png", Prefab = "Assets/prefabs/Enemies/Town/Weaver.prefab";

    private static readonly (string name, float time, bool loop, string frames)[] Runs = {
        ("hang", 0.16f, true, "sway_0 sway_1 sway_2 sway_3 sway_4 sway_5 sway_6 sway_7"),
        ("mend", 0.11f, true, "mend_0 mend_0 mend_0 mend_1 mend_2 mend_2 mend_1 mend_0 sway_0 sway_1 sway_2 sway_3 sway_4"),
        ("tell", 0.05f, false, "shiver_0 shiver_1 shiver_2 shiver_3 shiver_4 shiver_5 shiver_6 shiver_7 shiver_8 shiver_9 shiver_10 shiver_11 shiver_12 shiver_13 shiver_14 shiver_13"),
        ("dive", 0.03f, false, "fall_0 fall_1 fall_2 fall_3"),
        ("stuck", 0.0893f, false, "flail_0 flail_1 flail_2 flail_3 flail_4 flail_5 flail_6 flail_7 flail_8 flail_9 flail_10 flail_11 sway_7 sway_0"),
        ("climb", 0.07f, true, "haul_0 haul_1 haul_2 haul_3 haul_4 haul_5"),
        ("hurt", 0.06f, false, "hurt_0 hurt_1 hurt_2"),
    };

    [MenuItem("Ashenlum/Pixel world/Weaver: her new pictures")]
    public static void Weaver() {
        ArtSheetImporter.Import(Png, "Tools/art/pixel/sheets/foes/Weaver.json", PixelWorld.DotsPerUnit);
        var importer = (TextureImporter)AssetImporter.GetAtPath(Png);
        PixelThings.Sharp(importer);
        importer.SaveAndReimport();
        Dictionary<string, Sprite> art = ArtSheetImporter.Load(Png);
        GameObject root = PrefabUtility.LoadPrefabContents(Prefab);
        var so = new SerializedObject(root.GetComponentInChildren<SpriteClips>(true));
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = Runs.Length;
        for (int i = 0; i < Runs.Length; i++) {
            SerializedProperty c = list.GetArrayElementAtIndex(i), frames = c.FindPropertyRelative("frames");
            string[] names = Runs[i].frames.Split(' ');
            c.FindPropertyRelative("name").stringValue = Runs[i].name;
            c.FindPropertyRelative("frameTime").floatValue = Runs[i].time;
            c.FindPropertyRelative("loop").boolValue = Runs[i].loop;
            frames.arraySize = names.Length;
            for (int n = 0; n < names.Length; n++) frames.GetArrayElementAtIndex(n).objectReferenceValue = art[names[n]];
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        root.GetComponentInChildren<SpriteRenderer>(true).sprite = art["hang_0"];
        PrefabUtility.SaveAsPrefabAsset(root, Prefab);
        PrefabUtility.UnloadPrefabContents(root);
        Debug.Log("[BIRDS] the weaver");
    }
}

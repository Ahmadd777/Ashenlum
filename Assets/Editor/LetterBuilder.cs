using System.IO;
using System.Text;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;

// Makes the dot letters out of Assets/Fonts/Dots*.ttf and puts them into every prefab and scene.
public static class LetterBuilder {
    private const string Home = "Assets/Resources/Pixel/";
    private const string Letters = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?'\":;-\u2013\u2014()/%+=<>[]&*_#|\u00d7\u2026\u2022\u2192\u2190\u2191\u2193\u2019\u2018\u201c\u201d";

    [MenuItem("Ashenlum/Letters/Build the dot letters")]
    public static void Build() {
        Make("DotsSmall", 10, 256);
        Make("DotsTall", 16, 256);
        Make("DotsGreat", 32, 512);
        AssetDatabase.SaveAssets();
    }

    private static void Make(string name, int em, int sheet) {
        string ttf = "Assets/Fonts/" + name + ".ttf", path = Home + name + ".asset";
        AssetDatabase.ImportAsset(ttf);
        var source = AssetDatabase.LoadAssetAtPath<Font>(ttf);
        TMP_FontAsset f = TMP_FontAsset.CreateFontAsset(source, em, 4, GlyphRenderMode.RASTER, sheet, sheet, AtlasPopulationMode.Dynamic, false);
        f.TryAddCharacters(Letters, out string missing);
        f.atlasPopulationMode = AtlasPopulationMode.Static;
        f.name = name;
        Texture2D atlas = f.atlasTexture;
        atlas.name = name + " sheet";
        atlas.filterMode = FilterMode.Point;
        var skin = new Material(Shader.Find("Ashenlum/Dots")) { name = name + " skin", mainTexture = atlas };
        f.material = skin;
        // Old references stay whole: what is inside an asset that exists is changed, not the asset.
        var there = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(path);
        if (there == null) {
            AssetDatabase.CreateAsset(f, path);
            AssetDatabase.AddObjectToAsset(atlas, f);
            AssetDatabase.AddObjectToAsset(skin, f);
        } else {
            foreach (Object o in AssetDatabase.LoadAllAssetsAtPath(path)) if (o is Texture2D || o is Material) Object.DestroyImmediate(o, true);
            AssetDatabase.AddObjectToAsset(atlas, there);
            AssetDatabase.AddObjectToAsset(skin, there);
            EditorUtility.CopySerialized(f, there);
            EditorUtility.SetDirty(there);
        }
        Debug.Log($"[LETTERS] {name}: {f.characterTable.Count} letters, line {f.faceInfo.lineHeight}, up {f.faceInfo.ascentLine}, missing '{missing}'");
    }

    [MenuItem("Ashenlum/Letters/Put them everywhere")]
    public static string Everywhere() {
        var told = new StringBuilder();
        for (int round = 0; round < 2; round++)                                     // a prefab inside another one comes right in the second round
            foreach (string guid in AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/prefabs", "Assets/Resources" })) {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                if (AssetDatabase.LoadAssetAtPath<GameObject>(path).GetComponentsInChildren<TMP_Text>(true).Length == 0) continue;
                GameObject root = PrefabUtility.LoadPrefabContents(path);
                int n = Put(root.GetComponentsInChildren<TMP_Text>(true));
                if (n > 0) { PrefabUtility.SaveAsPrefabAsset(root, path); told.Append($"{Path.GetFileNameWithoutExtension(path)} {n}, "); }
                PrefabUtility.UnloadPrefabContents(root);
            }
        foreach (EditorBuildSettingsScene s in EditorBuildSettings.scenes) {
            if (!s.enabled) continue;
            var scene = EditorSceneManager.OpenScene(s.path);
            int n = Put(Object.FindObjectsByType<TMP_Text>(FindObjectsInactive.Include, FindObjectsSortMode.None));
            if (n == 0) continue;
            told.Append($"{scene.name} {n}, ");
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
        }
        Debug.Log("[LETTERS] " + told);
        return told.ToString();
    }

    private static int Put(TMP_Text[] all) {
        int n = 0;
        foreach (TMP_Text t in all) {
            if (DotLetters.Is(t)) continue;
            DotLetters.Set(t);
            EditorUtility.SetDirty(t);
            if (PrefabUtility.IsPartOfPrefabInstance(t)) PrefabUtility.RecordPrefabInstancePropertyModifications(t);
            n++;
        }
        return n;
    }
}

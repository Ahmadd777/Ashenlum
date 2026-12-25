using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Lays the ink over the game: one material, and one pass at the very end of the renderer. The strokes come from
// Tools/art/dark/hatch.py. The interface is drawn after it and stays clean.
public static class InkBuilder {
    private const string Strokes = "Assets/Sprites/World/Ink/Hatch.png", Ink = "Assets/Shaders/Ink.mat", Renderer = "Assets/URP/URP_Renderer.asset";

    [MenuItem("Ashenlum/Lay the ink over the game")]
    public static void Build() {
        var importer = (TextureImporter)AssetImporter.GetAtPath(Strokes);
        importer.textureType = TextureImporterType.Default;
        importer.sRGBTexture = false;
        importer.wrapMode = TextureWrapMode.Repeat;
        importer.filterMode = FilterMode.Bilinear;
        // A smaller copy would be an even grey, and an even grey has no strokes in it.
        importer.mipmapEnabled = false;
        importer.maxTextureSize = 2048;
        importer.textureCompression = TextureImporterCompression.CompressedHQ;
        importer.SaveAndReimport();

        var material = AssetDatabase.LoadAssetAtPath<Material>(Ink);
        if (material == null) { material = new Material(Shader.Find("Ashenlum/Ink")); AssetDatabase.CreateAsset(material, Ink); }
        material.SetTexture("_Hatch", AssetDatabase.LoadAssetAtPath<Texture2D>(Strokes));

        var data = AssetDatabase.LoadAssetAtPath<ScriptableRendererData>(Renderer);
        var pass = data.rendererFeatures.OfType<FullScreenPassRendererFeature>().FirstOrDefault();
        if (pass == null) {
            pass = ScriptableObject.CreateInstance<FullScreenPassRendererFeature>();
            pass.name = "Ink";
            AssetDatabase.AddObjectToAsset(pass, data);
            AssetDatabase.TryGetGUIDAndLocalFileIdentifier(pass, out string _, out long id);
            var so = new SerializedObject(data);
            SerializedProperty list = so.FindProperty("m_RendererFeatures"), map = so.FindProperty("m_RendererFeatureMap");
            list.arraySize++;
            list.GetArrayElementAtIndex(list.arraySize - 1).objectReferenceValue = pass;
            map.arraySize++;
            map.GetArrayElementAtIndex(map.arraySize - 1).longValue = id;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
        pass.injectionPoint = FullScreenPassRendererFeature.InjectionPoint.AfterRenderingPostProcessing;
        pass.fetchColorBuffer = true;
        pass.requirements = ScriptableRenderPassInput.None;
        pass.passMaterial = material;
        EditorUtility.SetDirty(pass);
        EditorUtility.SetDirty(data);
        AssetDatabase.SaveAssets();
        Debug.Log("[InkBuilder] the ink is on");
    }
}

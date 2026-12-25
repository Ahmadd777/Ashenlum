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
        if (pass == null) pass = Add<FullScreenPassRendererFeature>(data, "Ink");
        Words(data);
        pass.injectionPoint = FullScreenPassRendererFeature.InjectionPoint.AfterRenderingPostProcessing;
        pass.fetchColorBuffer = true;
        pass.requirements = ScriptableRenderPassInput.None;
        pass.passMaterial = material;
        EditorUtility.SetDirty(pass);
        EditorUtility.SetDirty(data);
        // Every enemy and boss shares this one material, so all of them get their edge at once.
        var foes = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/EnemyFlashLit.mat");
        foes.shader = Shader.Find("Ashenlum/Foe");
        EditorUtility.SetDirty(foes);
        AssetDatabase.SaveAssets();
        Debug.Log("[InkBuilder] the ink is on");
    }

    // Words in the world are left out of the picture and drawn once more on top of the ink. It has to come after
    // the ink in the list: both run at the same moment, in this order.
    private static void Words(ScriptableRendererData data) {
        int layer = LayerMask.NameToLayer(WorldWords.LayerName);
        if (layer < 0) {
            var tags = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]);
            SerializedProperty layers = tags.FindProperty("layers");
            for (layer = 8; layer < 32; layer++) if (string.IsNullOrEmpty(layers.GetArrayElementAtIndex(layer).stringValue)) break;
            layers.GetArrayElementAtIndex(layer).stringValue = WorldWords.LayerName;
            tags.ApplyModifiedPropertiesWithoutUndo();
        }

        var words = data.rendererFeatures.OfType<RenderObjects>().FirstOrDefault();
        if (words == null) words = Add<RenderObjects>(data, "Words");
        words.settings.passTag = "Words";
        words.settings.Event = RenderPassEvent.AfterRenderingPostProcessing;
        words.settings.filterSettings.RenderQueueType = RenderQueueType.Transparent;
        words.settings.filterSettings.LayerMask = 1 << layer;
        EditorUtility.SetDirty(words);

        var so = new SerializedObject(data);
        so.FindProperty("m_LayerMask").intValue = ~(1 << layer);
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static T Add<T>(ScriptableRendererData data, string name) where T : ScriptableRendererFeature {
        T feature = ScriptableObject.CreateInstance<T>();
        feature.name = name;
        AssetDatabase.AddObjectToAsset(feature, data);
        AssetDatabase.TryGetGUIDAndLocalFileIdentifier(feature, out string _, out long id);
        var so = new SerializedObject(data);
        SerializedProperty list = so.FindProperty("m_RendererFeatures"), map = so.FindProperty("m_RendererFeatureMap");
        list.arraySize++;
        list.GetArrayElementAtIndex(list.arraySize - 1).objectReferenceValue = feature;
        map.arraySize++;
        map.GetArrayElementAtIndex(map.arraySize - 1).longValue = id;
        so.ApplyModifiedPropertiesWithoutUndo();
        return feature;
    }
}

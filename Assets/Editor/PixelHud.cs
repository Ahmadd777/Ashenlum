using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

// What stands on the screen all the time, in dots (Tools/art/pixel/hud.py): his skull, a short bar, the marks of the dash and the two gifts.
// Small on purpose. The picture belongs to the room. Can be run again after every drawing.
public static class PixelHud {
    private const string Png = "Assets/Sprites/Pixel/Hud.png", Path = "Assets/prefabs/UI/UI Canvas.prefab";
    // The canvas is 1920 wide and the picture 640 dots.
    private const float Dot = 3f;

    [MenuItem("Ashenlum/Pixel world/Life bar: bring it in")]
    public static void Build() {
        AssetDatabase.ImportAsset(Png, ImportAssetOptions.ForceUpdate);
        ArtSheetImporter.Import(Png, "Tools/art/pixel/Hud.json", PixelWorld.DotsPerUnit);
        PixelThings.Sharp((TextureImporter)AssetImporter.GetAtPath(Png));
        var art = ArtSheetImporter.Load(Png);

        GameObject root = PrefabUtility.LoadPrefabContents(Path);
        var bar = root.GetComponentInChildren<HealthBar>(true);
        var so = new SerializedObject(bar);
        var health = (RectTransform)so.FindProperty("barTransform").objectReferenceValue;
        health.localScale = Vector3.one;
        health.anchoredPosition = new Vector2(29f, -14f) * Dot;
        health.sizeDelta = new Vector2(88f, 4f) * Dot;

        // One black dot around it, behind everything else.
        Transform edge = health.Find("Edge");
        if (edge == null) {
            edge = new GameObject("Edge", typeof(RectTransform), typeof(Image)).transform;
            edge.SetParent(health, false);
        }
        edge.SetAsFirstSibling();
        var e = (RectTransform)edge;
        e.anchorMin = Vector2.zero;
        e.anchorMax = Vector2.one;
        e.offsetMin = Vector2.one * -Dot;
        e.offsetMax = Vector2.one * Dot;
        edge.GetComponent<Image>().color = Hex("0a090d");
        edge.GetComponent<Image>().raycastTarget = false;
        foreach (string old in new[] { "HealthBarSide_R", "HealthBarSide_L", "HealthBarBot", "HealthBarTop" }) health.Find(old).gameObject.SetActive(false);
        Tint(health, "Easein Healthbar/Back", "1f1c22");
        Tint(health, "Easein Healthbar/Fill", "7a2f26");
        Tint(health, "Healthbar/Fill", "a89c86");

        var icon = (Image)so.FindProperty("stabilityIcon").objectReferenceValue;
        Put(icon, art["face_0"], new Vector2(-13f, 2f));
        so.FindProperty("highIcon").objectReferenceValue = art["face_0"];
        so.FindProperty("midIcon").objectReferenceValue = art["face_1"];
        so.FindProperty("lowIcon").objectReferenceValue = art["face_2"];
        // The nearer to death, the hotter: the bar burns with him.
        so.FindProperty("highColor").colorValue = Hex("a89c86");
        so.FindProperty("midColor").colorValue = Hex("d0883c");
        so.FindProperty("lowColor").colorValue = Hex("ff7a1c");
        so.FindProperty("widthPerHP").floatValue = 88f * Dot / 100f;
        so.ApplyModifiedPropertiesWithoutUndo();

        var gifts = (RectTransform)health.Find("Cooldowns");
        foreach (LayoutGroup group in gifts.GetComponentsInChildren<LayoutGroup>(true)) group.enabled = false;
        gifts.anchoredPosition = new Vector2(0f, -10f * Dot);
        Row(gifts, "VentCooldown", 11f);
        Row(gifts, "AbilityCooldown", 25f);
        Row(gifts, "DashPips", 38f);
        foreach (string part in new[] { "AbilityIcon", "AbilityIconMeter" }) {
            Put(gifts.Find("VentCooldown/" + part).GetComponent<Image>(), art["burst"], Vector2.zero);
            // Its picture is that of the gift he carries, set by the game. Those are square.
            var carried = gifts.Find("AbilityCooldown/" + part).GetComponent<Image>();
            Put(carried, art["shot"], Vector2.zero);
            carried.rectTransform.sizeDelta = Vector2.one * (11f * Dot);
        }
        float at = 0f;
        foreach (DashPipUI pip in gifts.GetComponentsInChildren<DashPipUI>(true)) {
            var place = (RectTransform)pip.transform;
            place.localScale = Vector3.one;
            place.anchorMin = place.anchorMax = new Vector2(0f, 0.5f);
            place.anchoredPosition = new Vector2(at, 0f);
            at += 7f * Dot;
            var front = (Image)new SerializedObject(pip).FindProperty("front").objectReferenceValue;
            foreach (Image i in pip.GetComponentsInChildren<Image>(true)) Put(i, art[i == front ? "pip_on" : "pip_off"], Vector2.zero);
        }

        PrefabUtility.SaveAsPrefabAsset(root, Path);
        PrefabUtility.UnloadPrefabContents(root);
        AssetDatabase.SaveAssets();
        Debug.Log("[HUD] the life bar is in dots");
    }

    private static void Row(Transform gifts, string name, float x) {
        var t = (RectTransform)gifts.Find(name);
        t.anchorMin = t.anchorMax = new Vector2(0f, 0.5f);
        t.pivot = new Vector2(0.5f, 0.5f);
        t.localScale = Vector3.one;
        t.anchoredPosition = new Vector2(x * Dot, 0f);
        t.sizeDelta = Vector2.one * (11f * Dot);
    }

    private static void Put(Image image, Sprite sprite, Vector2 at) {
        image.sprite = sprite;
        image.preserveAspect = false;
        RectTransform t = image.rectTransform;
        t.localScale = Vector3.one;
        t.sizeDelta = sprite.rect.size * Dot;
        // An odd number of dots has its middle inside a dot. Half a dot over, and all of them lie in the grid of the picture.
        t.anchoredPosition = at * Dot + new Vector2(sprite.rect.width % 2f, sprite.rect.height % 2f) * (Dot * 0.5f);
    }

    private static void Tint(Transform health, string path, string hex) => health.Find(path).GetComponent<Image>().color = Hex(hex);

    private static Color Hex(string hex) => ColorUtility.TryParseHtmlString("#" + hex, out Color c) ? c : Color.magenta;
}

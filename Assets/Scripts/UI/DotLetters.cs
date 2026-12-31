using TMPro;
using UnityEngine;

// Every word of the game stands in letters made of dots, and a dot of a letter is as big as a dot of the picture. There are three cuts:
// Small for reading, Tall for names and buttons, Great for the title of a place. The size somebody asks for only chooses between them.
// Drawn by Tools/art/pixel/fonts.py, built by Ashenlum > Letters.
public static class DotLetters {
    // Lines of a cut in dots, from one line to the next.
    private static readonly (string name, float em, float upTo)[] Cuts = { ("DotsSmall", 10f, 8.5f), ("DotsTall", 16f, 18f), ("DotsGreat", 32f, 999f) };
    private static readonly TMP_FontAsset[] fonts = new TMP_FontAsset[3];

    // One dot on a canvas of 1920, and one in the world in the points of the font: ten points are a unit, a unit is sixteen dots.
    private const float OnCanvas = 3f, InWorld = 10f / 16f;

    public static TMP_FontAsset Font(int cut) {
        if (fonts[cut] == null) fonts[cut] = Resources.Load<TMP_FontAsset>("Pixel/" + Cuts[cut].name);
        return fonts[cut];
    }

    public static float Dot(TMP_Text t) => t is TextMeshProUGUI ? OnCanvas : InWorld / Mathf.Max(0.001f, Mathf.Abs(t.transform.lossyScale.y));

    public static void Set(TMP_Text t) => Set(t, t.enableAutoSizing ? t.fontSizeMax : t.fontSize);

    public static void Set(TMP_Text t, float size) {
        float dot = Dot(t), high = size * 0.7f / dot;
        int cut = 0;
        while (high > Cuts[cut].upTo) cut++;
        Cut(t, cut);
    }

    public static void Cut(TMP_Text t, int cut) {
        TMP_FontAsset font = Font(cut);
        if (font == null) return;
        t.font = font;
        t.fontSharedMaterial = font.material;
        t.enableAutoSizing = false;
        t.fontSize = Cuts[cut].em * Dot(t);
        // A bolder or leaning letter would no longer be made of whole dots.
        t.fontStyle &= ~(FontStyles.Bold | FontStyles.Italic | FontStyles.SmallCaps);
        t.characterSpacing = 0f;
        t.wordSpacing = 0f;
        t.lineSpacing = cut == 0 ? 20f : 0f;
    }

    // So many dots between two letters more than usual.
    public static void Apart(TMP_Text t, int dots) => t.characterSpacing = dots * Dot(t) / t.fontSize * 100f;

    // Words in the world are moved onto the dots of the picture. Half a dot beside them and whole rows of a letter are lost, a full stop first.
    public static void Settle(TMP_Text t) {
        t.ForceMeshUpdate();
        if (t.textInfo.characterCount == 0) return;
        TMP_CharacterInfo first = t.textInfo.characterInfo[0];
        Vector3 at = t.transform.TransformPoint(new Vector3(first.origin, first.baseLine, 0f));
        t.transform.position += new Vector3(Mathf.Round(at.x * 16f) / 16f - at.x, Mathf.Round(at.y * 16f) / 16f - at.y, 0f);
    }

    public static bool Is(TMP_Text t) {
        for (int i = 0; i < Cuts.Length; i++) if (t.font == Font(i)) return Mathf.Abs(t.fontSize - Cuts[i].em * Dot(t)) < 0.01f && !t.enableAutoSizing;
        return false;
    }
}

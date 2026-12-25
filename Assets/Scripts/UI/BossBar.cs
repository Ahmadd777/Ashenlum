using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

// Who he fights and how far it is: the name in the big dot letters and a bar under it, at the foot of the picture. It builds itself,
// so a boss needs one line to have it. The letters come from Tools/art/pixel/letters.py.
public class BossBar : MonoBehaviour {
    // One dot of the picture on a canvas of 1920.
    private const float Dot = 3f;
    private const int Wide = 350, High = 5, Cell = 26, Tall = 20, Gap = 1, Space = 7;
    private const float FillTime = 0.9f, FadeTime = 0.6f, TrailWait = 0.45f, TrailSpeed = 0.5f;

    private static BossBar shown;
    private static Texture2D letters;
    private static string order;
    private static int[] widths;

    private System.Func<float> how;
    private CanvasGroup group;
    private RectTransform life, trail;
    private float born, value, late, hitAt;
    private bool leaving;

    // `how` gives what is left of it, 1 to 0. The marks are where the fight changes.
    public static void Show(string name, System.Func<float> how, params float[] marks) {
        if (shown != null) Destroy(shown.gameObject);
        var go = new GameObject("BossBar", typeof(Canvas), typeof(CanvasScaler), typeof(CanvasGroup));
        var canvas = go.GetComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        // Under the region card, the pause menu and every panel.
        canvas.sortingOrder = -1;
        var scaler = go.GetComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920f, 1080f);
        shown = go.AddComponent<BossBar>();
        shown.how = how;
        shown.Build(name, marks);
    }

    // Beaten: it runs empty and goes. Also when the fight is simply over.
    public static void Hide() { if (shown != null && !shown.leaving) { shown.leaving = true; shown.born = Time.unscaledTime; } }

    private void Build(string title, float[] marks) {
        group = GetComponent<CanvasGroup>();
        group.alpha = 0f;
        group.blocksRaycasts = false;
        born = Time.unscaledTime;
        Box("Edge", -1, 6 - 1, Wide + 2, High + 2, new Color32(20, 9, 14, 255));
        Box("Empty", 0, 6, Wide, High, new Color32(58, 26, 32, 255));
        trail = Box("Late", 0, 6, Wide, High, new Color32(246, 233, 205, 255));
        life = Box("Life", 0, 6, Wide, High, new Color32(190, 52, 44, 255));
        Box("Shine", 0, 6 + High - 1, Wide, 1, new Color32(255, 180, 130, 90));
        foreach (float m in marks) Box("Mark", Mathf.RoundToInt(Wide * m), 6, 1, High, new Color32(20, 9, 14, 255));
        Name(title.ToUpperInvariant());
    }

    private void Name(string title) {
        if (letters == null) {
            letters = Resources.Load<Texture2D>("Pixel/Letters");
            var notes = Resources.Load<TextAsset>("Pixel/Letters");
            if (letters == null || notes == null) return;
            letters.filterMode = FilterMode.Point;
            string[] lines = notes.text.Split('\n');
            order = lines[0].Trim();
            widths = System.Array.ConvertAll(lines[1].Trim().Split(' '), int.Parse);
        }
        int x = 0;
        foreach (char c in title) {
            int i = order.IndexOf(c);
            if (i < 0) { x += Space; continue; }
            var r = new GameObject(c.ToString(), typeof(RectTransform), typeof(RawImage));
            r.transform.SetParent(transform, false);
            var image = r.GetComponent<RawImage>();
            image.texture = letters;
            image.raycastTarget = false;
            image.uvRect = new Rect((float)i * Cell / letters.width, 0f, (float)Cell / letters.width, 1f);
            // The cell keeps one dot free on the left for the dark rim, and stands with its feet seven dots over its lower edge.
            Put((RectTransform)r.transform, x - 1, 13 - 7 + 1, Cell, Tall);
            x += widths[i] + Gap;
        }
    }

    private RectTransform Box(string name, int x, int y, int w, int h, Color32 colour) {
        var go = new GameObject(name, typeof(RectTransform), typeof(Image));
        go.transform.SetParent(transform, false);
        var image = go.GetComponent<Image>();
        image.color = colour;
        image.raycastTarget = false;
        var t = (RectTransform)go.transform;
        Put(t, x, y, w, h);
        return t;
    }

    // In dots, from the left end of the bar and the foot of the picture.
    private static void Put(RectTransform t, int x, int y, int w, int h) {
        t.anchorMin = t.anchorMax = new Vector2(0.5f, 0f);
        t.pivot = Vector2.zero;
        t.anchoredPosition = new Vector2(x - Wide / 2, y) * Dot;
        t.sizeDelta = new Vector2(w, h) * Dot;
    }

    private void Update() {
        float age = Time.unscaledTime - born;
        if (leaving) {
            group.alpha = 1f - Mathf.Clamp01((age - 0.8f) / FadeTime);
            if (age > 0.8f + FadeTime) { Destroy(gameObject); return; }
        }
        else group.alpha = Mathf.Clamp01(age / 0.3f);

        float now = Mathf.Clamp01(how());
        if (!leaving && age < FillTime) { value = late = now * Mathf.SmoothStep(0f, 1f, age / FillTime); }
        else {
            if (now < value - 0.0001f) hitAt = Time.unscaledTime;
            value = now;
            if (late < value) late = value;
            else if (Time.unscaledTime - hitAt > TrailWait) late = Mathf.MoveTowards(late, value, TrailSpeed * Time.unscaledDeltaTime);
        }
        // Only whole dots.
        life.sizeDelta = new Vector2(Mathf.Ceil(Wide * value), High) * Dot;
        trail.sizeDelta = new Vector2(Mathf.Ceil(Wide * late), High) * Dot;
    }

    private void OnDestroy() { if (shown == this) shown = null; }
}

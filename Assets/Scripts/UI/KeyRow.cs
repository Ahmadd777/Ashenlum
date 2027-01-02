using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

// Keys and a line of words on a dark scrap, all in dots. Lessons and everything he can press E on share it. The keys are drawn by
// Docs/Studio/Art/dima/keys/keys.py (Resources/Pixel/Keys).
public class KeyRow {
    // What stands for a key on a pad: a picture and what is written on it. The second of a pair has none, one stick is enough.
    private static readonly Dictionary<string, (string face, string label)> Pad = new() {
        ["A"] = ("stick", ""), ["D"] = ("", ""), ["W"] = ("stick_up", ""), ["Space"] = ("button", "A"), ["LMB"] = ("button", "X"), ["F"] = ("shoulder", "LB"), ["E"] = ("shoulder", "RB") };
    // In dots: from a key to the next, from the last key to the words, round all of it, and the height of a capital.
    private const int Between = 4, Before = 6, Round = 10, Capital = 7;
    private const float Dot = 1f / 16f;
    private static readonly Color Bone = new Color32(240, 228, 196, 255);
    private static Dictionary<string, Sprite> faces;

    private class Cap { public SpriteRenderer face; public TMP_Text label; }
    private readonly List<Cap> caps = new();
    private readonly Transform root;
    private readonly TMP_Text words;
    private readonly SpriteRenderer plate;

    public KeyRow(Transform root, TMP_Text words, int keys) {
        this.root = root;
        this.words = words;
        if (faces == null) {
            faces = new Dictionary<string, Sprite>();
            foreach (Sprite s in Resources.LoadAll<Sprite>("Pixel/Keys")) faces[s.name] = s;
        }
        words.color = Bone;
        int order = words.GetComponent<Renderer>().sortingOrder;
        plate = Face("Plate", order - 2);
        for (int i = 0; i < keys; i++) {
            TMP_Text label = UnityEngine.Object.Instantiate(words, words.transform.parent);
            label.GetComponent<Renderer>().sortingOrder = order;
            caps.Add(new Cap { face = Face("Cap", order - 1), label = label });
        }
        WorldWords.LiftOverInk(root.gameObject);
        Clear();
    }

    private SpriteRenderer Face(string called, int order) {
        var r = new GameObject(called).AddComponent<SpriteRenderer>();
        r.transform.SetParent(root, false);
        // A dot of a key is a dot of the picture, whatever this object was scaled to.
        Vector3 s = root.lossyScale;
        r.transform.localScale = new Vector3(1f / s.x, 1f / s.y, 1f);
        r.sharedMaterial = new Material(Shader.Find("Sprites/Default"));
        r.sortingLayerID = words.GetComponent<Renderer>().sortingLayerID;
        r.sortingOrder = order;
        return r;
    }

    public void Clear() {
        foreach (Cap c in caps) { c.face.enabled = false; c.label.text = ""; }
        plate.enabled = false;
        words.text = "";
    }

    // Keys side by side, then the words, the whole row centred on its spot and every edge on a dot.
    public void Lay(string keyLine, string line, Vector2 spot, bool pad) {
        Clear();
        plate.enabled = true;
        words.text = line;

        var row = new List<(Cap cap, Sprite face, string label, int wide)>();
        int all = 0;
        foreach (string key in keyLine.Split(' ', StringSplitOptions.RemoveEmptyEntries)) {
            var (name, label) = pad && Pad.TryGetValue(key, out var onPad) ? onPad : key == "LMB" ? ("mouse_left", "") : ("key", key.ToUpperInvariant());
            if (name == "" || row.Count == caps.Count || !faces.TryGetValue(name, out Sprite face)) continue;
            Cap cap = caps[row.Count];
            int wide = (int)face.rect.width;
            // A longer word makes a wider key: its middle is repeated, whole pieces only.
            if (label.Length > 1 && face.border.x > 0f) {
                int ends = (int)(face.border.x + face.border.z), piece = wide - ends;
                wide = ends + piece * Mathf.Max(1, Mathf.CeilToInt((Wide(cap.label, label) + 8f - ends) / piece));
            }
            row.Add((cap, face, label, wide));
            all += wide + Between;
        }
        if (row.Count > 0) all += Before - Between;
        int text = Mathf.CeilToInt(Wide(words, line));
        all += text;

        Vector2 left = new(Mathf.Round(spot.x * 16f) * Dot - all / 2 * Dot, Mathf.Round(spot.y * 16f) * Dot);
        if (faces.TryGetValue("plate", out Sprite back)) {
            int ends = (int)(back.border.x + back.border.z), piece = (int)back.rect.width - ends;
            int wide = ends + piece * Mathf.Max(1, Mathf.CeilToInt((all + 2f * Round - ends) / piece));
            Show(plate, back, wide, left.x + (all - wide) * 0.5f * Dot, left.y);
        }
        float x = left.x;
        foreach (var (cap, face, label, wide) in row) {
            Show(cap.face, face, wide, x, left.y);
            float high = face.rect.height, top = face.name == "shoulder" ? 1f : 4f;
            if (label != "") Write(cap.label, x + Mathf.Floor((wide - Wide(cap.label, label) + 1f) * 0.5f) * Dot, left.y + (Mathf.Floor(high * 0.5f) - top - Capital) * Dot);
            x += (wide + Between) * Dot;
        }
        if (row.Count > 0) x += (Before - Between) * Dot;
        Write(words, x, left.y - 4f * Dot);
    }

    // In dots. The words are left standing in the letters they will be shown in.
    private static float Wide(TMP_Text t, string what) {
        t.text = what;
        t.enableWordWrapping = false;
        DotLetters.Cut(t, 0);
        t.ForceMeshUpdate();
        int n = t.textInfo.characterCount;
        return n == 0 ? 0f : (t.textInfo.characterInfo[n - 1].xAdvance - t.textInfo.characterInfo[0].origin) * Mathf.Abs(t.transform.lossyScale.x) / Dot;
    }

    private static void Show(SpriteRenderer r, Sprite face, int wide, float left, float middle) {
        r.enabled = true;
        r.sprite = face;
        // Always by size, also what never grows: going back to a simple picture kept the width of the wide key before it.
        r.drawMode = SpriteDrawMode.Tiled;
        r.size = new Vector2(wide, face.rect.height) * Dot;
        // An uneven height has its middle inside a dot.
        r.transform.position = new Vector3(left + wide * 0.5f * Dot, middle + (face.rect.height % 2f) * 0.5f * Dot, r.transform.position.z);
    }

    // So that its first letter begins at x and its line stands on y.
    private static void Write(TMP_Text t, float x, float y) {
        t.ForceMeshUpdate();
        if (t.textInfo.characterCount == 0) return;
        TMP_CharacterInfo first = t.textInfo.characterInfo[0];
        t.transform.position += new Vector3(x, y, 0f) - Vector3.Scale(t.transform.TransformPoint(new Vector3(first.origin, first.baseLine, 0f)), new Vector3(1f, 1f, 0f));
        DotLetters.Settle(t);
    }

    public void Fade(float k) {
        plate.color = new Color(1f, 1f, 1f, k);
        foreach (Cap c in caps) { c.face.color = plate.color; c.label.alpha = k; }
        words.alpha = k;
    }
}

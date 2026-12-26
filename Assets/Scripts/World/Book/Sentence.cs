using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// A line that is being written now. As far as it is written it is ground, like every line of this book, so whoever reads it can also stand on it.
// The Librarian owns it: it writes, crosses out, writes again above, and lets it go when it has come true.
public class Sentence : MonoBehaviour {
    [SerializeField] private Sprite[] ink, red;
    [SerializeField] private float[] wide;
    [SerializeField] private SpriteRenderer bar, slash, quill;
    [SerializeField] private EdgeCollider2D ground;
    [SerializeField] private Material material;
    [SerializeField] private float space = 13f, apart = 2f;

    private const float Dot = 1f / PixelWorld.DotsPerUnit;

    private readonly List<SpriteRenderer> pool = new();
    private readonly List<(SpriteRenderer look, char sign, float left, float right)> row = new(), over = new();
    private float left, top;
    private int used;

    public float Top => top;
    // Somebody else holds the pen: she follows this point with her own.
    public bool Held { get; set; }
    public Vector2 Nib { get; private set; }
    public float Middle => row.Count == 0 ? left : (left + row[^1].right) * 0.5f;
    public Vector2 Sides => row.Count == 0 ? Vector2.zero : new Vector2(left, row[^1].right);
    public bool Stands => ground.enabled;
    public int Written => row.Count;

    private void Awake() => Clear();

    public void Clear() {
        StopAllCoroutines();
        foreach (SpriteRenderer s in pool) if (s != null) s.enabled = false;
        row.Clear();
        over.Clear();
        used = 0;
        bar.color = slash.color = Color.white;
        bar.enabled = slash.enabled = quill.enabled = ground.enabled = false;
    }

    public float Width(string text) {
        float x = 0f;
        foreach (char c in text) x += (c == ' ' ? space : wide[c - 'A'] + apart) * Dot;
        return x;
    }

    // Where the letters from one to another of a text lie, seen from its left end.
    public Vector2 Span(string text, int from, int to) => new(Width(text[..from]), Width(text[..to]));

    private SpriteRenderer Letter(char c, bool isRed, float x, float y) {
        if (used == pool.Count) {
            var go = new GameObject("Letter");
            go.transform.SetParent(transform, false);
            var r = go.AddComponent<SpriteRenderer>();
            r.sharedMaterial = material;
            pool.Add(r);
        }
        SpriteRenderer look = pool[used++];
        look.sprite = (isRed ? red : ink)[c - 'A'];
        look.sortingOrder = isRed ? 0 : -1;
        look.color = Color.white;
        look.enabled = true;
        look.transform.SetPositionAndRotation(new Vector3(Snap(x), Snap(y), 0f), Quaternion.identity);
        return look;
    }

    private static float Snap(float v) => Mathf.Round(v / Dot) * Dot;

    // One letter after the other. pace: seconds for each of them; from: where in the text it goes on.
    public IEnumerator Write(string text, float middle, float y, float pace, int from = 0, bool isRed = false) {
        if (from == 0) { Clear(); left = Snap(middle - Width(text) * 0.5f); top = y; }
        bar.enabled = true;
        bar.transform.position = new Vector3(left, top, 0f);
        for (int i = from; i < text.Length; i++) {
            float a = left + Width(text[..i]), b = left + Width(text[..(i + 1)]);
            if (text[i] != ' ') {
                quill.enabled = !Held;
                for (float t = 0f; t < pace; t += Time.deltaTime) {
                    quill.transform.position = Nib = new Vector3(Snap(Mathf.Lerp(a, b, t / pace)), Snap(top - 1.4f + Mathf.PingPong(t * 14f, 0.9f)), 0f);
                    yield return null;
                }
                row.Add((Letter(text[i], isRed, a, top - 0.5f), text[i], a, b));
                if (i % 2 == 0) SoundManager.PlayFrom(SoundId.Paper, new Vector2(b, top));
            }
            Lay(b - left);
        }
        quill.enabled = false;
    }

    private void Lay(float width) {
        bar.size = new Vector2(Mathf.Max(width, Dot), bar.sprite.bounds.size.y);
        ground.transform.position = new Vector3(left, top, 0f);
        ground.points = new[] { Vector2.zero, new Vector2(Mathf.Max(width, 0.2f), 0f) };
        ground.enabled = width > 0.4f;
    }

    // Now it holds.
    public void Mean() {
        foreach (var l in over.Count > 0 ? over : row) l.look.sprite = red[l.sign - 'A'];
        if (over.Count == 0) return;
        foreach (var l in row) if (!Crossed(l)) l.look.sprite = red[l.sign - 'A'];
    }

    private float crossA, crossB;
    private bool Crossed((SpriteRenderer look, char sign, float left, float right) l) => slash.enabled && l.left >= crossA - 0.1f && l.right <= crossB + 0.1f;

    public IEnumerator Cross(string text, int from, int to, float time) {
        Vector2 s = Span(text, from, to);
        crossA = left + s.x;
        crossB = left + s.y;
        slash.enabled = true;
        SoundManager.PlayFrom(SoundId.MirrorSlash, new Vector2(crossA, top));
        for (float t = 0f; t < time; t += Time.deltaTime) { Slash(t / time); yield return null; }
        Slash(1f);
    }

    private void Slash(float k) {
        slash.transform.position = new Vector3(Snap(crossA - 0.2f), Snap(top - 1.35f), 0f);
        slash.size = new Vector2(Mathf.Max(Dot, (crossB - crossA + 0.4f) * k), slash.sprite.bounds.size.y);
    }

    // The other word goes above the one that no longer counts.
    public IEnumerator Above(string word, float pace) {
        float at = Snap((crossA + crossB) * 0.5f - Width(word) * 0.5f);
        quill.enabled = true;
        for (int i = 0; i < word.Length; i++) {
            float a = at + Width(word[..i]), b = at + Width(word[..(i + 1)]);
            for (float t = 0f; t < pace; t += Time.deltaTime) { quill.transform.position = new Vector3(Snap(Mathf.Lerp(a, b, t / pace)), Snap(top + 1f + Mathf.PingPong(t * 14f, 0.9f)), 0f); yield return null; }
            over.Add((Letter(word[i], true, a, top + 2.5f), word[i], a, b));
            SoundManager.PlayFrom(SoundId.Paper, new Vector2(b, top));
        }
        quill.enabled = false;
    }

    // Only the first letters stay.
    public void Lose(int keep) {
        float edge = left;
        for (int i = row.Count - 1; i >= 0; i--) {
            if (i < keep) { edge = row[i].right; break; }
            StartCoroutine(Fall(row[i].look));
            row.RemoveAt(i);
        }
        quill.enabled = false;
        Lay(edge - left);
    }

    // All of it at once.
    public void Shatter() {
        ground.enabled = bar.enabled = slash.enabled = quill.enabled = false;
        foreach (var l in row) StartCoroutine(Fall(l.look));
        foreach (var l in over) StartCoroutine(Fall(l.look));
        row.Clear();
        over.Clear();
    }

    private IEnumerator Fall(SpriteRenderer look) {
        Vector3 at = look.transform.position;
        Vector2 v = new(Random.Range(-5f, 5f), Random.Range(3f, 8f));
        int turns = Random.value < 0.5f ? 1 : -1;
        for (float t = 0f; t < 0.9f; t += Time.deltaTime) {
            v.y -= 30f * Time.deltaTime;
            at += (Vector3)v * Time.deltaTime;
            look.transform.SetPositionAndRotation(new Vector3(Snap(at.x), Snap(at.y), 0f), Quaternion.Euler(0f, 0f, 90f * turns * (int)(t / 0.14f)));
            look.color = new Color(1f, 1f, 1f, Mathf.Clamp01((0.9f - t) / 0.3f));
            yield return null;
        }
        look.enabled = false;
        look.transform.rotation = Quaternion.identity;
    }

    // It has come true and goes. It blinks first: somebody may be standing on it.
    public IEnumerator Fade(float time) {
        for (float t = 0f; t < time; t += Time.deltaTime) { Shade(Mathf.Repeat(t, 0.16f) < 0.08f ? 0.45f : 1f); yield return null; }
        ground.enabled = false;
        for (float t = 0f; t < 0.2f; t += Time.deltaTime) { Shade(1f - t / 0.2f); yield return null; }
        Clear();
        Shade(1f);
    }

    private void Shade(float a) {
        var c = new Color(1f, 1f, 1f, a);
        foreach (var l in row) l.look.color = c;
        foreach (var l in over) l.look.color = c;
        bar.color = slash.color = c;
    }
}

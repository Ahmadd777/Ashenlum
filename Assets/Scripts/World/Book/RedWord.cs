using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// A word that is true as long as it stands there. Its letters are as tall as two of him, and each of them can be struck off: cracked first, then down.
// Whoever writes it decides what it does. It only knows how much of it is left.
public class RedWord : MonoBehaviour {
    [SerializeField] private string signs;
    [SerializeField] private Sprite[] whole, cracked;
    [SerializeField] private float[] wide;
    [SerializeField] private Material material;
    [SerializeField] private float apart = 7f;
    [Tooltip("What one letter takes: three blows of the first sword")] [SerializeField] private int tough = 9;

    private const float Dot = 1f / PixelWorld.DotsPerUnit;
    private static readonly Color[] Wet = { new(0.98f, 0.55f, 0.42f), new(0.78f, 0.18f, 0.18f), new(0.5f, 0.08f, 0.16f), new(0.16f, 0.13f, 0.3f) };

    private readonly List<RedLetter> row = new();
    private Vector2 at;

    // Somebody has struck a letter off.
    public System.Action<Vector2> Fell;
    public int Left => row.Count;
    public int Tough { get; set; }
    public float Middle { get; private set; }
    public float Foot => at.y;
    public IReadOnlyList<RedLetter> Letters => row;

    private void Awake() => Tough = tough;

    public float Width(string text) {
        float x = 0f;
        foreach (char c in text) x += (wide[signs.IndexOf(c)] + apart) * Dot;
        return x - apart * Dot;
    }

    private static float Snap(float v) => Mathf.Round(v / Dot) * Dot;

    public void Place(string text, float middle, float foot) {
        Clear();
        Middle = middle;
        at = new Vector2(Snap(middle - Width(text) * 0.5f), Snap(foot));
    }

    // Where the pen has to stand for one letter of a text.
    public Vector2 Spot(string text, int i) => new(at.x + (i == 0 ? 0f : Width(text[..i]) + apart * Dot), at.y);

    public RedLetter Put(string text, int i, int order) {
        Vector2 spot = Spot(text, i);
        int n = signs.IndexOf(text[i]);
        var go = new GameObject("Red letter " + text[i]) { layer = LayerMask.NameToLayer("Enemy") };
        go.transform.SetParent(transform, false);
        var look = go.AddComponent<SpriteRenderer>();
        look.sharedMaterial = material;
        look.sprite = whole[n];
        look.sortingOrder = order;
        float high = whole[n].rect.height * Dot;
        // The picture hangs from its upper left corner, the letter stands on its foot.
        go.transform.position = new Vector3(spot.x, spot.y + 2.8f, 0f);
        var box = go.AddComponent<BoxCollider2D>();
        box.isTrigger = true;
        box.size = new Vector2(wide[n] * Dot, 2.8f);
        box.offset = new Vector2(wide[n] * Dot * 0.5f, -1.4f);
        var letter = go.AddComponent<RedLetter>();
        letter.Begin(this, look, cracked[n], Tough, i, text[i]);
        row.Add(letter);
        SoundManager.PlayFrom(SoundId.Paper, spot);
        return letter;
    }

    public void Order(int order) { foreach (RedLetter l in row) l.Look.sortingOrder = order; }

    public RedLetter At(int i) => row.Find(l => l.Place == i);

    internal void Off(RedLetter l) {
        row.Remove(l);
        Vector2 middle = l.GetComponent<BoxCollider2D>().bounds.center;
        IceBits.At(middle, 12, 1.4f, 9f, Wet);
        SoundManager.PlayFrom(SoundId.Break, middle);
        Fell?.Invoke(middle);
    }

    // She takes the rest of it back herself.
    public void Drop() { foreach (RedLetter l in row.ToArray()) { row.Remove(l); l.Falls(); } }

    public void Clear() { foreach (RedLetter l in row) if (l != null) Destroy(l.gameObject); row.Clear(); }

    private void OnDisable() => Clear();
}

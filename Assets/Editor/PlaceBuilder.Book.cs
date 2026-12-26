using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

// The parts only the painted book has: lines that are read away under him, and loose pages that a flame opens (Tools/art/pixel/book.py).
public static partial class PlaceBuilder {
    [Serializable] private class Word { public string file; public float x, w; }
    [Serializable] private class Reading { public string name; public float y, speed, back; public Word[] words; }
    [Serializable] private class Leaf { public string name; public float x, y, high; }

    [MenuItem("Ashenlum/Places/The painted book")]
    public static void Pages() {
        Build("Book");
    }

    private static void Write(Reading l) {
        Transform t = RegionKit.Child(RegionKit.Root, l.name);
        var looks = new Object[l.words.Length];
        var grounds = new Object[l.words.Length];
        for (int i = 0; i < l.words.Length; i++) {
            Word w = l.words[i];
            var g = new GameObject(w.file) { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(t, false);
            g.transform.position = new Vector3(w.x, l.y, 0f);
            var e = g.AddComponent<EdgeCollider2D>();
            e.points = new[] { Vector2.zero, new Vector2(w.w, 0f) };
            Through(e);
            SpriteRenderer look = Picture(g.transform, w.file, w.x, l.y, -2);
            // The golden rule lies two dots under the top of the picture.
            float high = look.sprite.rect.height;
            look.sprite = Held(w.file, new Vector2(0f, (high - 2f) / high));
            looks[i] = look;
            grounds[i] = e;
        }
        SpriteRenderer quill = Picture(t, "quill", l.words[0].x, l.y, 3);
        quill.sprite = Held("quill", new Vector2(0.42f, 0f));
        MireAssets.Set(t.gameObject.AddComponent<ReadLine>(), "words", looks, "grounds", grounds, "reader", quill, "speed", l.speed, "back", l.back);
    }

    private static void Across(Leaf l) {
        var g = new GameObject("Loose page " + l.name) { layer = LayerMask.NameToLayer("Ground") };
        g.transform.SetParent(RegionKit.Root, false);
        g.transform.position = new Vector3(l.x, l.y, 0f);
        MireAssets.Box(g, new Vector2(0f, l.high * 0.5f), new Vector2(2.4f, l.high), false);
        Object[] frames = Enumerable.Range(0, 7).Select(i => (Object)Held(l.name + "_" + i, new Vector2(0.5f, 0f))).ToArray();
        SpriteRenderer look = Picture(g.transform, l.name + "_0", l.x, l.y, 3);
        look.sprite = (Sprite)frames[0];
        MireAssets.Set(g.AddComponent<LoosePage>(), "pageId", "book_" + l.name, "picture", look, "blocker", g.GetComponent<Collider2D>(), "frames", frames);
    }
}

using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

// The parts only the tied-down sky has: roads of wind, and pieces of towers that fly when somebody opens their chain (Tools/art/pixel/sky.py).
public static partial class PlaceBuilder {
    [Serializable] private class Stream { public string name; public float x, y, half, speed, turns, offset; public float[] to; public int count; }
    [Serializable] private class Tied { public string name; public float x, y, rise, wide, high, peg, foot; }
    [Serializable] private class Cock { public float x, y; public int stream; }
    [Serializable] private class Nest { public float left, right, floor, at, x, y; }

    [MenuItem("Ashenlum/Places/The tied-down sky")]
    public static void Sky() {
        SkyAssets.Build();
        Build("Sky");
    }

    private static void Blow(Book book) {
        var roads = new WindStream[book.streams.Length];
        for (int i = 0; i < roads.Length; i++) {
            Stream s = book.streams[i];
            var t = new GameObject("Wind " + i);
            t.transform.SetParent(RegionKit.Root, false);
            t.transform.position = new Vector3(s.x, s.y, 0f);
            roads[i] = t.AddComponent<WindStream>();
            MireAssets.Set(roads[i], "to", new Vector2(s.to[0], s.to[1]), "half", s.half, "speed", s.speed, "turns", s.turns, "offset", s.offset, "count", s.count, "material", plain,
                "lines", Enumerable.Range(0, 3).Select(k => (Object)Middle(s.name + "_" + k)).ToArray());
        }
        foreach (Cock v in book.vanes ?? new Cock[0]) {
            Object[] looks = Frames("vane", 3, new Vector2(20.5f / 41f, 0f));
            SpriteRenderer r = Picture(RegionKit.Scenery, "vane_0", v.x, v.y, -1);
            r.sprite = (Sprite)looks[0];
            MireAssets.Set(r.gameObject.AddComponent<Vane>(), "wind", roads[v.stream], "picture", r, "looks", looks);
        }
        foreach (Glow f in book.flags ?? new Glow[0]) {
            Object[] frames = Frames("flag", 3, new Vector2(0f, 0.5f));
            SpriteRenderer r = Picture(RegionKit.Scenery, "flag_0", f.x, f.y, -4);
            r.sprite = (Sprite)frames[0];
            MireAssets.Set(r.gameObject.AddComponent<Flames>(), "picture", r, "frames", frames, "perSecond", 6f);
        }
        foreach (Tied s in book.tied ?? new Tied[0]) {
            GameObject t = Moves("Tied stone " + s.x, s.x, s.y);
            SpriteRenderer look = Picture(t.transform, s.name, s.x, s.y, -3);
            float high = look.sprite.rect.height;
            // Its top edge lies ten dots under the top of the picture.
            look.sprite = Held(s.name, new Vector2(0.5f, (high - 10f) / high));
            MireAssets.Box(t, new Vector2(0f, -s.high * 0.4f), new Vector2(s.wide, s.high * 0.8f), false);
            SpriteRenderer chain = Picture(t.transform, "strip_chain", s.x - 0.5f, s.y - s.high * 0.8f, -5);
            chain.sprite = Held("strip_chain", new Vector2(0.5f, 1f));
            chain.drawMode = SpriteDrawMode.Tiled;
            chain.size = new Vector2(1f, chain.transform.position.y - s.foot);
            Sprite shut = Held("peg_shut", new Vector2(0.5f, 0f)), open = Held("peg_open", new Vector2(0.5f, 0f));
            var post = new GameObject("Peg") { layer = LayerMask.NameToLayer("Breakable") };
            post.transform.SetParent(t.transform, false);
            post.transform.localPosition = new Vector3(s.peg, 0f, 0f);
            SpriteRenderer p = Picture(post.transform, "peg_shut", s.x + s.peg, s.y, 0);
            p.sprite = shut;
            MireAssets.Box(post, new Vector2(0f, 1f), new Vector2(1.6f, 2f), true);
            var peg = post.AddComponent<TetherPeg>();
            var stone = t.AddComponent<TiedStone>();
            MireAssets.Set(peg, "stone", stone, "picture", p, "shut", shut, "open", open);
            MireAssets.Set(stone, "rise", s.rise, "foot", s.foot, "chain", chain, "picture", look.transform, "peg", peg);
        }
    }
}

using System;
using UnityEditor;
using UnityEngine;

// GREY TRY-OUT of the house of wax (Tools/art/pixel/wax.py, Docs/regions/Wax.md). Nothing in the game leads here.
public static partial class PlaceBuilder {
    [Serializable] private class WaxBook { public float[] candles, pool, stairs; }

    [MenuItem("Ashenlum/Places/The house of wax (grey)")]
    public static void Wax() {
        Own["Wax"] = _ => Candles();
        Build("Wax");
    }

    private static void Candles() {
        var b = JsonUtility.FromJson<WaxBook>(System.IO.File.ReadAllText(Notes + "Wax.json"));
        var all = new Candle[b.candles.Length / 7];
        for (int i = 0; i < all.Length; i++) {
            float x = b.candles[i * 7], tall = b.candles[i * 7 + 2], top = b.candles[i * 7 + 1] + tall;
            GameObject g = Moves("Candle " + x, x, top);
            SpriteRenderer trunk = Picture(g.transform, "strip_trunk", x, top, -1);
            trunk.sprite = Held("strip_trunk", new Vector2(0.5f, 1f));
            trunk.drawMode = SpriteDrawMode.Tiled;
            trunk.size = new Vector2(3f, tall);
            // A low one may grow: its body goes deep enough into the floor for that.
            float deep = Mathf.Max(tall, 18f);
            MireAssets.Box(g, new Vector2(0f, -deep * 0.5f), new Vector2(3f, deep), false);
            SpriteRenderer flame = Picture(g.transform, "flame_0", x, top, 3);
            flame.sprite = Held("flame_0", new Vector2(0.5f, 0f));
            all[i] = g.AddComponent<Candle>();
            MireAssets.Set(all[i], "tall", tall, "least", b.candles[i * 7 + 4], "melts", b.candles[i * 7 + 5], "trunk", trunk, "flame", flame, "flames", Frames("flame", 2, new Vector2(0.5f, 0f)));
            var k = new GameObject("Wick") { layer = LayerMask.NameToLayer("Breakable") };
            k.transform.SetParent(g.transform, false);
            MireAssets.Box(k, new Vector2(0f, -deep * 0.5f - 0.8f), new Vector2(3.2f, deep + 0.4f), true); // not up to the top: striking the next one he would light the one he stands on
            MireAssets.Set(k.AddComponent<Wick>(), "candle", all[i]);
        }
        for (int i = 0; i < all.Length; i++) if (b.candles[i * 7 + 3] >= 0f) MireAssets.Set(all[i], "other", all[(int)b.candles[i * 7 + 3]]);

        var line = new GameObject("Burning stairs");
        line.transform.position = new Vector2(b.stairs[0], b.stairs[1] + b.stairs[2] * 0.5f);
        MireAssets.Box(line, Vector2.zero, new Vector2(1f, b.stairs[2]), true);
        MireAssets.Set(line.AddComponent<BurningStairs>(), "steps", System.Array.FindAll(all, c => b.candles[System.Array.IndexOf(all, c) * 7 + 6] > 0f));

        float wide = b.pool[1] - b.pool[0], mid = (b.pool[0] + b.pool[1]) * 0.5f;
        GameObject p = Moves("Soft wax", mid, b.pool[2]);
        MireAssets.Box(p, new Vector2(0f, -1.5f), new Vector2(wide, 3f), false);
        MireAssets.Set(p.AddComponent<SoftWax>(), "wide", wide);
        // The picture stays where it is, before his feet: he goes down behind it.
        Picture(RegionKit.Scenery, "soft", b.pool[0], b.pool[2] - 2f, 3);
    }
}

using System;
using UnityEditor;
using UnityEngine;

// GREY TRY-OUT of the house of wax (Tools/art/pixel/wax.py, Docs/regions/Wax.md). Nothing in the game leads here.
public static partial class PlaceBuilder {
    [Serializable] private class WaxBook { public float[] candles, pool; }

    [MenuItem("Ashenlum/Places/The house of wax (grey)")]
    public static void Wax() {
        Own["Wax"] = _ => Candles();
        Build("Wax");
    }

    private static void Candles() {
        var b = JsonUtility.FromJson<WaxBook>(System.IO.File.ReadAllText(Notes + "Wax.json"));
        var all = new Candle[b.candles.Length / 4];
        for (int i = 0; i < all.Length; i++) {
            float x = b.candles[i * 4], tall = b.candles[i * 4 + 1], top = 6f + tall;
            GameObject g = Moves("Candle " + x, x, top);
            Picture(g.transform, "trunk", x - 1.5f, top - 16f, -1);
            MireAssets.Box(g, new Vector2(0f, -8f), new Vector2(3f, 16f), false);
            SpriteRenderer flame = Picture(g.transform, "flame_0", x, top, 3);
            flame.sprite = Held("flame_0", new Vector2(0.5f, 0f));
            all[i] = g.AddComponent<Candle>();
            MireAssets.Set(all[i], "tall", tall, "least", b.candles[i * 4 + 3], "flame", flame, "flames", Frames("flame", 2, new Vector2(0.5f, 0f)));
            var k = new GameObject("Wick") { layer = LayerMask.NameToLayer("Breakable") };
            k.transform.SetParent(g.transform, false);
            MireAssets.Box(k, new Vector2(0f, -7.6f), new Vector2(3.2f, 16.4f), true);
            MireAssets.Set(k.AddComponent<Wick>(), "candle", all[i]);
        }
        for (int i = 0; i < all.Length; i++) if (b.candles[i * 4 + 2] >= 0f) MireAssets.Set(all[i], "other", all[(int)b.candles[i * 4 + 2]]);

        float wide = b.pool[1] - b.pool[0], mid = (b.pool[0] + b.pool[1]) * 0.5f;
        GameObject p = Moves("Soft wax", mid, b.pool[2]);
        MireAssets.Box(p, new Vector2(0f, -1.5f), new Vector2(wide, 3f), false);
        MireAssets.Set(p.AddComponent<SoftWax>(), "wide", wide);
        // The picture stays where it is, before his feet: he goes down behind it.
        Picture(RegionKit.Scenery, "soft", b.pool[0], b.pool[2] - 2f, 3);
    }
}

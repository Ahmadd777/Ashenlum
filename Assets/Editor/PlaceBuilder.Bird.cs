using System;
using UnityEditor;
using UnityEngine;

// GREY TRY-OUT of the last phoenix (Tools/art/pixel/bird.py, Docs/regions/Bones.md). Nothing in the game leads here.
public static partial class PlaceBuilder {
    [Serializable] private class Ringed { public float middle, wide; public float[] bones; }
    [Serializable] private class BirdBook { public Ringed rings; }

    [MenuItem("Ashenlum/Places/The last phoenix (grey try-out)")]
    public static void Bird() {
        Own["Bird"] = _ => Neck();
        Build("Bird");
    }

    private static void Neck() {
        Ringed b = JsonUtility.FromJson<BirdBook>(System.IO.File.ReadAllText(Notes + "Bird.json")).rings;
        for (int i = 0; i + 4 < b.bones.Length; i += 5) {
            GameObject g = Moves("Vertebra " + b.bones[i], b.middle, b.bones[i]);
            SpriteRenderer look = Picture(g.transform, "vertebra", b.middle, b.bones[i], 2);
            look.sprite = Held("vertebra", new Vector2(0.5f, 38f / 40f));
            Collider2D ground = MireAssets.Box(g, new Vector2(0f, -0.2f), new Vector2(4.6f, 0.4f), false);
            Through(ground);
            MireAssets.Set(g.AddComponent<TurningBone>(), "middle", b.middle, "wide", b.wide, "begins", b.bones[i + 1], "takes", b.bones[i + 2], "ground", ground, "picture", look, "turns", b.bones[i + 4]);
            if (b.bones[i + 3] < 0.5f) continue;
            var k = new GameObject("Joint") { layer = LayerMask.NameToLayer("Breakable") };
            k.transform.SetParent(g.transform, false);
            k.transform.localPosition = new Vector3(0f, 1f, 0f);
            SpriteRenderer lit = Picture(k.transform, "knot_0", k.transform.position.x, k.transform.position.y, 3);
            lit.sprite = Middle("knot_0");
            MireAssets.Box(k, Vector2.zero, new Vector2(1.5f, 1.8f), true);
            MireAssets.Set(k.AddComponent<Marrow>(), "picture", lit, "glows", Frames("knot", 4, new Vector2(0.5f, 0.5f)), "dead", Middle("knot_dead"));
        }
    }
}

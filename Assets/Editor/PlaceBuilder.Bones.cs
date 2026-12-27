using System;
using UnityEditor;
using UnityEngine;

// The bird of bones (Tools/art/pixel/bones.py, Docs/regions/Bones.md).
public static partial class PlaceBuilder {
    [Serializable] private class Boned { public float[] knots, ribs, fire; public float width; }
    [Serializable] private class BoneBook { public Boned bones; }

    [MenuItem("Ashenlum/Places/The bird of bones")]
    public static void Bones() {
        Own["Bones"] = _ => { Cage(); Bird(); };
        Build("Bones");
    }

    private static void Cage() {
        Boned b = JsonUtility.FromJson<BoneBook>(System.IO.File.ReadAllText(Notes + "Bones.json")).bones;
        Transform root = RegionKit.Child(RegionKit.Root, "Bones");

        var ribs = new Transform[b.ribs.Length / 3];
        for (int i = 0; i < ribs.Length; i++) {
            float x = b.ribs[i * 3], y = b.ribs[i * 3 + 1];
            bool right = b.ribs[i * 3 + 2] > 0.5f;
            var g = new GameObject("Folded rib " + y) { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(root, false);
            g.transform.position = new Vector3(x, y, 0f);
            SpriteRenderer look = Picture(g.transform, right ? "rib_r" : "rib_l", x, y, 2);
            // The flat side of it lies two dots under the top of its picture.
            look.sprite = Held(right ? "rib_r" : "rib_l", new Vector2(right ? 1f : 0f, 32f / 34f));
            var e = g.AddComponent<EdgeCollider2D>();
            e.points = new[] { Vector2.zero, new Vector2(right ? -11f : 11f, 0f) };
            Through(e);
            e.enabled = false;
            // Folded up it lies along the wall.
            // Folded up the highest one would stick out over the brow, so it hangs down.
            float up = y + 11f > 114f ? -84f : 84f;
            g.transform.localEulerAngles = new Vector3(0f, 0f, right ? -up : up);
            ribs[i] = g.transform;
        }

        for (int i = 0; i + 3 < b.knots.Length; i += 4) {
            float x = b.knots[i], y = b.knots[i + 1];
            int rib = (int)b.knots[i + 3];
            var g = new GameObject("Marrow " + y) { layer = LayerMask.NameToLayer("Breakable") };
            g.transform.SetParent(root, false);
            g.transform.position = new Vector3(x, y, 0f);
            SpriteRenderer look = Picture(g.transform, "knot_0", x, y, 3);
            look.sprite = Middle("knot_0");
            MireAssets.Box(g, Vector2.zero, new Vector2(1.5f, 1.8f), true);
            var m = g.AddComponent<Marrow>();
            MireAssets.Set(m, "picture", look, "feeds", b.knots[i + 2], "glows", Frames("knot", 4, new Vector2(0.5f, 0.5f)), "dead", Middle("knot_dead"));
            if (rib >= 0) MireAssets.Set(m, "rib", ribs[rib], "ribGround", ribs[rib].GetComponent<Collider2D>());
        }

        var f = new GameObject("The fire");
        f.transform.SetParent(root, false);
        f.transform.position = new Vector3(b.fire[0], b.fire[1], 0f);
        SpriteRenderer flames = Picture(f.transform, "fire_0", b.fire[0], b.fire[1], 43);
        // The tips stand over the line that burns.
        var burns = Frames("fire", 6, new Vector2(0f, 1f - 40f / 416f));
        flames.sprite = (Sprite)burns[0];
        MireAssets.Set(f.AddComponent<RisingFire>(), "picture", flames, "frames", burns, "wide", b.width);
    }
}

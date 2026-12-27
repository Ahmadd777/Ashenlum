using System;
using UnityEditor;
using UnityEngine;

// GREY TRY-OUT of the bird of bones (Tools/art/pixel/bones.py, Docs/regions/Bones.md). Nothing in the game leads here.
public static partial class PlaceBuilder {
    [Serializable] private class Boned { public float[] knots, ribs, fire; }
    [Serializable] private class BoneBook { public Boned bones; }

    [MenuItem("Ashenlum/Places/The rib cage (grey try-out)")]
    public static void Bones() {
        Own["Bones"] = _ => Cage();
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
            SpriteRenderer look = Picture(g.transform, "rib", x, y, 0);
            look.sprite = Held("rib", new Vector2(right ? 1f : 0f, 1f));
            var e = g.AddComponent<EdgeCollider2D>();
            e.points = new[] { Vector2.zero, new Vector2(right ? -11f : 11f, 0f) };
            Through(e);
            e.enabled = false;
            // Folded up it lies along the wall.
            g.transform.localEulerAngles = new Vector3(0f, 0f, right ? -84f : 84f);
            ribs[i] = g.transform;
        }

        for (int i = 0; i + 3 < b.knots.Length; i += 4) {
            float x = b.knots[i], y = b.knots[i + 1];
            int rib = (int)b.knots[i + 3];
            var g = new GameObject("Marrow " + y) { layer = LayerMask.NameToLayer("Breakable") };
            g.transform.SetParent(root, false);
            g.transform.position = new Vector3(x, y, 0f);
            SpriteRenderer look = Picture(g.transform, "knot", x, y, -1);
            look.sprite = Middle("knot");
            MireAssets.Box(g, Vector2.zero, new Vector2(1.5f, 1.8f), true);
            var m = g.AddComponent<Marrow>();
            MireAssets.Set(m, "picture", look, "feeds", b.knots[i + 2]);
            if (rib >= 0) MireAssets.Set(m, "rib", ribs[rib], "ribGround", ribs[rib].GetComponent<Collider2D>());
        }

        var f = new GameObject("The fire");
        f.transform.SetParent(root, false);
        f.transform.position = new Vector3(b.fire[0], b.fire[1], 0f);
        SpriteRenderer flames = Picture(f.transform, "fire", b.fire[0], b.fire[1], 43);
        flames.sprite = Held("fire", new Vector2(0f, 1f));
        MireAssets.Set(f.AddComponent<RisingFire>(), "picture", flames);
    }
}

using System;
using UnityEditor;
using UnityEngine;

// GREY TRY-OUT of the last phoenix (Tools/art/pixel/bird.py, Docs/regions/Bones.md). Nothing in the game leads here.
public static partial class PlaceBuilder {
    [Serializable] private class Ringed { public float middle, wide; public float[] bones; }
    [Serializable] private class BirdBook { public Ringed rings; }

    [MenuItem("Ashenlum/Places/The last phoenix (grey try-out)")]
    public static void Bird() {
        Own["Bird"] = _ => { Neck(); Wing(); Gullet(); Crest(); };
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
            Joint(g.transform, b.middle, b.bones[i] + 1f);
        }
    }

    private static Marrow Joint(Transform parent, float x, float y) {
        var k = new GameObject("Joint") { layer = LayerMask.NameToLayer("Breakable") };
        k.transform.SetParent(parent, false);
        k.transform.position = new Vector3(x, y, 0f);
        SpriteRenderer lit = Picture(k.transform, "knot_0", x, y, 3);
        lit.sprite = Middle("knot_0");
        MireAssets.Box(k, Vector2.zero, new Vector2(1.5f, 1.8f), true);
        var m = k.AddComponent<Marrow>();
        MireAssets.Set(m, "picture", lit, "glows", Frames("knot", 4, new Vector2(0.5f, 0.5f)), "dead", Middle("knot_dead"));
        return m;
    }

    // A floor he comes up through, as wide as the room.
    private static GameObject Lid(string name, float y) {
        var g = new GameObject(name) { layer = LayerMask.NameToLayer("Ground") };
        g.transform.SetParent(RegionKit.Root, false);
        g.transform.position = new Vector3(22f, y, 0f);
        Picture(g.transform, "lid", 1f, y - 1f, 1);
        Through(MireAssets.Box(g, new Vector2(0f, -0.2f), new Vector2(42f, 0.4f), false));
        return g;
    }

    private static void Wing() {
        const float Floor = 56f, Mid = 22f;
        Lid("Floor of the wing", Floor);
        Stand(new Vector2(14f, 61f), new Vector2(30f, 61f), new Vector2(22f, 66.5f));
        MireAssets.Set(Feathers("The wing", Mid, Floor, 16), "above", Lid("Floor of the throat", 72f));
    }

    private static void Stand(params Vector2[] places) {
        foreach (Vector2 at in places) {
            var s = new GameObject("Bone " + at.x) { layer = LayerMask.NameToLayer("Ground") };
            s.transform.SetParent(RegionKit.Root, false);
            s.transform.position = at;
            Picture(s.transform, "vertebra", at.x, at.y, 2).sprite = Held("vertebra", new Vector2(0.5f, 38f / 40f));
            Through(MireAssets.Box(s, new Vector2(0f, -0.2f), new Vector2(5f, 0.4f), false));
        }
    }

    private static BirdWing Feathers(string name, float x, float floor, int tall) {
        var g = new GameObject(name);
        g.transform.SetParent(RegionKit.Root, false);
        var wing = new GameObject("Feathers");
        wing.transform.SetParent(g.transform, false);
        wing.transform.position = new Vector3(x, floor, 0f);
        var feathers = new UnityEngine.Object[tall];
        for (int i = 0; i < tall; i++) feathers[i] = Picture(wing.transform, "feather", x - 1.5f, floor + i, 4);
        var w = g.AddComponent<BirdWing>();
        MireAssets.Set(w, "wing", wing.transform, "feathers", feathers, "joint", Joint(g.transform, x, floor + 1f), "floor", floor, "middle", x, "tall", (float)tall);
        return w;
    }

    // Everything at once, only slower: the floor burns, the wing sweeps, and the last joint sits on the highest bone.
    private static void Crest() {
        const float Floor = 78f, Mid = 22f;
        Stand(new Vector2(14f, 83f), new Vector2(30f, 83f), new Vector2(22f, 88.5f), new Vector2(14f, 94f), new Vector2(30f, 94f));
        BirdWing w = Feathers("The crest", Mid, Floor, 22);
        SpriteRenderer hot = Picture(w.transform, "embers", 1f, Floor, 3);
        MireAssets.Set(w, "hot", hot, "jointHigh", 11.6f, "speed", 15f, "warns", 1.1f, "rests", 0.6f, "sweeps", 4, "stuckFor", 3.4f);
        var so = new SerializedObject(w);
        SerializedProperty levels = so.FindProperty("levels");
        levels.arraySize = 3;
        for (int i = 0; i < 3; i++) levels.GetArrayElementAtIndex(i).floatValue = 5f + 5.5f * i;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Gullet() {
        const float Floor = 72f, Mid = 22f;
        var g = new GameObject("The throat");
        g.transform.SetParent(RegionKit.Root, false);
        SpriteRenderer fire = Picture(g.transform, "blaze", 1f, Floor, -2);
        var jaws = new UnityEngine.Object[] { Picture(g.transform, "jaw_open", 5f, Floor, -1), Picture(g.transform, "jaw_open", 35f, Floor, -1) };
        foreach (UnityEngine.Object j in jaws) {
            var r = (SpriteRenderer)j;
            r.sprite = Held("jaw_open", new Vector2(0.5f, 0f));
            r.transform.position += new Vector3(2f, 0f, 0f);
        }
        MireAssets.Set(g.AddComponent<BirdThroat>(), "fire", fire, "jaws", jaws, "open", Held("jaw_open", new Vector2(0.5f, 0f)), "closed", Held("jaw_closed", new Vector2(0.5f, 0f)), "joint", Joint(g.transform, Mid, Floor + 1f), "above", Lid("Floor of the crest", 78f), "floor", Floor, "middle", Mid);
    }
}

using System;
using UnityEditor;
using UnityEngine;

// The last phoenix (Tools/art/pixel/bird.py, Docs/regions/Bones.md). It stands on the brow of the region.
public static partial class PlaceBuilder {
    [Serializable] private class Ringed { public float middle, wide; public float[] bones; }
    [Serializable] private class BirdBook { public Ringed rings; }

    // Its own zero in the region: it stands on the brow.
    private const float East = 60f, Up = 108f, Core = East + 22f;

    // Everything of it hangs on one object, which leads the fight.
    private static void Bird() {
        Transform root = RegionKit.Child(RegionKit.Root, "The Last Phoenix");
        nest = root;
        Neck(); Wing(); Gullet(); Crest();
        Transform after = RegionKit.Child(root, "After");
        nest = after;
        // Where the floors were he finds one bone each: he can climb up and fall down past them.
        Stand(new Vector2(22f, 56f), new Vector2(22f, 72f), new Vector2(22f, 88f));
        var ledge = new GameObject("Ledge") { layer = LayerMask.NameToLayer("Ground") };
        ledge.transform.SetParent(after, false);
        ledge.transform.position = new Vector3(East + 40f, Up + 104f, 0f);
        Picture(ledge.transform, "bird_ledge", East + 36f, Up + 104f - 30f / 16f, 1);
        Through(MireAssets.Box(ledge, new Vector2(0f, -0.2f), new Vector2(8f, 0.4f), false));
        var gate = new GameObject("Shut") { layer = LayerMask.NameToLayer("Ground") };
        gate.transform.SetParent(root, false);
        gate.transform.position = new Vector3(East + 43.2f, Up + 107.5f, 0f);
        MireAssets.Box(gate, Vector2.zero, new Vector2(0.4f, 8f), false);
        SpriteRenderer lid = Picture(root, "bird_asleep_0", Core + 0.25f, Up + 100.7f, -19);
        lid.sprite = Held("bird_asleep_0", new Vector2(0.5f, 0.5f));
        lid.enabled = false;
        SpriteRenderer young = Picture(root, "bird_young", East + 18f, Up + 108.2f, -19);
        young.sprite = Held("bird_young", new Vector2(22f / 60f, 4f / 96f));
        young.enabled = false;
        MireAssets.Set(root.gameObject.AddComponent<LastPhoenix>(), "neck", root.GetComponentsInChildren<TurningBone>(true), "wing", GameObject.Find("The wing").GetComponent<BirdWing>(), "throat", GameObject.Find("The throat").GetComponent<BirdThroat>(),
            "crest", GameObject.Find("The crest").GetComponent<BirdWing>(), "after", after.gameObject, "shut", gate, "floors", new UnityEngine.Object[] { GameObject.Find("Floor of the wing"), GameObject.Find("Floor of the throat"), GameObject.Find("Floor of the crest") },
            "eyelid", lid, "asleep", Frames("bird_asleep", 3, new Vector2(0.5f, 0.5f)), "young", young, "brow", new Vector2(Core, Up + 6f), "look", new Vector2(Core, Up + 102f));
    }

    private static Transform nest;

    private static void Neck() {
        Ringed b = JsonUtility.FromJson<BirdBook>(System.IO.File.ReadAllText(Notes + "Bones.json")).rings;
        for (int i = 0; i + 4 < b.bones.Length; i += 5) {
            GameObject g = Moves("Vertebra " + b.bones[i], b.middle, b.bones[i]);
            g.transform.SetParent(nest, true);
            SpriteRenderer look = Picture(g.transform, "bird_vertebra", b.middle, b.bones[i], 2);
            look.sprite = Held("bird_vertebra", new Vector2(0.5f, 50f / 54f));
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
        SpriteRenderer lit = Picture(k.transform, "bird_knot_0", x, y, 3);
        lit.sprite = Middle("bird_knot_0");
        MireAssets.Box(k, Vector2.zero, new Vector2(1.5f, 1.8f), true);
        var m = k.AddComponent<Marrow>();
        MireAssets.Set(m, "picture", lit, "glows", Frames("bird_knot", 4, new Vector2(0.5f, 0.5f)), "dead", Middle("bird_knot_dead"));
        return m;
    }

    // A floor he comes up through, as wide as the room.
    private static GameObject Lid(string name, float y) {
        var g = new GameObject(name) { layer = LayerMask.NameToLayer("Ground") };
        g.transform.SetParent(nest, false);
        g.transform.position = new Vector3(Core, y, 0f);
        Picture(g.transform, "bird_lid", East + 1f, y - 46f / 16f, 1);
        Through(MireAssets.Box(g, new Vector2(0f, -0.2f), new Vector2(42f, 0.4f), false));
        return g;
    }

    private static void Wing() {
        const float Floor = Up + 56f, Mid = Core;
        Lid("Floor of the wing", Floor);
        Stand(new Vector2(14f, 61f), new Vector2(30f, 61f), new Vector2(22f, 66.5f));
        MireAssets.Set(Feathers("The wing", Mid, Floor, 16), "above", Lid("Floor of the throat", Up + 72f));
    }

    private static void Stand(params Vector2[] places) {
        foreach (Vector2 place in places) {
            Vector2 at = place + new Vector2(East, Up);
            var s = new GameObject("Bone " + at.x) { layer = LayerMask.NameToLayer("Ground") };
            s.transform.SetParent(nest, false);
            s.transform.position = at;
            Picture(s.transform, "bird_vertebra", at.x, at.y, 2).sprite = Held("bird_vertebra", new Vector2(0.5f, 50f / 54f));
            Through(MireAssets.Box(s, new Vector2(0f, -0.2f), new Vector2(5f, 0.4f), false));
        }
    }

    private static BirdWing Feathers(string name, float x, float floor, int tall) {
        var g = new GameObject(name);
        g.transform.SetParent(nest, false);
        var wing = new GameObject("Feathers");
        wing.transform.SetParent(g.transform, false);
        wing.transform.position = new Vector3(x, floor, 0f);
        var feathers = new UnityEngine.Object[tall];
        for (int i = 0; i < tall; i++) feathers[i] = Picture(wing.transform, "bird_feather_" + i % 4, x - 1.6f, floor + i - 0.1f, 4);
        var w = g.AddComponent<BirdWing>();
        MireAssets.Set(w, "wing", wing.transform, "feathers", feathers, "joint", Joint(g.transform, x, floor + 1f), "floor", floor, "middle", x, "tall", (float)tall);
        return w;
    }

    // Everything at once, only slower: the floor burns, the wing sweeps, and the last joint sits on the highest bone.
    private static void Crest() {
        const float Floor = Up + 88f, Mid = Core;
        Stand(new Vector2(14f, 93f), new Vector2(30f, 93f), new Vector2(22f, 98.5f), new Vector2(14f, 104f), new Vector2(30f, 104f));
        BirdWing w = Feathers("The crest", Mid, Floor, 22);
        SpriteRenderer hot = Ablaze(w.transform, "bird_embers", Floor, 3);
        MireAssets.Set(w, "hot", hot, "jointHigh", 11.6f, "speed", 15f, "warns", 1.1f, "rests", 0.6f, "sweeps", 4, "stuckFor", 3.4f);
        var so = new SerializedObject(w);
        SerializedProperty levels = so.FindProperty("levels");
        levels.arraySize = 3;
        for (int i = 0; i < 3; i++) levels.GetArrayElementAtIndex(i).floatValue = 5f + 5.5f * i;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static SpriteRenderer Ablaze(Transform parent, string file, float y, int order) {
        SpriteRenderer r = Picture(parent, file + "_0", East + 1f, y, order);
        MireAssets.Set(r.gameObject.AddComponent<Flicker>(), "frames", Frames(file, 4, Vector2.zero));
        r.sprite = Held(file + "_0", Vector2.zero);
        return r;
    }

    private static void Gullet() {
        const float Floor = Up + 72f, Mid = Core;
        var g = new GameObject("The throat");
        g.transform.SetParent(nest, false);
        SpriteRenderer fire = Ablaze(g.transform, "bird_blaze", Floor, -2);
        Stand(new Vector2(14f, 77f), new Vector2(30f, 77f), new Vector2(22f, 82.5f));
        var jaws = new UnityEngine.Object[] { Picture(g.transform, "bird_jaw_open", East + 5f, Floor, -1), Picture(g.transform, "bird_jaw_open", East + 35f, Floor, -1) };
        foreach (UnityEngine.Object j in jaws) {
            var r = (SpriteRenderer)j;
            r.sprite = Held("bird_jaw_open", new Vector2(0.5f, 0f));
            r.transform.position += new Vector3(2f, 0f, 0f);
        }
        MireAssets.Set(g.AddComponent<BirdThroat>(), "fire", fire, "jaws", jaws, "open", Held("bird_jaw_open", new Vector2(0.5f, 0f)), "closed", Held("bird_jaw_closed", new Vector2(0.5f, 0f)), "joint", Joint(g.transform, Mid, Floor + 1f), "above", Lid("Floor of the crest", Up + 88f), "floor", Floor, "middle", Mid);
    }
}

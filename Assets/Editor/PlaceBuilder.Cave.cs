using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

// TRY-OUT: a dark cave whose paintings move in the light of the fire on his head (Tools/art/pixel/cave.py). Nothing else in the game leads here.
public static partial class PlaceBuilder {
    [Serializable] private class Painted { public float[] tale, sun, branches, floors; }
    [Serializable] private class CaveBook { public Painted cave; }

    [MenuItem("Ashenlum/Places/The painted cave (try-out)")]
    public static void Cave() {
        Own["Cave"] = _ => Paint();
        Build("Cave");
    }

    private static Material Lit(string name, bool paint, bool secret) {
        string path = $"Assets/mats/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (m == null) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Ashenlum/CaveFire")), path);
        m.shader = Shader.Find("Ashenlum/CaveFire");
        m.SetFloat("_Paint", paint ? 1f : 0f);
        m.SetFloat("_Secret", secret ? 1f : 0f);
        EditorUtility.SetDirty(m);
        return m;
    }

    private static void Paint() {
        Painted c = JsonUtility.FromJson<CaveBook>(System.IO.File.ReadAllText(Notes + "Cave.json")).cave;
        Material stone = Lit("CaveStone", false, false), paint = Lit("CavePaint", true, false), hidden = Lit("CaveSecret", true, true);
        foreach (SpriteRenderer r in RegionKit.Scenery.GetComponentsInChildren<SpriteRenderer>()) r.sharedMaterial = r.name == "hands" ? paint : stone;
        GameObject door = GameObject.Find("DoorOut");
        for (int i = door.transform.childCount - 1; i >= 0; i--) if (door.transform.GetChild(i).name == "Way out") Object.DestroyImmediate(door.transform.GetChild(i).gameObject);
        Transform root = RegionKit.Child(RegionKit.Root, "Paintings");
        root.gameObject.AddComponent<CaveFire>();
        SpriteRenderer On(Transform t, string file, float x, float y, int order, Vector2 pivot, Material m) {
            SpriteRenderer r = Picture(t, file, x, y, order);
            r.sprite = Held(file, pivot);
            r.sharedMaterial = m;
            return r;
        }

        SpriteRenderer tale = On(root, "tale_0", c.tale[0], c.tale[1], -14, Vector2.zero, paint);
        MireAssets.Set(tale.gameObject.AddComponent<PaintedTale>(), "picture", tale, "frames", Frames("tale", 20, Vector2.zero), "from", c.tale[2], "to", c.tale[3]);

        // Who runs, how far ahead of him, how high on the wall, how long its stride is.
        var runs = new (string who, Vector3 way)[] {
            ("rust", new Vector3(9f, 0.9f, 5.2f)), ("ochre", new Vector3(4.4f, 0.5f, 4.8f)), ("coal", new Vector3(-0.4f, 1.1f, 4.6f)), ("chalk", new Vector3(-5.2f, 0.6f, 4.4f)),
            ("chick", new Vector3(6.8f, 0.2f, 2.6f)), ("chick", new Vector3(-2.7f, 0.2f, 2.5f)), ("coal", new Vector3(13.4f, 0.4f, 4.9f)) };
        var birds = new Object[runs.Length];
        var frames = new Object[runs.Length * 12];
        Transform herd = RegionKit.Child(root, "Herd");
        for (int i = 0; i < runs.Length; i++) {
            birds[i] = On(herd, $"run_{runs[i].who}_0", 50f + i * 3f, 9f, -13, new Vector2(0.5f, 1f / 72f), paint);
            Frames("run_" + runs[i].who, 12, new Vector2(0.5f, 1f / 72f)).CopyTo(frames, i * 12);
        }
        var h = herd.gameObject.AddComponent<PaintedHerd>();
        MireAssets.Set(h, "birds", birds, "frames", frames);
        Points(h, "ways", runs.Select(r => r.way).ToArray());
        Points(h, "grounds", Enumerable.Range(0, c.floors.Length / 3).Select(i => new Vector3(c.floors[i * 3], c.floors[i * 3 + 1], c.floors[i * 3 + 2])).ToArray());

        for (int i = 0; i + 2 < c.branches.Length; i += 3) {
            bool secret = c.branches[i + 2] > 0f;
            var g = new GameObject(secret ? "Secret branch" : "Branch") { layer = LayerMask.NameToLayer("Ground") };
            g.transform.SetParent(root, false);
            g.transform.position = new Vector3(c.branches[i], c.branches[i + 1], 0f);
            var e = g.AddComponent<EdgeCollider2D>();
            e.points = new[] { new Vector2(0.2f, 0f), new Vector2(6.8f, 0f) };
            Through(e);
            // The branch lies five dots under the top of its picture.
            SpriteRenderer look = On(g.transform, "branch", c.branches[i], c.branches[i + 1], -12, new Vector2(0f, 31f / 36f), secret ? hidden : paint);
            MireAssets.Set(g.AddComponent<PaintedBranch>(), "ground", e, "picture", look, "secret", secret);
        }

        SpriteRenderer sun = On(root, "sun_0", c.sun[0], c.sun[1], -14, new Vector2(0.5f, 0f), paint);
        Transform sky = RegionKit.Child(root, "Flock");
        Object[] flock = Enumerable.Range(0, 44).Select(i => (Object)On(sky, "fly_0", c.sun[0], c.sun[1] + 7f, -15, new Vector2(0.5f, 0.5f), paint)).ToArray();
        MireAssets.Set(sun.gameObject.AddComponent<PaintedSun>(), "picture", sun, "frames", Frames("sun", 10, new Vector2(0.5f, 0f)), "flock", flock, "flight", Frames("fly", 4, new Vector2(0.5f, 0.5f)));
    }

    private static void Points(Object on, string field, Vector3[] values) {
        var so = new SerializedObject(on);
        SerializedProperty list = so.FindProperty(field);
        list.arraySize = values.Length;
        for (int i = 0; i < values.Length; i++) list.GetArrayElementAtIndex(i).vector3Value = values[i];
        so.ApplyModifiedPropertiesWithoutUndo();
    }
}

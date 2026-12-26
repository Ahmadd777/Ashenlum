using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

// What only the lake has: the other side of it (Tools/art/pixel/lake.py, Assets/Scripts/World/Lake).
public static partial class PlaceBuilder {
    [Serializable] private class Gap { public float left, right; }
    [Serializable] private class Sky2 { public string name; public bool day; public float follow, width, height, drift; }
    [Serializable] private class Frozen { public string file; public float x, y; public float[] box; }
    [Serializable] private class Watcher { public string file; public float x, y; }
    [Serializable] private class Lantern { public string id; public float x, y; }
    [Serializable] private class TwoSides { public float day, night, thick; public Gap[] holes; public Sky2[] sheets; public Glow[] windows; public Frozen thaw; public Watcher[] others; public Lantern lamp; }
    [Serializable] private class LakeBook { public TwoSides lake; }

    [MenuItem("Ashenlum/Places/The lake with two sides")]
    public static void Ice() {
        Own["MirrorLake"] = Turn;
        Build("MirrorLake");
    }

    private static Material Shaded(string name, string shader) {
        string path = $"Assets/mats/{name}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (m == null) AssetDatabase.CreateAsset(m = new Material(Shader.Find(shader)), path);
        m.shader = Shader.Find(shader);
        EditorUtility.SetDirty(m);
        return m;
    }

    private static void Turn(Dictionary<string, Transform> _) {
        TwoSides l = JsonUtility.FromJson<LakeBook>(System.IO.File.ReadAllText(Notes + "MirrorLake.json")).lake;
        Transform root = RegionKit.Child(RegionKit.Root, "The lake");
        var lake = root.gameObject.AddComponent<Lake>();
        MireAssets.Set(lake, "day", l.day, "night", l.night, "thick", l.thick, "upright", Shaded("LakeUpright", "Ashenlum/LakeUpright"));
        Pairs(lake, "holes", l.holes.Select(h => new Vector2(h.left, h.right)).ToArray());
        float middle = l.thick / 2f;

        // THE TWO SKIES
        Transform sky = RegionKit.Child(root, "The two skies");
        var air = sky.gameObject.AddComponent<LakeAir>();
        var so = new SerializedObject(air);
        SerializedProperty list = so.FindProperty("sheets");
        list.arraySize = l.sheets.Length;
        for (int i = 0; i < l.sheets.Length; i++) {
            Sky2 s = l.sheets[i];
            SpriteRenderer r = Picture(sky, s.name, 60f, (s.day ? l.day : l.night) - middle + s.height / 2f, -60 + i);
            r.drawMode = SpriteDrawMode.Tiled;
            r.size = new Vector2((Mathf.CeilToInt((80f + s.width) / s.width) + 1) * s.width, s.height);
            SerializedProperty p = list.GetArrayElementAtIndex(i);
            p.FindPropertyRelative("picture").objectReferenceValue = r;
            p.FindPropertyRelative("day").boolValue = s.day;
            foreach (var (field, v) in new[] { ("follow", s.follow), ("width", s.width), ("height", s.height), ("drift", s.drift) }) p.FindPropertyRelative(field).floatValue = v;
        }
        foreach (var (field, hex) in new[] { ("dayEnd", "#9fb2c4"), ("nightEnd", "#080f28") }) {
            var r = new GameObject(field).AddComponent<SpriteRenderer>();
            r.transform.SetParent(sky, false);
            r.sprite = MireAssets.Square;
            r.sharedMaterial = plain;
            r.sortingOrder = -61;
            ColorUtility.TryParseHtmlString(hex, out Color c);
            r.color = c;
            r.transform.localScale = new Vector3(240f, 90f, 1f);
            so.FindProperty(field).objectReferenceValue = r;
        }
        so.ApplyModifiedPropertiesWithoutUndo();

        // THE HOLES. The skin of water is the same from both sides, so it needs no twin.
        Transform skins = RegionKit.Child(root, "Skins of water");
        Object[] film = Frames("film", 8, new Vector2(0f, 0.5f));
        foreach (Gap h in l.holes)
            foreach (float level in new[] { l.day, l.night }) {
                SpriteRenderer r = Picture(skins, "film_0", h.left, level - middle, -1);
                r.sprite = (Sprite)film[0];
                MireAssets.Set(r.gameObject.AddComponent<Flames>(), "picture", r, "frames", film, "perSecond", 8f);
            }

        // THE WAVE WITH A LAMP IN IT, and the lamp that belongs to it on the other side.
        SpriteRenderer plug = Picture(RegionKit.Root, l.thaw.file, l.thaw.x, l.thaw.y, 1);
        plug.name = "Ice in the tunnel";
        plug.gameObject.layer = LayerMask.NameToLayer("Ground");
        MireAssets.Box(plug.gameObject, new Vector2((l.thaw.box[0] + l.thaw.box[2]) / 2f - l.thaw.x, (l.thaw.box[1] + l.thaw.box[3]) / 2f - l.thaw.y), new Vector2(l.thaw.box[2] - l.thaw.box[0], l.thaw.box[3] - l.thaw.box[1]), false);
        MireAssets.Set(plug.gameObject.AddComponent<LampSleeper>(), "lampId", l.lamp.id, "givesWay", true, "time", 2.2f, "sink", new Vector2(0f, -0.6f));
        SpriteRenderer lamp = Picture(RegionKit.Root, "lantern", l.lamp.x, l.lamp.y, -1);
        lamp.sprite = Held("lantern", new Vector2(0.5f, 0f));
        var glow = MireAssets.Light(lamp.transform, "Light", new Vector2(0f, 3f), 9f, 0f);
        MireAssets.Box(lamp.gameObject, new Vector2(0f, 1.6f), new Vector2(3f, 3.2f), true);
        WorldBuilder.Prompt(lamp.transform, new Vector2(0f, 5f));
        MireAssets.Set(lamp.gameObject.AddComponent<HungryLamp>(), "lampId", l.lamp.id, "price", 25, "verb", "Give light", "sprite", lamp, "glow", glow, "dead", new Color(0.55f, 0.6f, 0.78f));

        // WHO LIVES THERE
        Transform panes = RegionKit.Child(root, "Windows");
        var shy = panes.gameObject.AddComponent<ShyWindows>();
        MireAssets.Set(shy, "lit", Middle("pane_lit"), "someone", Middle("pane_bird"), "material", plain);
        Pairs(shy, "at", l.windows.Select(v => new Vector2(v.x, v.y)).ToArray());
        foreach (Watcher o in l.others) {
            Sprite s = Held(o.file, new Vector2(0.5f, 0f));
            SpriteRenderer r = Picture(RegionKit.Root, o.file, o.x + s.bounds.size.x / 2f, o.y, -1);
            r.sprite = s;
            MireAssets.Set(r.gameObject.AddComponent<LakeWatcher>(), "picture", r);
        }

        Transform[] ices = RegionKit.Scenery.Cast<Transform>().Where(t => t.name.StartsWith("ice_")).ToArray();
        Transform under = RegionKit.Child(root, "The ice from below");
        // The ice is seen from the night side too, hanging the other way round.
        foreach (Transform t in ices) {
            SpriteRenderer up = t.GetComponent<SpriteRenderer>(), r = Picture(under, t.name, t.position.x, 0f, up.sortingOrder);
            r.flipY = true;
            r.transform.position = new Vector3(t.position.x, l.night - middle - (t.position.y - (l.day - middle)), 0f);
        }

        var twins = RegionKit.Child(root, "Twins").gameObject.AddComponent<LakeTwins>();
        MireAssets.Set(twins, "pale", Shaded("LakePale", "Ashenlum/LakePale"));
        so = new SerializedObject(twins);
        void Fill(string field, params Transform[] with) {
            SerializedProperty all = so.FindProperty(field);
            all.arraySize = with.Length;
            for (int i = 0; i < with.Length; i++) all.GetArrayElementAtIndex(i).objectReferenceValue = with[i];
        }
        Fill("still", RegionKit.Scenery);
        // The ice itself lies on the line: it is its own twin. The ways to the other places are solid rock.
        Fill("without", new[] { sky, skins, panes, under }.Concat(Object.FindObjectsByType<Throat>(FindObjectsSortMode.None).Select(t => t.transform))
            .Concat(ices).ToArray());
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Pairs(Object on, string field, Vector2[] values) {
        var so = new SerializedObject(on);
        SerializedProperty list = so.FindProperty(field);
        list.arraySize = values.Length;
        for (int i = 0; i < values.Length; i++) list.GetArrayElementAtIndex(i).vector2Value = values[i];
        so.ApplyModifiedPropertiesWithoutUndo();
    }
}

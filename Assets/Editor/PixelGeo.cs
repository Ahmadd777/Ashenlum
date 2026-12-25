using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Tilemaps;

// Writes down the shape of a scene for the painter of the pixel world (Tools/art/pixel/world.py): the tiles, the rooms, every
// other thing one can stand on, and every thing that is more than decoration. Into Temp/geo/<Scene>.json.
public static class PixelGeo {
    public const string All = "Emberfall,Start,Right,Mire,CinderWorks,Spires,DimArchive,MirrorLake,Ascent,Shop,Finish";

    [MenuItem("Ashenlum/Pixel world/Write down the shapes")]
    public static void Write() => Write(All);

    public static void Write(string scenes) {
        Directory.CreateDirectory("Temp/geo");
        foreach (string s in scenes.Split(',')) {
            EditorSceneManager.OpenScene("Assets/Scenes/" + s + ".unity");
            File.WriteAllText("Temp/geo/" + s + ".json", Shape());
        }
        Debug.Log("[GEO] " + scenes);
    }

    private static string N(float v) => v.ToString("0.###", CultureInfo.InvariantCulture);
    private static string Q(string s) => "\"" + s.Replace("\\", "/").Replace("\"", "'").Replace("\n", " ") + "\"";
    private static string Box(Bounds b) => $"[{N(b.min.x)},{N(b.min.y)},{N(b.max.x)},{N(b.max.y)}]";

    private static string Shape() {
        var o = new StringBuilder("{\n\"maps\":[");
        string gap = "";
        foreach (Tilemap map in Object.FindObjectsByType<Tilemap>(FindObjectsSortMode.None)) {
            map.CompressBounds();
            BoundsInt b = map.cellBounds;
            if (b.size.x == 0) continue;
            Vector3 at = map.CellToWorld(b.min);
            o.Append(gap + $"{{\"name\":{Q(map.name)},\"x\":{N(at.x)},\"y\":{N(at.y)},\"cell\":{N(map.layoutGrid.cellSize.x * map.transform.lossyScale.x)},\"solid\":{(map.GetComponent<Collider2D>() != null ? 1 : 0)},\"rows\":[");
            for (int y = b.yMin; y < b.yMax; y++) {
                o.Append(y > b.yMin ? ",\"" : "\"");
                for (int x = b.xMin; x < b.xMax; x++) o.Append(map.HasTile(new Vector3Int(x, y, 0)) ? '#' : '.');
                o.Append('"');
            }
            o.Append("]}");
            gap = ",\n";
        }
        o.Append("],\n\"rooms\":[");
        gap = "";
        foreach (CameraRoomBounds r in Object.FindObjectsByType<CameraRoomBounds>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            o.Append(gap + $"{{\"name\":{Q(r.name)},\"box\":{Box(r.GetComponent<Collider2D>().bounds)}}}");
            gap = ",\n";
        }
        // Where the way runs on into the next region.
        o.Append("],\n\"doors\":[");
        gap = "";
        foreach (SceneTransition door in Object.FindObjectsByType<SceneTransition>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            DoorSign.Passage(door, out float inner, out float inward, out float floor, out float roof, out bool down);
            o.Append(gap + $"{{\"name\":{Q(door.name)},\"box\":{Box(door.GetComponent<Collider2D>().bounds)},\"inner\":{N(inner)},\"inward\":{N(inward)},\"floor\":{N(floor)},\"roof\":{N(roof)},\"down\":{(down ? 1 : 0)}}}");
            gap = ",\n";
        }
        // Everything with a collider or with a mind of its own.
        o.Append("],\n\"things\":[");
        gap = "";
        foreach (Transform t in Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            if (t.GetComponent<Tilemap>() != null || t.GetComponent<CameraRoomBounds>() != null || t.GetComponentInParent<Canvas>(true) != null) continue;
            var minds = new List<string>();
            foreach (MonoBehaviour m in t.GetComponents<MonoBehaviour>())
                if (m != null && m.GetType().Assembly.GetName().Name.StartsWith("Assembly-CSharp") && m is not ParallaxLayer) minds.Add(m.GetType().Name);
            Collider2D c = t.GetComponent<Collider2D>();
            if (c == null && minds.Count == 0) continue;
            var sr = t.GetComponent<SpriteRenderer>();
            GameObject prefab = PrefabUtility.GetCorrespondingObjectFromOriginalSource(t.gameObject);
            string path = "";
            for (Transform p = t.parent; p != null; p = p.parent) path = p.name + "/" + path;
            o.Append(gap + $"{{\"name\":{Q(t.name)},\"in\":{Q(path)},\"at\":[{N(t.position.x)},{N(t.position.y)}],\"turn\":{N(t.eulerAngles.z)},\"layer\":{Q(LayerMask.LayerToName(t.gameObject.layer))},\"on\":{(t.gameObject.activeInHierarchy ? 1 : 0)}");
            if (c != null) o.Append($",\"box\":{Box(c.bounds)},\"trigger\":{(c.isTrigger ? 1 : 0)},\"through\":{(c.usedByEffector ? 1 : 0)},\"kind\":{Q(c.GetType().Name)}");
            if (minds.Count > 0) o.Append(",\"minds\":" + Q(string.Join(" ", minds)));
            if (prefab != null) o.Append(",\"prefab\":" + Q(AssetDatabase.GetAssetPath(prefab)));
            if (sr != null && sr.sprite != null) o.Append($",\"sprite\":{Q(AssetDatabase.GetAssetPath(sr.sprite) + "#" + sr.sprite.name)},\"seen\":{Box(sr.bounds)},\"order\":{sr.sortingOrder}");
            o.Append('}');
            gap = ",\n";
        }
        return o.Append("]\n}\n").ToString();
    }
}

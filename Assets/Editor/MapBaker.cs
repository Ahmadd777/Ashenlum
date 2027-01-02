using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

// Reads the shape of every area out of its scene and stores it for the map screen. Run it again
// after changing a level: Ashenlum > Bake the map.
public static class MapBaker {
    private const string AssetPath = "Assets/Resources/MapData.asset";

    // In the order the player meets them, which is the order of the map's pages.
    private static readonly (string scene, string title)[] Areas = {
        ("Emberfall", "Emberfall"), ("Town", "The Hanging Town"), ("Glass", "The Glass House"), ("Street", "The Drowned Street"), ("Engine", "The Engine"),
        ("Sky", "The Tied Sky"), ("Book", "The Painted Book"), ("MirrorLake", "Mirror Lake"), ("Bones", "The Bird of Bones"), ("Ascent", "The Last Stair"), ("Finish", "Throne of Light"),
    };

    [MenuItem("Ashenlum/Bake the map")]
    public static void Bake() {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        string back = SceneManager.GetActiveScene().path;

        // Scenes first: opening one unloads any asset held here.
        var read = new List<MapData.Area>();
        foreach ((string scene, string title) in Areas)
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>($"Assets/Scenes/{scene}.unity") != null) read.Add(Read(scene, title));

        var data = AssetDatabase.LoadAssetAtPath<MapData>(AssetPath);
        if (data == null) {
            data = ScriptableObject.CreateInstance<MapData>();
            AssetDatabase.CreateAsset(data, AssetPath);
        }
        data.font = AssetDatabase.LoadAssetAtPath<TMPro.TMP_FontAsset>("Assets/Fonts/Cinzel-VariableFont_wght SDF.asset");
        data.areas = read;

        EditorUtility.SetDirty(data);
        AssetDatabase.SaveAssets();
        Debug.Log("[MapBaker] done: " + string.Join(", ", data.areas.ConvertAll(a => $"{a.title} {a.rooms.Count} rooms, {a.marks.Count} marks")));
        if (!string.IsNullOrEmpty(back)) EditorSceneManager.OpenScene(back);
    }

    private static MapData.Area Read(string scene, string title) {
        EditorSceneManager.OpenScene($"Assets/Scenes/{scene}.unity");
        Physics2D.SyncTransforms();
        var area = new MapData.Area { scene = scene, title = title };

        var min = new Vector2(float.MaxValue, float.MaxValue);
        var max = new Vector2(float.MinValue, float.MinValue);
        foreach (CameraRoomBounds room in Object.FindObjectsByType<CameraRoomBounds>(FindObjectsSortMode.InstanceID)) {
            Bounds b = room.GetComponent<BoxCollider2D>().bounds;
            area.rooms.Add(new MapData.Room { id = MapData.RoomId(scene, room.transform), area = Rect.MinMaxRect(b.min.x, b.min.y, b.max.x, b.max.y) });
            min = Vector2.Min(min, b.min);
            max = Vector2.Max(max, b.max);
        }
        if (area.rooms.Count > 254) Debug.LogError($"[MapBaker] {scene} has more rooms than a byte can count.");

        area.bounds = new RectInt(Mathf.FloorToInt(min.x) - 1, Mathf.FloorToInt(min.y) - 1, Mathf.CeilToInt(max.x - min.x) + 3, Mathf.CeilToInt(max.y - min.y) + 3);
        area.cells = new byte[area.bounds.width * area.bounds.height];
        // Tiles, not colliders: a composite has no shape until the game runs.
        var rock = new List<Tilemap>();
        foreach (Tilemap t in Object.FindObjectsByType<Tilemap>(FindObjectsSortMode.InstanceID))
            if (t.gameObject.layer == LayerMask.NameToLayer("Ground")) rock.Add(t);
        // A place without tiles (PlaceBuilder) hangs in the air: the map shows what he can stand on, and a little around it.
        bool hangs = rock.TrueForAll(t => !t.TryGetComponent(out TilemapRenderer r) || !r.enabled);
        var bridges = Object.FindObjectsByType<SagBridge>(FindObjectsSortMode.InstanceID);
        if (rock.Count == 0) Debug.LogWarning($"[MapBaker] {scene} has no tilemap on the Ground layer.");
        for (int y = 0; y < area.bounds.height; y++)
            for (int x = 0; x < area.bounds.width; x++) {
                var p = new Vector2(area.bounds.x + x + 0.5f, area.bounds.y + y + 0.5f);
                int room = Smallest(area.rooms, p);
                if (room >= 0 && (hangs ? Physics2D.OverlapCircle(p, 1.7f, RegionKit.GroundMask) != null || System.Array.Exists(bridges, b => b.Near(p, 1.7f)) : !rock.Exists(t => t.HasTile(t.WorldToCell(p))))) area.cells[y * area.bounds.width + x] = (byte)(room + 1);
            }

        foreach (CheckPoint c in Object.FindObjectsByType<CheckPoint>(FindObjectsSortMode.InstanceID)) Mark(area, MapData.MarkKind.Rest, c, "");
        foreach (SceneTransition t in Object.FindObjectsByType<SceneTransition>(FindObjectsSortMode.InstanceID)) Mark(area, MapData.MarkKind.Door, t, t.SceneToLoad);
        foreach (Throat t in Object.FindObjectsByType<Throat>(FindObjectsSortMode.InstanceID)) if (!string.IsNullOrEmpty(t.SceneToLoad)) Mark(area, MapData.MarkKind.Door, t, t.SceneToLoad);
        foreach (SceneDoor d in Object.FindObjectsByType<SceneDoor>(FindObjectsSortMode.InstanceID)) {
            // Only a shop is a shop. A rope is a way out, and there is none before it has been let down.
            if (d.SceneToLoad == "Shop") Mark(area, MapData.MarkKind.Shop, d, "");
            else Mark(area, MapData.MarkKind.Door, d, d.SceneToLoad, d is RopeWay r ? r.Remembers : "");
        }
        foreach (HungryLamp l in Object.FindObjectsByType<HungryLamp>(FindObjectsSortMode.InstanceID))
            Mark(area, MapData.MarkKind.Lamp, l, new SerializedObject(l).FindProperty("lampId").stringValue);
        return area;
    }

    private static void Mark(MapData.Area area, MapData.MarkKind kind, Component c, string id, string once = "") {
        // The way to him is found, not read from the map, whatever kind of way it is.
        bool secret = id == "Swift";
        var box = c.GetComponent<Collider2D>();
        area.marks.Add(new MapData.Mark { kind = kind, at = box != null ? box.bounds.center : c.transform.position, id = id, once = once, secret = secret });
    }

    // Where rooms overlap, the small one is the one a player would name.
    private static int Smallest(List<MapData.Room> rooms, Vector2 p) {
        int best = -1;
        float size = float.MaxValue;
        for (int i = 0; i < rooms.Count; i++) {
            Rect r = rooms[i].area;
            // Rooms are held a little apart for the camera; on paper they touch.
            var wide = new Rect(r.x - 0.7f, r.y - 0.7f, r.width + 1.4f, r.height + 1.4f);
            if (!wide.Contains(p) || r.width * r.height >= size) continue;
            size = r.width * r.height;
            best = i;
        }
        return best;
    }
}

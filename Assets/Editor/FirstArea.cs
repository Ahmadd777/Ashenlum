using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Tilemaps;

// The first area after it was played from New Game (Docs/study/first_play.md, 2026-12-31). Changes the scene that is there:
//   Shape()   the ground and what stands on it, then writes the shape down for the painter
//   then      py -3 world.py Emberfall      (in the project folder: Tools/art/pixel/world.py)
//   Paint()   the new picture, and the way down into the town
public static class FirstArea {
    private const string Path = "Assets/Scenes/Emberfall.unity";

    [MenuItem("Ashenlum/First area/1 Shape")]
    public static void Shape() {
        var scene = EditorSceneManager.OpenScene(Path);
        var map = GameObject.Find("Grid/Tilemap").GetComponent<Tilemap>();
        TileBase rock = map.GetTile(new Vector3Int(95, -8, 0)) ?? map.GetTile(new Vector3Int(120, -8, 0));

        // The hole he fell into without seeing it. Two steps he can see lead down instead.
        Fill(map, rock, 92, -10, 101, -7);
        Fill(map, rock, 92, -6, 95, 0);
        Fill(map, rock, 96, -6, 99, -3);
        // The way into the cave under the start. It held a giant, and the only way out was back to the beginning.
        Fill(map, rock, -19, -3, -10, -1);
        TilemapDresser.RebuildCollision(map);

        // One gift in this area, not two: only the sleeping bird asks for life.
        foreach (HungryLamp lamp in Object.FindObjectsByType<HungryLamp>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            var so = new SerializedObject(lamp);
            string id = so.FindProperty("lampId").stringValue;
            if (id == "ember_road") { Object.DestroyImmediate(lamp.gameObject); continue; }
            if (id != "ember_bird") continue;
            so.FindProperty("verb").stringValue = "Wake the bird";
            so.FindProperty("gift").objectReferenceValue = Lumen();
            so.FindProperty("gifts").intValue = 20;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
        foreach (LampSleeper roots in Object.FindObjectsByType<LampSleeper>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (new SerializedObject(roots).FindProperty("lampId").stringValue == "ember_road") Object.DestroyImmediate(roots.gameObject);
        foreach (string gone in new[] { "[Region] ember_harpy_1", "[Region] ember_kiwi_3", "[Region] ember_money_2" }) {
            GameObject go = GameObject.Find(gone);
            if (go != null) Object.DestroyImmediate(go);
        }

        // The first fire is free.
        Put("[Region] ember_checkpoint", "price", 0f);
        // The first bird sees him from far off and comes: a warning is only a lesson if it is seen.
        Put("[Region] ember_kiwi_1", "playerCheckRange", 14f);
        Ground("[Region] ember_kiwi_1", 42f, 26f, 56f);
        // The thorns throw him out at x 112. Whoever waits there must leave him time to stand up.
        Ground("[Region] ember_kiwi_2", 123f, 114f, 133f);

        GameObject keys = GameObject.Find("[Region] Controls Hint");
        if (keys.TryGetComponent(out ControlsHint page)) Object.DestroyImmediate(page);
        if (!keys.TryGetComponent(out Lessons _)) keys.AddComponent<Lessons>();

        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        PixelGeo.Write("Emberfall");
        Debug.Log("[FIRST] shaped");
    }

    [MenuItem("Ashenlum/First area/2 Paint")]
    public static void Paint() {
        PixelHud.Build();
        PixelWorldBuilder.Build("Emberfall");
        ThroatBuilder.FromEmberfall();
        Debug.Log("[FIRST] painted");
    }

    private static void Fill(Tilemap map, TileBase tile, int x0, int y0, int x1, int y1) {
        for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) map.SetTile(new Vector3Int(x, y, 0), tile);
    }

    // Where it stands, and how far it goes to look for him.
    private static void Ground(string bird, float x, float from, float to) {
        Transform t = GameObject.Find(bird).transform;
        t.position = new Vector3(x, t.position.y, t.position.z);
        CombatZone zone = t.GetComponentInChildren<CombatZone>(true);
        zone.pointA.position = new Vector3(from, t.position.y, 0f);
        zone.pointB.position = new Vector3(to, t.position.y, 0f);
        PrefabUtility.RecordPrefabInstancePropertyModifications(t);
        PrefabUtility.RecordPrefabInstancePropertyModifications(zone.pointA);
        PrefabUtility.RecordPrefabInstancePropertyModifications(zone.pointB);
    }

    private static Object Lumen() {
        var dropper = GameObject.Find("[Region] ember_kiwi_1").GetComponentInChildren<LumenDropper>(true);
        return new SerializedObject(dropper).FindProperty("lumenPrefab").objectReferenceValue;
    }

    private static void Put(string thing, string field, float value) {
        GameObject go = GameObject.Find(thing);
        if (go == null) { Debug.LogError("[FIRST] nothing is called " + thing); return; }
        foreach (MonoBehaviour m in go.GetComponentsInChildren<MonoBehaviour>(true)) {
            if (m == null) continue;
            var so = new SerializedObject(m);
            SerializedProperty p = so.FindProperty(field);
            if (p == null) continue;
            if (p.propertyType == SerializedPropertyType.Integer) p.intValue = (int)value; else p.floatValue = value;
            so.ApplyModifiedProperties();
            return;
        }
        Debug.LogError("[FIRST] " + thing + " has no " + field);
    }
}

using System.Collections.Generic;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Is he in the picture when he comes in? The outline that holds the camera was drawn before some of the doors were moved, and a door
// outside of it leaves him standing beside the screen. Checks every entrance of every scene in the game; Mend widens the outline where it fails.
public static class DoorCheck {
    private const float HalfWide = 20f, HalfHigh = 11.25f;
    // How far from the middle of the screen he may stand and still be seen with some room around him.
    private const float SeenX = 17f, SeenY = 9.5f;

    [MenuItem("Ashenlum/Doors/Check every entrance")]
    public static void Check() => Debug.Log("[DOORS]\n" + Run(false));

    [MenuItem("Ashenlum/Doors/Mend the camera outlines")]
    public static void Mend() => Debug.Log("[DOORS]\n" + Run(true));

    public static string Run(bool mend) {
        string back = EditorSceneManager.GetActiveScene().path;
        var told = new StringBuilder();
        foreach (EditorBuildSettingsScene s in EditorBuildSettings.scenes) {
            if (!s.enabled) continue;
            var scene = EditorSceneManager.OpenScene(s.path);
            Physics2D.SyncTransforms();
            GameObject holder = GameObject.Find("Camera/Camera Bounds");
            var doors = Object.FindObjectsByType<SceneEntrance>(FindObjectsInactive.Include, FindObjectsSortMode.InstanceID);
            if (holder == null || !holder.TryGetComponent(out PolygonCollider2D rim)) { told.AppendLine($"{scene.name}: no outline, {doors.Length} entrances"); continue; }

            List<string> bad = Faults(rim, doors);
            told.AppendLine($"{scene.name}: {doors.Length} entrances, {bad.Count} out of the picture");
            foreach (string b in bad) told.AppendLine("   " + b);
            if (!mend || bad.Count == 0) continue;
            if (Object.FindFirstObjectByType<PixelFrame>() == null) { told.AppendLine("   not mended: nothing else holds the camera to the room here"); continue; }

            // PixelFrame holds the picture to the rock, so the outline only has to be big enough.
            Bounds all = rim.bounds;
            foreach (SceneEntrance d in doors) all.Encapsulate(new Bounds(d.transform.position, new Vector3(HalfWide * 2f + 8f, HalfHigh * 2f + 8f)));
            var path = new[] { new Vector2(all.min.x, all.min.y), new Vector2(all.max.x, all.min.y), new Vector2(all.max.x, all.max.y), new Vector2(all.min.x, all.max.y) };
            for (int i = 0; i < path.Length; i++) path[i] = (Vector2)rim.transform.InverseTransformPoint(path[i]) - rim.offset;
            rim.pathCount = 1;
            rim.SetPath(0, path);
            Physics2D.SyncTransforms();
            told.AppendLine($"   mended, still out: {Faults(rim, doors).Count}");
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
        }
        if (!string.IsNullOrEmpty(back)) EditorSceneManager.OpenScene(back);
        return told.ToString();
    }

    private static List<string> Faults(PolygonCollider2D rim, SceneEntrance[] doors) {
        var bad = new List<string>();
        foreach (SceneEntrance d in doors) {
            Vector2 at = d.transform.position;
            if (Stands(rim, at, out Vector2 eye) && Mathf.Abs(at.x - eye.x) <= SeenX && Mathf.Abs(at.y - eye.y) <= SeenY) continue;
            string id = new SerializedObject(d).FindProperty("entranceId")?.stringValue;
            bad.Add($"{id} at {at.x:0.0},{at.y:0.0}: he stands {at.x - eye.x:0.0},{at.y - eye.y:0.0} from the middle");
        }
        return bad;
    }

    // The nearest place where the whole screen is inside the outline, found in growing squares.
    private static bool Stands(PolygonCollider2D rim, Vector2 at, out Vector2 eye) {
        eye = at;
        float best = float.MaxValue;
        for (int ring = 0; ring <= 60; ring++) {
            if (ring * ring > best) break;
            for (int x = -ring; x <= ring; x++)
                for (int y = -ring; y <= ring; y++) {
                    if (Mathf.Abs(x) != ring && Mathf.Abs(y) != ring) continue;
                    float far = x * x + y * y;
                    Vector2 c = at + new Vector2(x, y);
                    if (far >= best || !Holds(rim, c)) continue;
                    best = far;
                    eye = c;
                }
        }
        return best < float.MaxValue;
    }

    private static bool Holds(PolygonCollider2D rim, Vector2 c) =>
        rim.OverlapPoint(c + new Vector2(-HalfWide, -HalfHigh)) && rim.OverlapPoint(c + new Vector2(HalfWide, -HalfHigh)) &&
        rim.OverlapPoint(c + new Vector2(-HalfWide, HalfHigh)) && rim.OverlapPoint(c + new Vector2(HalfWide, HalfHigh));
}

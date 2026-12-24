using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Draws every enemy in every pose it hits from, with its boxes over the picture: red strikes,
// orange is its body, green is where it can be hurt. A red box on empty air is an unfair blow.
public static class HitboxSheet {
    private const int Cell = 420;
    private const float Units = 14f;

    [MenuItem("Ashenlum/Draw the hitboxes")]
    public static void Draw() {
        Directory.CreateDirectory("Temp/shots");
        foreach (string guid in AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/prefabs" })) {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (prefab.GetComponentInChildren<EnemyHitbox>(true) != null) Draw(prefab);
        }
        Debug.Log("[HITBOX] drawn");
    }

    private static List<(string, Sprite)> Poses(GameObject go) {
        var poses = new List<(string, Sprite)>();
        var clips = go.GetComponentInChildren<SpriteClips>(true);
        if (clips != null) {
            SerializedProperty all = new SerializedObject(clips).FindProperty("clips");
            for (int i = 0; i < all.arraySize; i++) {
                SerializedProperty c = all.GetArrayElementAtIndex(i), frames = c.FindPropertyRelative("frames");
                if (frames.arraySize > 0) poses.Add((c.FindPropertyRelative("name").stringValue, (Sprite)frames.GetArrayElementAtIndex(frames.arraySize / 2).objectReferenceValue));
            }
        }
        var animator = go.GetComponentInChildren<Animator>(true);
        if (clips == null && animator != null && animator.runtimeAnimatorController != null)
            foreach (AnimationClip clip in animator.runtimeAnimatorController.animationClips)
                foreach (EditorCurveBinding b in AnimationUtility.GetObjectReferenceCurveBindings(clip)) {
                    ObjectReferenceKeyframe[] keys = AnimationUtility.GetObjectReferenceCurve(clip, b);
                    if (keys[keys.Length / 2].value is Sprite s) poses.Add((clip.name, s));
                }
        if (poses.Count == 0) poses.Add(("still", go.GetComponentInChildren<SpriteRenderer>(true).sprite));
        return poses;
    }

    private static void Draw(GameObject prefab) {
        var scene = EditorSceneManager.NewPreviewScene();
        var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
        go.transform.position = Vector3.zero;
        var unlit = new Material(Shader.Find("Universal Render Pipeline/2D/Sprite-Unlit-Default"));
        SpriteRenderer body = null;
        foreach (SpriteRenderer r in go.GetComponentsInChildren<SpriteRenderer>(true)) {
            r.sharedMaterial = unlit;
            if (body == null) body = r;
            else r.enabled = false;
        }

        var camGo = new GameObject("Camera");
        EditorSceneManager.MoveGameObjectToScene(camGo, scene);
        var cam = camGo.AddComponent<Camera>();
        cam.scene = scene;
        cam.orthographic = true;
        cam.orthographicSize = Units * 0.5f;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(0.75f, 0.78f, 0.8f);
        // Creatures are drawn from the feet up, so the middle of the picture is above them.
        Vector2 centre = body.GetComponentInParent<EnemyHitbox>() != null ? Vector2.zero : new Vector2(0f, 2.5f);
        cam.transform.position = new Vector3(centre.x, centre.y, -20f);

        List<(string, Sprite)> poses = Poses(go);
        var sheet = new Texture2D(Cell * Mathf.Min(6, poses.Count), Cell * ((poses.Count + 5) / 6), TextureFormat.RGB24, false);
        var rt = new RenderTexture(Cell, Cell, 24);
        cam.targetTexture = rt;
        for (int i = 0; i < poses.Count; i++) {
            body.sprite = poses[i].Item2;
            cam.Render();
            RenderTexture.active = rt;
            var shot = new Texture2D(Cell, Cell, TextureFormat.RGB24, false);
            shot.ReadPixels(new Rect(0, 0, Cell, Cell), 0, 0);
            foreach (BoxCollider2D box in go.GetComponentsInChildren<BoxCollider2D>(true)) {
                bool hits = box.GetComponent<EnemyHitbox>() != null;
                bool own = box.gameObject.layer == 6;
                Outline(shot, box, centre, hits ? own ? new Color(1f, 0.55f, 0f) : Color.red : new Color(0f, 0.6f, 0.1f));
            }
            sheet.SetPixels(i % 6 * Cell, sheet.height - Cell * (i / 6 + 1), Cell, Cell, shot.GetPixels());
            Object.DestroyImmediate(shot);
        }
        sheet.Apply();
        File.WriteAllBytes($"Temp/shots/hb_{prefab.name.Replace(' ', '_')}.png", sheet.EncodeToPNG());
        Debug.Log($"[HITBOX] {prefab.name}: {string.Join(", ", poses.ConvertAll(p => p.Item1))}");
        RenderTexture.active = null;
        cam.targetTexture = null;
        Object.DestroyImmediate(rt);
        Object.DestroyImmediate(sheet);
        EditorSceneManager.ClosePreviewScene(scene);
    }

    private static void Outline(Texture2D on, BoxCollider2D box, Vector2 centre, Color color) {
        Vector2 at = box.transform.TransformPoint(box.offset);
        Vector2 half = Vector2.Scale(box.size, box.transform.lossyScale) * 0.5f;
        float k = Cell / Units;
        int x0 = (int)((at.x - Mathf.Abs(half.x) - centre.x) * k) + Cell / 2, x1 = (int)((at.x + Mathf.Abs(half.x) - centre.x) * k) + Cell / 2;
        int y0 = (int)((at.y - Mathf.Abs(half.y) - centre.y) * k) + Cell / 2, y1 = (int)((at.y + Mathf.Abs(half.y) - centre.y) * k) + Cell / 2;
        void Dot(int x, int y) {
            for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++)
                if (x + a >= 0 && y + b >= 0 && x + a < Cell && y + b < Cell) on.SetPixel(x + a, y + b, color);
        }
        for (int x = x0; x <= x1; x++) { Dot(x, y0); Dot(x, y1); }
        for (int y = y0; y <= y1; y++) { Dot(x0, y); Dot(x1, y); }
    }
}

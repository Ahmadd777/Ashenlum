using System;
using UnityEngine;

// The air behind the rooms of a pixel scene: sheets that repeat sideways and slide past each other. A region can have two kinds of
// air: the open one, and the one its rooms under the earth look at. Drawn by Tools/art/pixel/world.py, set up by PixelWorldBuilder.
[DefaultExecutionOrder(1000)]
public class PixelAir : MonoBehaviour {
    [Serializable]
    public class Sheet {
        public SpriteRenderer picture;
        [Tooltip("1 goes with the camera like the sky, 0 stays with the ground")] public float follow;
        public float width, height;
        public bool under;
    }

    [SerializeField] private Sheet[] sheets;
    [SerializeField] private Rect[] underRooms;
    [SerializeField] private float bottom, top;

    private const float Dot = 1f / PixelWorld.DotsPerUnit, ViewWidth = 40f, ViewHeight = 22.5f, FadeTime = 0.35f;
    private Transform view;
    private float under = -1f;

    // After the camera has moved, or the sheets tremble.
    private void LateUpdate() {
        if (view == null) {
            Camera cam = FindFirstObjectByType<Camera>();
            if (cam == null) return;
            view = cam.transform;
        }
        Vector2 eye = view.position;
        float want = 0f;
        foreach (Rect r in underRooms) if (r.Contains(eye)) want = 1f;
        under = under < 0f ? want : Mathf.MoveTowards(under, want, Time.unscaledDeltaTime / FadeTime);

        // High up in the region the sheets sit low, and the other way round: a small slide that never runs out.
        float high = Mathf.InverseLerp(bottom, top, eye.y);
        foreach (Sheet s in sheets) {
            float seen = s.under ? under : 1f;
            s.picture.enabled = s.under ? under > 0f : under < 1f;
            if (!s.picture.enabled) continue;
            s.picture.color = new Color(1f, 1f, 1f, seen);
            float slid = Snap(Mathf.Repeat(eye.x * (1f - s.follow), s.width));
            float spare = s.height - ViewHeight;
            // The left edge of a sheet lies on the left edge of the screen, the way it was drawn: a sun meant for the middle is in the middle.
            s.picture.transform.position = new Vector3(Snap(eye.x) - slid + (s.picture.size.x - ViewWidth) / 2f, Snap(eye.y + spare * (0.5f - high)), 0f);
        }
    }

    private static float Snap(float v) => Mathf.Round(v / Dot) * Dot;
}

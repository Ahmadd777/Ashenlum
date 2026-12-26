using System;
using UnityEngine;

// The two skies. The one of his side stands on the ice, the other hangs under it. They only slide sideways: up and down the ice is the
// line both are fixed to, or the picture would not fit together when it turns.
[DefaultExecutionOrder(1000)]
public class LakeAir : MonoBehaviour {
    [Serializable]
    public class Sheet {
        public SpriteRenderer picture;
        public bool day;
        [Tooltip("1 goes with the camera like the sky, 0 stays with the ground")] public float follow;
        public float width, height, drift;
    }

    [SerializeField] private Sheet[] sheets;
    [Tooltip("One colour each, for where the painted sky ends")] [SerializeField] private SpriteRenderer dayEnd, nightEnd;
    [SerializeField] private Color dayUnder = Color.white, nightUnder = Color.white;

    public Color End(bool below) => (below ? nightEnd : dayEnd).color;

    private const float Dot = 1f / PixelWorld.DotsPerUnit, ViewWidth = 40f;
    private Transform view;

    private void LateUpdate() {
        Lake lake = Lake.Here;
        if (lake == null) return;
        if (view == null) {
            Camera cam = FindFirstObjectByType<Camera>();
            if (cam == null) return;
            view = cam.transform;
        }
        Vector2 eye = view.position;
        bool below = lake.IsBelow(eye.y);
        float ice = lake.Middle(below), top = 0f;
        foreach (Sheet s in sheets) {
            bool upright = s.day != below;
            float slid = Snap(Mathf.Repeat(eye.x * (1f - s.follow) + s.drift * Time.time, s.width));
            s.picture.flipY = !upright;
            s.picture.color = upright ? Color.white : s.day ? dayUnder : nightUnder;
            // One width more on the left: while the picture turns, more of it is seen than the screen is wide.
            s.picture.transform.position = new Vector3(Snap(eye.x) - slid - s.width + (s.picture.size.x - ViewWidth) / 2f, ice + (upright ? 0.5f : -0.5f) * s.height, 0f);
            top = Mathf.Max(top, s.height);
        }
        Put(dayEnd, !below, dayUnder);
        Put(nightEnd, below, nightUnder);

        void Put(SpriteRenderer end, bool upright, Color under) {
            Vector3 size = end.transform.localScale;
            end.transform.position = new Vector3(eye.x, ice + (upright ? 1f : -1f) * (top - 0.5f + size.y / 2f), 0f);
        }
    }

    private static float Snap(float v) => Mathf.Round(v / Dot) * Dot;
}

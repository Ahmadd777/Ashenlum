using UnityEngine;

// Moves with the camera by a share of its travel: 0 stays with the ground, 1 stays with the sky.
// Anything below 0 sits between the player and the screen.
public class ParallaxLayer : MonoBehaviour {
    [SerializeField] private Vector2 follow = new Vector2(0.5f, 0.3f);

    // Where the camera is when the layer sits exactly where it was placed.
    [SerializeField] private Vector2 anchor;

    private const float Reach = 2f;
    private Vector3 home;
    private Transform view;

    private void Awake() => home = transform.position;

    // After Cinemachine has moved the camera, or the layer trembles.
    private void LateUpdate() {
        if (view == null) {
            // The game's camera does not carry the MainCamera tag, so Camera.main alone finds nothing.
            Camera cam = Camera.main != null ? Camera.main : FindFirstObjectByType<Camera>();
            if (cam == null) return;
            view = cam.transform;
        }
        Vector2 shift = Vector2.Scale((Vector2)view.position - anchor, follow);
        // Stone right behind one room comes softly to a stop, or it slides out into the room next door.
        if (follow.x > 0f && follow.x < 0.3f) shift = new Vector2(Reach * (float)System.Math.Tanh(shift.x / Reach), Reach * (float)System.Math.Tanh(shift.y / Reach));
        transform.position = home + (Vector3)shift;
    }
}

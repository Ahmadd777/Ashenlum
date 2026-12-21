using UnityEngine;

// Moves with the camera by a share of its travel: 0 stays with the ground, 1 stays with the sky.
// Anything below 0 sits between the player and the screen.
public class ParallaxLayer : MonoBehaviour {
    [SerializeField] private Vector2 follow = new Vector2(0.5f, 0.3f);

    // Where the camera is when the layer sits exactly where it was placed.
    [SerializeField] private Vector2 anchor;

    private Vector3 home;
    private Transform view;

    private void Awake() => home = transform.position;

    // After Cinemachine has moved the camera, or the layer trembles.
    private void LateUpdate() {
        if (view == null) {
            if (Camera.main == null) return;
            view = Camera.main.transform;
        }
        Vector2 moved = (Vector2)view.position - anchor;
        transform.position = home + new Vector3(moved.x * follow.x, moved.y * follow.y, 0f);
    }
}

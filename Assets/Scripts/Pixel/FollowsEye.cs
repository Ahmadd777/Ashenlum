using UnityEngine;

// Stands where the camera stands, so that ash falls through whatever is on the screen.
[DefaultExecutionOrder(1000)]
public class FollowsEye : MonoBehaviour {
    private Transform view;

    private void LateUpdate() {
        if (view == null) {
            Camera cam = FindFirstObjectByType<Camera>();
            if (cam == null) return;
            view = cam.transform;
        }
        transform.position = new Vector3(view.position.x, view.position.y, 0f);
    }
}

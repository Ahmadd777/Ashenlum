using UnityEngine;

// Grows or lies on the sleeper and goes up and down with her, in whole dots like her picture.
public class OnSleeper : MonoBehaviour {
    private float still;

    private void Start() => still = transform.position.y;

    private void LateUpdate() {
        Vector3 p = transform.position;
        p.y = still + Mathf.Round(Sleeper.RiseAt(p.x) * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;
        transform.position = p;
    }
}

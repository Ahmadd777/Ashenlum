using UnityEngine;

// A shutter that comes down behind him. It holds at once, whatever the eye still sees of the way it falls.
public class FallingGate : MonoBehaviour {
    [SerializeField] private Transform picture;
    [SerializeField] private float high = 23f, takes = 0.32f;

    private float age;

    private void OnEnable() { age = 0f; Put(); }

    private void Update() {
        if (age >= takes) return;
        age += Time.deltaTime;
        Put();
    }

    private void Put() {
        float t = Mathf.Clamp01(age / takes);
        picture.localPosition = new Vector3(0f, Mathf.Round(high * (1f - t * t) * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit, 0f);
    }
}

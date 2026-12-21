using UnityEngine;

// Keeps scenery alive: reeds lean, lanterns swing, water breathes. Every copy starts at its own
// point in the cycle, so a row of them never moves as one.
public class Sway : MonoBehaviour {
    [SerializeField] private float angle = 2.5f;
    [SerializeField] private Vector2 drift;
    [SerializeField] private float speed = 0.9f;

    private Vector3 home;
    private float baseAngle;
    private float phase;

    private void Awake() {
        home = transform.localPosition;
        baseAngle = transform.localEulerAngles.z;
        phase = transform.position.x * 0.37f + transform.position.y * 0.11f;
    }

    private void Update() {
        float s = Mathf.Sin(Time.time * speed + phase);
        if (angle != 0f) transform.localRotation = Quaternion.Euler(0f, 0f, baseAngle + s * angle);
        if (drift != Vector2.zero) transform.localPosition = home + (Vector3)(drift * s);
    }
}

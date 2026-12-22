using UnityEngine;

// Walks slowly across the far background, over and over, with a long wait between crossings.
public class Wanderer : MonoBehaviour {
    [SerializeField] private float speed = 0.5f;
    [SerializeField] private float distance = 40f;
    [SerializeField] private float bob = 0.25f;
    [SerializeField] private float stepsPerSecond = 0.6f;

    private Vector3 home;

    private void Awake() => home = transform.localPosition;

    private void Update() {
        float x = Mathf.Repeat(Time.time * speed, distance) - distance * 0.5f;
        float step = Mathf.Abs(Mathf.Sin(Time.time * stepsPerSecond * Mathf.PI));
        transform.localPosition = home + new Vector3(x, step * bob, 0f);
    }
}

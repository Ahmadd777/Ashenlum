using UnityEngine;

// Taller than the screen. It goes on by one notch with every blow and rests in between, and its steps are the way up.
public class GreatWheel : MonoBehaviour {
    [SerializeField] private float radius = 14f;
    [Tooltip("1: against the clock, so its right side goes up")] [SerializeField] private int turns = 1;
    [SerializeField] private float takes = 0.6f;
    [SerializeField] private WheelStep[] steps;
    [Tooltip("All pictures of one round, and how many notches that round is")] [SerializeField] private Sprite[] frames;
    [SerializeField] private int every = 1;
    [SerializeField] private SpriteRenderer picture;

    private float Angle => (Beat.Count + Mathf.SmoothStep(0f, 1f, Beat.Since / takes)) * turns;

    private void FixedUpdate() {
        // The small ones behind it only turn.
        if (steps.Length == 0) return;
        float notch = 360f / steps.Length;
        for (int i = 0; i < steps.Length; i++) {
            float a = (i + Angle) * notch * Mathf.Deg2Rad;
            steps[i].Go((Vector2)transform.position + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * radius);
        }
    }

    // After a few notches a wheel looks as it did before, so a few pictures are enough for the whole turn.
    private void LateUpdate() {
        float f = Mathf.Repeat(Angle / every, 1f);
        picture.sprite = frames[Mathf.FloorToInt(f * frames.Length) % frames.Length];
    }
}

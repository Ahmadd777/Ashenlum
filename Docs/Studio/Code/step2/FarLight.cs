using UnityEngine;

// A few pictures one after the other, for ever: a small light far away.
public class FarLight : MonoBehaviour {
    [SerializeField] private SpriteRenderer target;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float each = 0.45f;

    private void Update() {
        if (frames.Length > 0) target.sprite = frames[(int)(Time.time / each) % frames.Length];
    }
}

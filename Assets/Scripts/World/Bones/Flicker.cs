using UnityEngine;

// A fire that only has to burn: a few pictures one after the other.
[RequireComponent(typeof(SpriteRenderer))]
public class Flicker : MonoBehaviour {
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float rate = 10f;

    private SpriteRenderer picture;

    private void Awake() => picture = GetComponent<SpriteRenderer>();
    private void Update() { if (picture.enabled) picture.sprite = frames[(int)(Time.time * rate) % frames.Length]; }
}

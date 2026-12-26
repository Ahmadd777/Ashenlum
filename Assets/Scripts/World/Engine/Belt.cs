using UnityEngine;

// Never stops, whoever stands on it.
public class Belt : MonoBehaviour, ICarries {
    [SerializeField] private float speed = -5f;
    [SerializeField] private SpriteRenderer picture;
    [Tooltip("One link further with every picture")] [SerializeField] private Sprite[] frames;
    [SerializeField] private float link = 0.5f;

    public Vector2 Velocity => new(speed, 0f);

    private void Update() {
        int n = frames.Length;
        picture.sprite = frames[(Mathf.FloorToInt(Time.time * speed / link * n) % n + n) % n];
    }
}

using UnityEngine;

// Runs along the floor from where he landed, low enough to jump over, until it meets a wall.
public class FloorFire : MonoBehaviour {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float speed = 13f;

    private float end, age;
    private int way;

    public void Run(int direction, float to) {
        way = direction;
        end = to;
        look.flipX = way < 0;
    }

    private void Update() {
        age += Time.deltaTime;
        look.sprite = frames[(int)(age / 0.07f) % frames.Length];
        transform.position += Vector3.right * (way * speed * Time.deltaTime);
        if ((transform.position.x - end) * way > 0f) Destroy(gameObject);
    }
}

using UnityEngine;

// A tongue of fire left on the bone. It grows, burns and goes out; it only hurts while it stands tall.
public class BoneFlame : MonoBehaviour {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private EnemyHitbox burns;
    [SerializeField] private Sprite[] tall, low;
    [SerializeField] private float grows = 0.25f, lasts = 2f, dies = 0.35f;

    private float age;

    private void Awake() => burns.gameObject.SetActive(false);

    private void Update() {
        age += Time.deltaTime;
        if (age >= grows + lasts + dies) { Destroy(gameObject); return; }
        bool stands = age > grows && age < grows + lasts;
        if (burns.gameObject.activeSelf != stands) burns.gameObject.SetActive(stands);
        Sprite[] now = stands ? tall : low;
        // Each one a little out of step with its neighbour.
        picture.sprite = now[(int)(Time.time * 10f + transform.position.x) % now.Length];
    }
}

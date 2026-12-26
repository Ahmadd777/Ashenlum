using UnityEngine;

// A wave no higher than his knees. It runs until the ground ends or its strength does, and freezes where it stops.
public class IceWave : MonoBehaviour {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private EnemyHitbox hit;
    [SerializeField] private float speed = 9.5f, length = 10f, stays = 0.35f;
    [SerializeField] private LayerMask groundLayers;

    private int way = 1;
    private float gone, still;

    public void Run(int side) {
        way = side;
        look.flipX = side < 0;
    }

    private void Update() {
        if (still > 0f) {
            still -= Time.deltaTime;
            if (still > 0f) return;
            IceBits.At(transform.position, 9, 0.7f, 7f);
            SoundManager.PlayFrom(SoundId.GlassBreak, transform.position);
            Destroy(gameObject);
            return;
        }
        float step = speed * Time.deltaTime;
        Vector2 at = transform.position;
        bool ground = Physics2D.Raycast(at + new Vector2(0.6f * way, 0.6f), Vector2.down, 1.2f, groundLayers), wall = Physics2D.Raycast(at + Vector2.up * 0.6f, Vector2.right * way, 0.9f, groundLayers);
        if (!ground || wall || gone > length) { still = stays; hit.gameObject.SetActive(false); look.sprite = frames[1]; return; }
        gone += step;
        transform.position = at + Vector2.right * (step * way);
        look.sprite = frames[(int)(gone * 1.4f) % frames.Length];
    }
}

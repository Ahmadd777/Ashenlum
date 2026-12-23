using UnityEngine;

// A platform that is only there in the Lantern's light. Without the Lantern there is nothing to stand
// on, only a glint now and then to say there will be.
public class MirrorStep : MonoBehaviour {
    [SerializeField] private float glint = 0.1f;

    private SpriteRenderer sprite;
    private Collider2D ground;
    private Transform player;
    private bool there;
    private float seen;

    private void Start() {
        sprite = GetComponent<SpriteRenderer>();
        ground = GetComponent<Collider2D>();
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        ground.enabled = false;
    }

    private void Update() {
        if (player == null) return;
        // From its nearest edge, and a little slower to go than to come: nobody loses the floor he stands on.
        Bounds b = sprite.bounds;
        float gap = Vector2.Distance(player.position, new Vector2(Mathf.Clamp(player.position.x, b.min.x, b.max.x), b.max.y));
        bool now = PlayerLantern.Radius > 0f && gap < PlayerLantern.Radius + (there ? 1.5f : 0f);
        if (now != there) {
            there = now;
            ground.enabled = now;
            if (now) SoundManager.PlayFrom(SoundId.Reveal, transform.position);
        }
        seen = Mathf.MoveTowards(seen, there ? 1f : 0f, 5f * Time.deltaTime);
        float shine = glint * Mathf.Max(0f, Mathf.Sin(Time.time * 0.9f + transform.position.x));
        sprite.color = new Color(1f, 1f, 1f, Mathf.Max(seen, shine));
    }
}

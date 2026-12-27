using UnityEngine;

// The one who wears the old guard. It jumps out when the armour falls, runs from him, and then hurries home. One blow puts it out.
public class Coal : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteClips clips;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private float speed = 5.5f, home = 6.5f, up = 11f, gravity = 34f, far = 5f, safe = 0.35f;
    [SerializeField] private LayerMask groundLayers;

    public System.Action Struck;

    private Vector2 velocity, at;
    private float age, stays;
    private int way;
    private bool landed;

    public bool Out => gameObject.activeSelf;
    // The heap stirs: it is almost there.
    public bool Nearly => age > stays * 0.72f;

    public void Leave(Vector2 from, int away, float time) {
        at = from;
        way = away;
        stays = time;
        age = 0f;
        landed = false;
        velocity = new Vector2(speed * way, up);
        transform.position = at;
        gameObject.SetActive(true);
        clips.Play("run");
    }

    public bool TakeDamage(int damage, Vector2 from) {
        // Not by the same swing that felled the armour.
        if (age < safe) return false;
        IceBits.At(at, 16, 0.4f, 9f, IceBits.Hot);
        SoundManager.PlayFrom(SoundId.GlassBreak, at);
        Struck?.Invoke();
        gameObject.SetActive(false);
        return true;
    }

    private void Update() {
        age += Time.deltaTime;
        float house = transform.parent.position.x;
        bool back = age > stays * 0.6f;
        if (back) way = house > at.x ? 1 : -1;
        float pace = back ? home : Mathf.Abs(at.x - house) < far ? speed : 0f;
        // Never over an edge, never into a wall.
        bool open = Physics2D.Raycast(at + new Vector2(0.6f * way, 0.4f), Vector2.down, 1.6f, groundLayers)
            && !Physics2D.Raycast(at + Vector2.up * 0.4f, Vector2.right * way, 0.6f, groundLayers);
        if (!landed || !open && !back) pace = landed ? 0f : pace * (open ? 1f : 0f);
        velocity.x = pace * way;
        velocity.y -= gravity * Time.deltaTime;
        at += velocity * Time.deltaTime;
        if (velocity.y < 0f) {
            RaycastHit2D floor = Physics2D.Raycast(at + Vector2.up * 0.5f, Vector2.down, 0.55f, groundLayers);
            if (floor) { at.y = floor.point.y; velocity.y = pace > 0f ? 4f : 0f; landed = true; }
        }
        transform.position = at;
        sprite.flipX = way < 0;
        if (back && Mathf.Abs(at.x - house) < 0.4f || age > stays * 1.6f) gameObject.SetActive(false);
    }
}

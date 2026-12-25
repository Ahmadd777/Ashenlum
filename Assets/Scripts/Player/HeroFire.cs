using UnityEngine;
using static PlayerHealth;
using static PlayerState;

// The fire on the back of his head, which is also his life bar for anyone who never looks at the corner of the screen:
// a candle while he is whole, a torch when he is about to die. Only a picture; the drawings come from
// Tools/art/dark/player.py, and so do the places below, where the fire grows out of the head in each pose.
public class HeroFire : MonoBehaviour {
    private const float FramesPerSecond = 13f;
    private static readonly float[] Size = { 0.52f, 0.72f, 1.05f };

    private SpriteRenderer body, picture;
    private PlayerHealth health;
    private PlayerState state;
    private Rigidbody2D rb;
    private Sprite[] frames;
    private Vector2 root = new Vector2(-0.24f, 0.72f);
    private float size = Size[0], lean, struck;
    private int lastHp;

    public static HeroFire Attach(SpriteRenderer body, PlayerState state) {
        // The light is already in the drawing, his own fire on his own feathers. The lamps of a room washed it out.
        body.sharedMaterial = new Material(Shader.Find("Sprites/Default"));
        var fire = new GameObject("Fire").AddComponent<HeroFire>();
        fire.transform.SetParent(body.transform, false);
        fire.body = body;
        fire.state = state;
        fire.health = state.GetComponent<PlayerHealth>();
        fire.rb = state.GetComponent<Rigidbody2D>();
        fire.frames = Resources.LoadAll<Sprite>("Player/Fire");
        System.Array.Sort(fire.frames, (a, b) => string.CompareOrdinal(a.name, b.name));
        fire.picture = fire.gameObject.AddComponent<SpriteRenderer>();
        // Fire is not lit by anything.
        fire.picture.sharedMaterial = new Material(Shader.Find("Sprites/Default"));
        fire.picture.sortingLayerID = body.sortingLayerID;
        return fire;
    }

    private static Vector2 RootOf(PlayerStateType now) => now switch {
        PlayerStateType.Run or PlayerStateType.Dash => new Vector2(0.09f, 0.70f),
        PlayerStateType.Jump => new Vector2(-0.19f, 0.69f),
        PlayerStateType.SideAttack or PlayerStateType.UpAttack or PlayerStateType.DownAttack => new Vector2(0.06f, 0.70f),
        PlayerStateType.Burst => new Vector2(-0.34f, 0.66f),
        _ => new Vector2(-0.24f, 0.72f)
    };

    private void LateUpdate() {
        PlayerStateType now = state.CurrentState;
        picture.enabled = frames.Length > 0 && now != PlayerStateType.Dead && body.enabled;
        if (!picture.enabled) return;

        picture.sprite = frames[(int)(Time.time * FramesPerSecond) % frames.Length];

        // A blow nearly puts it out, and then it comes back bigger than it was.
        if (health.CurrentHP < lastHp) struck = 1f;
        lastHp = health.CurrentHP;
        struck = Mathf.MoveTowards(struck, 0f, 2.2f * Time.deltaTime);

        float goal = Size[(int)health.CurrentStabilityState];
        size = Mathf.Lerp(size, goal, 1f - Mathf.Exp(-5f * Time.deltaTime));
        root = Vector2.Lerp(root, RootOf(now), 1f - Mathf.Exp(-22f * Time.deltaTime));

        // Fire is left behind by whatever carries it.
        Vector2 v = rb.linearVelocity;
        bool left = body.flipX;
        float back = Mathf.Clamp(v.x * (left ? -1f : 1f) * 3.6f, -30f, 62f) + 10f;
        lean = Mathf.Lerp(lean, back, 1f - Mathf.Exp(-9f * Time.deltaTime));
        float drop = Mathf.Clamp(-v.y / 20f, -0.35f, 1f);

        transform.localPosition = new Vector3(left ? -root.x : root.x, root.y + 0.06f, 0f);
        transform.localRotation = Quaternion.Euler(0f, 0f, left ? -lean : lean);
        float tall = size * (1f + 0.35f * Mathf.Max(0f, drop) + 0.12f * Mathf.Abs(lean) / 62f) * (1f - 0.75f * struck * struck);
        transform.localScale = new Vector3(size * (1f - 0.18f * Mathf.Max(0f, drop)), tall, 1f);
        picture.flipX = left;
        picture.sortingOrder = body.sortingOrder - 1;
        picture.color = new Color(1f, 1f, 1f, body.color.a);
    }
}

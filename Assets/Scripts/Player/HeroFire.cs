using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using static PlayerHealth;
using static PlayerState;

// The fire on the back of his head, which is also his life bar for anyone who never looks at the corner of the screen:
// a candle while he is whole, a torch when he is about to die. Only a picture; Tools/art/practice/hero_move.py draws
// it and writes Resources/Player/Crown.txt, where the top of his head is in every picture of him: by the state alone
// the flame flew behind him whenever he ran. When little is left of him his back burns as well.
public class HeroFire : MonoBehaviour {
    private const float FramesPerSecond = 13f;
    private static readonly float[] Size = { 0.36f, 0.58f, 0.86f };

    private SpriteRenderer body, picture, rear;
    private PlayerHealth health;
    private PlayerState state;
    private Rigidbody2D rb;
    private Sprite[] frames;
    private readonly Dictionary<string, Vector2> crowns = new();
    private Vector2 root = new Vector2(0.18f, 1.21f);
    private float burning;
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
        fire.rear = new GameObject("Fire on his back").AddComponent<SpriteRenderer>();
        fire.rear.transform.SetParent(body.transform, false);
        fire.rear.sharedMaterial = fire.picture.sharedMaterial;
        fire.rear.sortingLayerID = body.sortingLayerID;
        var places = Resources.Load<TextAsset>("Player/Crown");
        foreach (string line in places.text.Split('\n')) {
            string[] w = line.Trim().Split(' ');
            if (w.Length == 3) fire.crowns[w[0]] = new Vector2(float.Parse(w[1], CultureInfo.InvariantCulture), float.Parse(w[2], CultureInfo.InvariantCulture));
        }
        return fire;
    }

    private void LateUpdate() {
        PlayerStateType now = state.CurrentState;
        picture.enabled = frames.Length > 0 && now != PlayerStateType.Dead && body.enabled;
        rear.enabled = picture.enabled && burning > 0.02f;
        if (!picture.enabled) return;

        picture.sprite = frames[(int)(Time.time * FramesPerSecond) % frames.Length];

        // A blow nearly puts it out, and then it comes back bigger than it was.
        if (health.CurrentHP < lastHp) struck = 1f;
        lastHp = health.CurrentHP;
        struck = Mathf.MoveTowards(struck, 0f, 2.2f * Time.deltaTime);

        float goal = Size[(int)health.CurrentStabilityState];
        size = Mathf.Lerp(size, goal, 1f - Mathf.Exp(-5f * Time.deltaTime));
        if (body.sprite != null && crowns.TryGetValue(body.sprite.name, out Vector2 crown)) root = Vector2.Lerp(root, crown, 1f - Mathf.Exp(-40f * Time.deltaTime));

        // Fire is left behind by whatever carries it.
        Vector2 v = rb.linearVelocity;
        bool left = body.flipX;
        float back = Mathf.Clamp(v.x * (left ? -1f : 1f) * 3.6f, -30f, 62f) + 10f;
        lean = Mathf.Lerp(lean, back, 1f - Mathf.Exp(-9f * Time.deltaTime));
        float drop = Mathf.Clamp(-v.y / 20f, -0.35f, 1f);

        transform.localPosition = new Vector3(left ? -root.x : root.x, root.y, 0.02f);
        transform.localRotation = Quaternion.Euler(0f, 0f, left ? -lean : lean);
        float tall = size * (1f + 0.35f * Mathf.Max(0f, drop) + 0.12f * Mathf.Abs(lean) / 62f) * (1f - 0.75f * struck * struck);
        transform.localScale = new Vector3(size * (1f - 0.18f * Mathf.Max(0f, drop)), tall, 1f);
        picture.flipX = left;
        picture.sortingOrder = body.sortingOrder;
        picture.color = new Color(1f, 1f, 1f, body.color.a);

        burning = Mathf.MoveTowards(burning, health.CurrentStabilityState == StabilityState.Low ? 1f : 0f, 3f * Time.deltaTime);
        if (!rear.enabled) return;
        rear.sprite = frames[(int)(Time.time * FramesPerSecond + 3f) % frames.Length];
        float behind = root.x - 0.50f;
        rear.transform.localPosition = new Vector3(left ? -behind : behind, root.y - 1.12f, 0.03f);
        rear.transform.localRotation = Quaternion.Euler(0f, 0f, left ? -lean - 22f : lean + 22f);
        rear.transform.localScale = new Vector3(1.05f, 1.25f, 1f) * burning;
        rear.flipX = !left;
        rear.sortingOrder = body.sortingOrder - 1;
        rear.color = picture.color;
    }
}

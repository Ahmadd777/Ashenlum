using UnityEngine;

// A vertebra of the bird that is standing up. It swings across in front of the neck and takes him along; behind the neck nobody can stand on it.
[RequireComponent(typeof(Rigidbody2D))]
public class TurningBone : MonoBehaviour, ICarries {
    [SerializeField] private float middle, wide = 15f, takes = 6f, begins;
    [Tooltip("1: in front of the neck it goes to the right. -1: against the others, so that they meet for a moment")] [SerializeField] private float turns = 1f;
    [SerializeField] private Collider2D ground;
    [SerializeField] private SpriteRenderer picture;
    [Tooltip("Shortly before it goes behind the neck it trembles")] [SerializeField] private float warns = 0.5f;

    public Vector2 Velocity { get; private set; }
    // In front of the neck, where he can stand on it and strike what sits on it.
    public bool Front { get; private set; }

    private Rigidbody2D rb;
    private float level, age;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        level = transform.position.y;
        age = begins * takes;
    }

    // Before it wakes and after it lies down again: bones one over the other, to stand on. While it gets up they are gone behind the neck.
    public void Lie(bool stands) {
        enabled = false;
        Front = stands;
        Velocity = Vector2.zero;
        rb.position = new Vector2(middle, level);
        ground.enabled = stands;
        Paint();
    }

    private void Paint() {
        picture.sortingOrder = Front ? 2 : -12;
        picture.color = Front ? Color.white : new Color(0.5f, 0.38f, 0.46f);
        picture.transform.localPosition = Vector3.zero;
    }

    private void FixedUpdate() {
        age += Time.fixedDeltaTime;
        // The first half of a round is in front, from one side to the other. Steady, so that he can judge the jump; behind the neck it hurries home.
        float part = Mathf.Repeat(age / takes, 1f);
        const float Shown = 0.68f;
        Front = part < Shown;
        float along = Front ? part / Shown : 1f - (part - Shown) / (1f - Shown);
        var to = new Vector2(middle + Mathf.Lerp(-wide, wide, along) * turns, level);
        Velocity = Front ? (to - rb.position) / Time.fixedDeltaTime : Vector2.zero;
        if (Mathf.Abs(Velocity.x) > 30f) Velocity = Vector2.zero;
        rb.MovePosition(to);
        ground.enabled = Front;
        Paint();
        bool leaves = Front && (Shown - part) * takes < warns;
        picture.transform.localPosition = new Vector3(leaves ? Mathf.Sin(Time.time * 60f) * 0.06f : 0f, 0f, 0f);
    }
}

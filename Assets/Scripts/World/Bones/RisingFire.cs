using UnityEngine;

// The fire at the foot of the dead bird. Every big knot of marrow he wakes lets it rise, and it never goes down again.
public class RisingFire : MonoBehaviour {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite[] frames;
    [Tooltip("It burns from its own place so far to the right. Beside it he is safe")] [SerializeField] private float wide = 44f;
    [SerializeField] private float speed = 3.1f;
    [Tooltip("Further under him than this it hurries: he must always see it at the lower edge of the picture")] [SerializeField] private float near = 8f;
    [SerializeField] private float hurry = 6.5f;
    [Tooltip("Below a third of his life it takes him for one of its own")] [SerializeField] private float kin = 0.7f;
    [SerializeField] private int burns = 10, burnsKin = 4;
    [Tooltip("Up to the next bone and no further, or being burned is a short cut")] [SerializeField] private float throws = 21f;
    [Tooltip("After it had him it draws breath")] [SerializeField] private float breath = 1.2f;

    public static RisingFire Now { get; private set; }
    public float Level => transform.position.y;
    public bool Rising => Level < goal - 0.01f;

    private float goal, pace, thrown, woke, full;
    private int touched;
    private PlayerMovement legs;
    private PlayerHealth life;
    private Rigidbody2D body;

    private void Awake() {
        Now = this;
        goal = Level;
    }

    private void OnDestroy() { if (Now == this) Now = null; }

    public void Feed(float to) {
        if (to <= goal) return;
        goal = to;
        woke = Time.time;
        touched = 0;
        SoundManager.Play(SoundId.MatriarchGust);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.8f, 2.4f, 2f);
    }

    private void Update() {
        if (legs == null) {
            legs = FindFirstObjectByType<PlayerMovement>();
            if (legs == null) return;
            life = legs.GetComponent<PlayerHealth>();
            body = legs.GetComponent<Rigidbody2D>();
        }
        bool weak = life.CurrentHP * 3 < life.MaxHP;
        picture.sprite = frames[(int)(Time.time * 9f) % frames.Length];
        bool over = body.position.x > transform.position.x && body.position.x < transform.position.x + wide;
        if (Rising && Time.time > full) {
            // It starts softly: the first second belongs to him.
            float wants = over && body.position.y - Level > near ? hurry : speed * (weak ? kin : 1f);
            pace = Mathf.MoveTowards(pace, wants, 14f * Time.deltaTime);
            transform.position = new Vector3(transform.position.x, Mathf.Min(goal, Level + pace * Time.deltaTime), 0f);
            if (!Rising) Debug.Log($"[BONES] the fire stands at {goal} after {Time.time - woke:0.0} s, he is at {body.position.y:0.0}, touched {touched} times, life {life.CurrentHP}");
        } else pace = 0f;
        if (over) Throw(weak);
    }

    // It does not swallow him, it throws him up: the race goes on, only with less life.
    private void Throw(bool weak) {
        thrown -= Time.deltaTime;
        if (thrown < -0.3f && body.position.y - 0.6f < Level && life.CurrentHP > 0) {
            thrown = 0.12f;
            full = Time.time + breath;
            pace = 0f;
            touched++;
            life.TakeDamage(weak ? burnsKin : burns, body.position + Vector2.down);
            legs.Launch();
        }
        if (thrown > 0f) body.linearVelocity = new Vector2(body.linearVelocity.x, throws);
    }
}

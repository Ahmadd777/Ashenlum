using UnityEngine;

// A line of writing that is read while he stands on it. The light runs from the first letter to the last, and a word that has been read
// carries nobody. With the light he only has to be faster than it. Against it he meets the hole it leaves, and jumps.
public class ReadLine : MonoBehaviour {
    [SerializeField] private SpriteRenderer[] words;
    [SerializeField] private Collider2D[] grounds;
    [SerializeField] private SpriteRenderer reader;
    [Tooltip("Units a second")] [SerializeField] private float speed = 12f;
    [SerializeField] private float back = 4f, fade = 0.3f;
    [Tooltip("He sees the first word light up before it goes")] [SerializeField] private float warns = 0.45f;

    private Collider2D hero;
    private PlayerMovement movement;
    private float at, left, right, rested, clock;
    private bool reading;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) {
            hero = p.GetComponentInParent<Rigidbody2D>().GetComponentInChildren<Collider2D>();
            movement = p.GetComponentInParent<PlayerMovement>();
        }
        left = grounds[0].bounds.min.x;
        right = grounds[grounds.Length - 1].bounds.max.x;
        reader.enabled = false;
    }

    private bool StandsHere() {
        if (hero == null || movement == null || movement.LastOnGroundTime <= 0f) return false;
        foreach (Collider2D c in grounds)
            if (c.enabled && c.IsTouching(hero)) return true;
        return false;
    }

    private void FixedUpdate() {
        if (!reading) {
            if (rested > 0f) {
                rested -= Time.fixedDeltaTime;
                if (rested <= 0f) foreach (Collider2D c in grounds) c.enabled = true;
            } else if (StandsHere()) {
                reading = true;
                at = left;
                clock = 0f;
            }
            return;
        }
        clock += Time.fixedDeltaTime;
        if (clock < warns) return;
        at += speed * Time.fixedDeltaTime;
        foreach (Collider2D c in grounds)
            if (c.enabled && at > c.bounds.max.x) c.enabled = false;
        if (at < right) return;
        reading = false;
        rested = back;
    }

    private void Update() {
        for (int i = 0; i < words.Length; i++) {
            // Shortly before they come back they show faintly, so nobody jumps into nothing.
            float want = grounds[i].enabled ? 1f : !reading && rested < 0.8f ? 0.45f : 0.1f;
            Color c = words[i].color;
            c.a = Mathf.MoveTowards(c.a, want, Time.deltaTime / fade);
            words[i].color = c;
        }
        reader.enabled = reading;
        if (reading) reader.transform.position = new Vector3(Mathf.Max(at, left), reader.transform.position.y, 0f);
    }
}

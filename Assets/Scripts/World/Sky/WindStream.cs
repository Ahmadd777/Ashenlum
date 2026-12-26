using UnityEngine;

// A road of wind. Whoever opens his wings in it goes with it, everybody else falls through. Some of them turn round every few seconds: then the
// lines slow down, stand, and go the other way. The less light he has left, the lighter he is, and the faster it takes him.
public class WindStream : MonoBehaviour {
    [SerializeField] private Vector2 to = new Vector2(20f, 0f);
    [SerializeField] private float half = 3f, speed = 15f;
    [Tooltip("Seconds one way. 0: it never turns")] [SerializeField] private float turns;
    [SerializeField] private float lull = 0.9f, offset;
    [SerializeField, Range(0f, 1f)] private float nearDeath = 0.3f;
    [Tooltip("Only to be seen: a wall of wind")] [SerializeField] private bool picture;
    [SerializeField] private Sprite[] lines;
    [SerializeField] private Material material;
    [SerializeField] private int count = 9, order = 3;

    private Glide wings;
    private Rigidbody2D body;
    private PlayerHealth health;
    private SpriteRenderer[] shown;
    private float[] along, across, pace;
    private bool inside;
    private float length;
    private Vector2 dir;

    // 1 with it, -1 against it, 0 while it makes up its mind.
    public float Flow {
        get {
            if (turns <= 0f) return 1f;
            float t = Mathf.Repeat(Time.time + offset, turns * 2f), into = Mathf.Repeat(t, turns);
            float strong = Mathf.Clamp01(into / (lull * 0.5f)) * Mathf.Clamp01((turns - into) / (lull * 0.5f));
            return (t < turns ? 1f : -1f) * Mathf.SmoothStep(0f, 1f, strong);
        }
    }

    private void Awake() {
        length = to.magnitude;
        dir = to / length;
        shown = new SpriteRenderer[count];
        along = new float[count];
        across = new float[count];
        pace = new float[count];
        for (int i = 0; i < count; i++) {
            shown[i] = new GameObject("Line").AddComponent<SpriteRenderer>();
            shown[i].transform.SetParent(transform, false);
            shown[i].sharedMaterial = material;
            shown[i].sortingOrder = order;
            along[i] = length * i / count;
            Again(i);
        }
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        wings = p.GetComponentInChildren<Glide>() ?? p.GetComponentInParent<Glide>();
        body = p.GetComponentInParent<Rigidbody2D>();
        health = p.GetComponentInParent<PlayerHealth>();
    }

    private void Again(int i) {
        across[i] = Random.Range(-half, half) * 0.9f;
        pace[i] = Random.Range(1.1f, 1.6f);
        shown[i].sprite = lines[Random.Range(0, lines.Length)];
    }

    private void Update() {
        float flow = Flow;
        for (int i = 0; i < shown.Length; i++) {
            along[i] += speed * pace[i] * flow * Time.deltaTime;
            if (along[i] > length || along[i] < 0f) { along[i] = Mathf.Repeat(along[i], length); Again(i); }
            float d = 1f / PixelWorld.DotsPerUnit;
            Vector2 at = (Vector2)transform.position + dir * along[i] + new Vector2(-dir.y, dir.x) * across[i];
            shown[i].transform.position = new Vector3(Mathf.Round(at.x / d) * d, Mathf.Round(at.y / d) * d, 0f);
            // Standing air cannot be seen.
            shown[i].enabled = Mathf.Abs(flow) > 0.25f + 0.05f * (i % 5);
        }
    }

    private void FixedUpdate() {
        if (picture || body == null || wings == null) return;
        Vector2 d = body.position - (Vector2)transform.position;
        float u = Vector2.Dot(d, dir), v = d.x * -dir.y + d.y * dir.x;
        bool now = u > -1f && u < length + 1f && Mathf.Abs(v) < half;
        if (now && !inside) SoundManager.Play(SoundId.Gust);
        inside = now;
        if (!now) return;
        float light = 1f + nearDeath * (1f - (float)health.CurrentHP / health.MaxHP);
        // It also holds him in its middle, softly: he can still leave it to either side.
        wings.Blow(dir * (speed * light * Flow) + new Vector2(-dir.y, dir.x) * Mathf.Clamp(-v * 1.6f, -4f, 4f));
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.cyan;
        Gizmos.DrawLine(transform.position, transform.position + (Vector3)to);
    }
}

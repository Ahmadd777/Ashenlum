using UnityEngine;

// Joint two of the last phoenix. The wing sweeps the whole room, and one feather is missing: he has to be as high as the gap.
// After a few sweeps it sticks, and for a moment its joint lies open.
public class BirdWing : MonoBehaviour {
    [SerializeField] private Transform wing;
    [Tooltip("From the lowest to the highest, one unit each")] [SerializeField] private SpriteRenderer[] feathers;
    [SerializeField] private Marrow joint;
    [Tooltip("The next floor. It is only there once the joint is out")] [SerializeField] private GameObject above;
    [SerializeField] private float floor, middle, wide = 21f;
    [Tooltip("How high the places are where he can stand, over the floor")] [SerializeField] private float[] levels = { 0f, 5f, 10.5f };
    [SerializeField] private float gap = 3.6f, warns = 0.9f, speed = 21f, rests = 0.35f, stuckFor = 2.8f;
    [SerializeField] private int sweeps = 5, damage = 15;
    [Tooltip("How far over the floor the joint lies open, and how high the room is")] [SerializeField] private float jointHigh = 1.1f, tall = 16f;
    [Tooltip("The crest: the floor itself burns, so he has to stay on the bones")] [SerializeField] private SpriteRenderer hot;
    [SerializeField] private float hotAfter = 3f, hotHigh = 1.6f;
    [SerializeField] private int burns = 10;

    public int Level { get; private set; }
    public bool Warns { get; private set; }
    public bool Sweeps { get; private set; }
    public bool Stuck { get; private set; }
    public bool Out => joint.Woken;
    public Vector2 Joint => joint.transform.position;
    public bool Hot => hot != null && hot.enabled;

    private PlayerHealth life;
    private Rigidbody2D body;
    private float side = -1f, until;
    private int count;
    private float came = -1f, burned;
    private bool struck;

    private void Start() {
        wing.position = new Vector3(middle + side * wide, floor, 0f);
        joint.gameObject.SetActive(false);
        if (above != null) above.SetActive(false);
        if (hot != null) hot.enabled = false;
        Show(-1);
        until = 0f;
    }

    private void Update() {
        if (life == null) {
            life = FindFirstObjectByType<PlayerHealth>();
            if (life == null) return;
            body = life.GetComponent<Rigidbody2D>();
        }
        if (Out) { Open(); return; }
        bool here = body.position.y > floor && body.position.y < floor + tall;
        if (here && came < 0f) came = Time.time;
        if (hot != null && here) Burn();
        if (!Warns && !Sweeps && !Stuck) {
            if (!here) { until = Time.time + 1.2f; return; }
            if (Time.time < until) return;
            // Never more than one place up or down: every gap can be reached.
            int next = Level == 1 ? (Random.value < 0.5f ? 0 : 2) : 1;
            Level = count == 0 ? 1 : next;
            Warns = true;
            struck = false;
            until = Time.time + warns;
            // The heads of the feathers go first.
            wing.localScale = new Vector3(side, 1f, 1f);
            Show(Level);
            SoundManager.Play(SoundId.MatriarchGust);
        } else if (Warns) {
            wing.position = new Vector3(middle + side * (wide - 1.5f * Mathf.Sin((until - Time.time) / warns * Mathf.PI)), floor, 0f);
            if (Time.time < until) return;
            Warns = false;
            Sweeps = true;
        } else if (Sweeps) {
            wing.position += Vector3.right * (-side * speed * Time.deltaTime);
            Touch();
            float along = (wing.position.x - middle) * -side;
            if (count == sweeps - 1 && along > 6f) {
                Sweeps = false;
                Stuck = true;
                until = Time.time + stuckFor;
                joint.transform.position = new Vector3(wing.position.x + side * 1.4f, floor + jointHigh, 0f);
                if (hot != null) joint.transform.position = new Vector3(middle + 1.2f, floor + jointHigh, 0f);
                joint.gameObject.SetActive(true);
                if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.3f, 2.4f, 2f);
            } else if (along >= wide) Home();
        } else if (Time.time > until) {
            Stuck = false;
            joint.gameObject.SetActive(false);
            count = -1;
            side = -side;
            wing.position = new Vector3(middle + side * wide, floor, 0f);
            Home();
            side = -side;
        }
    }

    private void Home() {
        Sweeps = false;
        side = -side;
        count++;
        until = Time.time + rests;
        Show(-1);
    }

    private void Touch() {
        if (struck || Mathf.Abs(body.position.x - wing.position.x) > 1.1f) return;
        float feet = body.position.y - 0.83f - floor, low = levels[Level];
        if (feet > tall || feet > low - 0.6f && feet + 1.5f < low + gap) return;
        struck = true;
        life.TakeDamage(damage, new Vector2(wing.position.x, body.position.y));
        Debug.Log($"[WING] hit him at {feet:0.0}, the gap was at {low}");
    }

    private void Show(int at) {
        for (int i = 0; i < feathers.Length; i++) feathers[i].enabled = at < 0 ? false : i + 0.5f < levels[at] || i + 0.5f > levels[at] + gap;
    }

    // It smokes before it burns, and it throws him up to the next bone.
    private void Burn() {
        float since = Time.time - came;
        hot.enabled = since > hotAfter - 1.2f;
        hot.color = new Color(1f, 1f, 1f, since > hotAfter ? 1f : 0.35f);
        if (since < hotAfter || body.position.y - 0.83f > floor + hotHigh || Time.time < burned) return;
        burned = Time.time + 0.7f;
        life.TakeDamage(burns, body.position + Vector2.down);
        life.GetComponent<PlayerMovement>().Launch();
        body.linearVelocity = new Vector2(body.linearVelocity.x, 24f);
        Debug.Log("[CREST] the floor burned him");
    }

    // It was beaten before: nothing of it is left but the bones.
    public void Clear() => joint.gameObject.SetActive(false);
    public void Sleep() { Clear(); opened = true; if (hot != null) hot.enabled = false; Show(-1); enabled = false; }

    private bool opened;
    private void Open() {
        if (opened) return;
        opened = true;
        if (above != null) above.SetActive(true);
        if (hot != null) hot.enabled = false;
        Warns = Sweeps = Stuck = false;
        Show(-1);
        Debug.Log("[WING] out");
    }
}

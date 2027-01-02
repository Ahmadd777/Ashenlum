using UnityEngine;

// Plays named runs of sprites, stretched to a length the caller chooses. That is why it is not an
// Animator: a wind-up has to last exactly as long as the warning it gives, and the attack code
// owns that number. A clip that is not looping holds its last frame.
public class SpriteClips : MonoBehaviour {
    [System.Serializable]
    public class Clip {
        public string name;
        public Sprite[] frames;
        public float frameTime = 0.1f;
        public bool loop;
        [Tooltip("How long each picture stands. Empty: all equally long, by the number above")] public float[] times;
        [Tooltip("How far it has gone at the end of each picture")] public float[] way;
        [Tooltip("The same pictures while a blow lands on it")] public Sprite[] struck;

        public bool Uneven => times is { Length: > 0 };
        public float Whole {
            get {
                if (!Uneven) return frameTime * frames.Length;
                float all = 0f;
                foreach (float t in times) all += t;
                return all;
            }
        }
    }

    [SerializeField] private SpriteRenderer target;
    public SpriteRenderer Target => target != null ? target : GetComponentInChildren<SpriteRenderer>();
    [SerializeField] private Clip[] clips;
    [SerializeField] private string playOnEnable = "idle";

    private Clip current;
    private string now = "", suit = "";
    public string Now => now;
    // The same runs drawn with something changed about it (its armour gone): "idle" is "idle2" while the suit is "2". Whatever has no such picture stays as it was.
    public string Suit {
        get => suit;
        set {
            suit = value ?? "";
            Clip same = current != null ? Find(now) : null;
            if (same == null) return;
            current = same;
            Show();
        }
    }
    private float frameTime;
    private float clock, whole, struckUntil;
    private bool backwards;

    private void Awake() {
        if (target == null) target = GetComponentInChildren<SpriteRenderer>();
    }

    private void OnEnable() {
        if (!string.IsNullOrEmpty(playOnEnable)) Play(playOnEnable);
    }

    // A length of 0 uses the clip's own pace.
    public void Play(string clip, float length = 0f, bool reverse = false) {
        Clip next = Find(clip);
        if (next == null || next.frames.Length == 0) {
            Debug.LogError($"[SpriteClips] '{name}' has no clip called '{clip}'.", this);
            return;
        }

        current = next;
        now = clip;
        frameTime = length > 0f ? length / next.frames.Length : next.frameTime;
        // Stretched as a whole: what was drawn to stand long still stands longest.
        whole = length > 0f ? length : next.Whole;
        clock = 0f;
        backwards = reverse;
        Show();
    }

    // A picture that is still to be drawn: whoever asks first can show something else.
    public bool Has(string clip) => Find(clip) is { frames: { Length: > 0 } };

    // Into the middle of it.
    public void Skip(float seconds) {
        clock += seconds;
        Show();
    }

    public void Struck(float seconds) => struckUntil = Time.time + seconds;

    // How far the clip that runs has carried it after this share of its time.
    public float Way(float share) {
        if (current?.way is not { Length: > 0 } way) return 0f;
        float at = Mathf.Clamp01(share) * current.Whole, before = 0f;
        for (int i = 0; i < way.Length; i++) {
            float time = current.Uneven ? current.times[i] : current.frameTime;
            if (at <= time || i == way.Length - 1) return Mathf.Lerp(before, way[i], time > 0f ? at / time : 1f);
            at -= time;
            before = way[i];
        }
        return before;
    }

    private int Uneven() {
        float all = current.Whole, at = whole > 0f ? clock * all / whole : all;
        if (current.loop) at %= all;
        int i = 0;
        while (i < current.times.Length - 1 && at >= current.times[i]) at -= current.times[i++];
        return Mathf.Min(i, current.frames.Length - 1);
    }

    private Clip Find(string clip) {
        if (suit != "")
            foreach (Clip c in clips)
                if (c.name == clip + suit) return c;
        foreach (Clip c in clips)
            if (c.name == clip) return c;
        return null;
    }

    private void Update() {
        if (current == null) return;
        clock += Time.deltaTime;
        Show();
    }

    private void Show() {
        int n = current.frames.Length;
        int i = frameTime <= 0f ? 0 : Mathf.FloorToInt(clock / frameTime);
        i = current.Uneven ? Uneven() : current.loop ? i % n : Mathf.Min(i, n - 1);
        if (backwards) i = n - 1 - i;
        Sprite[] from = Time.time < struckUntil && current.struck != null && i < current.struck.Length ? current.struck : current.frames;
        if (target != null) target.sprite = from[i];
    }
}

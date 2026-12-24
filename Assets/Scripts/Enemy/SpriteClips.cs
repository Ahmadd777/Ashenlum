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
    }

    [SerializeField] private SpriteRenderer target;
    [SerializeField] private Clip[] clips;
    [SerializeField] private string playOnEnable = "idle";

    private Clip current;
    public string Now => current != null ? current.name : "";
    private float frameTime;
    private float clock;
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
        frameTime = length > 0f ? length / next.frames.Length : next.frameTime;
        clock = 0f;
        backwards = reverse;
        Show();
    }

    private Clip Find(string clip) {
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
        i = current.loop ? i % n : Mathf.Min(i, n - 1);
        if (target != null) target.sprite = current.frames[backwards ? n - 1 - i : i];
    }
}

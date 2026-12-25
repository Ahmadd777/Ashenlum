using System.Collections.Generic;
using TMPro;
using UnityEngine;

// The key hints at the start of a new game. They stand over the place where the player wakes, wherever that is,
// fade as they walk off and are gone for good once they are far enough.
// Follows the device the player touched last: keyboard keys, or pad buttons (GameInput layout).
public class ControlsHint : MonoBehaviour {
    // One key cap in the scene, named "Key <name>", and what it reads on a pad.
    // An empty pad label hides the cap while a pad is in use.
    [System.Serializable]
    private struct PadLabel {
        public string key;
        public string pad;
        public PadLabel(string key, string pad) { this.key = key; this.pad = pad; }
    }

    [SerializeField] private float fadeStart = 3f;
    [SerializeField] private float fadeEnd = 9f;
    [SerializeField] private float height = 7f;

    // The four movement keys become one stick: D, next to its label, shows it; W, A and S hide.
    [SerializeField] private PadLabel[] padLabels = {
        new("W", ""), new("A", ""), new("S", ""), new("D", "LS"),
        new("Space", "A"), new("LMB", "X"), new("F", "LB"), new("E", "RB"),
    };

    private Rigidbody2D player;
    private Vector2 woke;
    private float still, shown;
    private readonly List<(SpriteRenderer sr, float a)> sprites = new();
    private readonly List<(TMP_Text text, float a)> texts = new();

    private readonly List<(GameObject cap, TMP_Text text, string keyLabel, string padLabel)> caps = new();
    private bool? showingPad;

    private void Start() {
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        if (run == null || !run.freshRun) { gameObject.SetActive(false); return; }

        WorldWords.LiftOverInk(gameObject);
        // It has to be read at a glance, on a lit wall as well as in the dark.
        var all = new Bounds(transform.position, Vector3.zero);
        int lowest = 0;
        foreach (SpriteRenderer sr in GetComponentsInChildren<SpriteRenderer>(true)) {
            sprites.Add((sr, 1f));
            all.Encapsulate(sr.bounds);
            lowest = Mathf.Min(lowest, sr.sortingOrder);
        }
        foreach (TMP_Text t in GetComponentsInChildren<TMP_Text>(true)) {
            texts.Add((t, 1f));
            t.ForceMeshUpdate();
            all.Encapsulate(t.GetComponent<Renderer>().bounds);
        }
        SpriteRenderer plate = WorldWords.Plate(transform, lowest - 1);
        WorldWords.Fit(plate, transform.InverseTransformPoint(all.center), (Vector2)all.size + new Vector2(7f, 3f));
        sprites.Add((plate, plate.color.a));

        FindCaps();
        ApplyDevice();
    }

    // Found by name, so the hint in the scene does not have to change.
    private void FindCaps() {
        foreach (Transform t in GetComponentsInChildren<Transform>(true)) {
            foreach (PadLabel p in padLabels) {
                if (t.name != "Key " + p.key) continue;

                TMP_Text text = t.GetComponentInChildren<TMP_Text>(true);
                if (text != null) caps.Add((t.gameObject, text, text.text, p.pad));
            }
        }
    }

    private void ApplyDevice() {
        bool pad = GameInput.UsingGamepad;
        if (showingPad == pad) return;
        showingPad = pad;

        foreach (var (cap, text, keyLabel, padLabel) in caps) {
            bool hidden = pad && string.IsNullOrEmpty(padLabel);
            cap.SetActive(!hidden);
            text.color = Color.black;
            text.text = pad ? padLabel : keyLabel;
        }
    }

    private void Update() {
        ApplyDevice();

        // A new game begins with a fall. The keys belong to the place where it ends, so they wait for it.
        if (still < 0.3f) {
            Fade(0f);
            if (GameManager.Instance.IsLoading) return;
        }
        if (player == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            player = p.GetComponent<Rigidbody2D>();
        }

        if (still < 0.3f) {
            still = Mathf.Abs(player.linearVelocity.y) < 0.05f ? still + Time.deltaTime : 0f;
            woke = player.position;
            transform.position = new Vector3(woke.x, woke.y + height, transform.position.z);
            return;
        }

        float dist = Vector2.Distance(player.position, woke);

        if (dist >= fadeEnd) {
            GameManager.Instance.activeRun.freshRun = false;
            gameObject.SetActive(false);
            return;
        }

        shown = Mathf.MoveTowards(shown, 1f, Time.deltaTime * 1.5f);
        Fade(shown * (1f - Mathf.InverseLerp(fadeStart, fadeEnd, dist)));
    }

    private void Fade(float k) {
        foreach (var (sr, a) in sprites) { Color c = sr.color; c.a = a * k; sr.color = c; }
        foreach (var (t, a) in texts) { Color c = t.color; c.a = a * k; t.color = c; }
    }
}

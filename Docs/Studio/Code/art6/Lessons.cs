using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

// One key at a time, in the place where it is needed, and it stays until the player has done it.
// All of them at once is a page nobody reads. The keys are drawn in dots (Resources/Pixel/Keys, by Docs/Studio/Art/dima/keys/keys.py).
public class Lessons : MonoBehaviour {
    [Serializable]
    private struct Lesson {
        public string id;
        public string keys;      // caps, divided by spaces
        public string words;
        public float from, to;   // where along the way it is shown
        public Vector2 at;
        public string after;     // not said before this has happened
        public Vector2 done;     // passed once he stands right of x and above y
    }

    [Header("Along the way")]
    [SerializeField] private Lesson[] road = {
        new() { id = "lesson_walk", keys = "A D", words = "Walk", from = -30f, to = 30f, at = new Vector2(1f, 5.5f), done = new Vector2(6f, -99f) },
        new() { id = "lesson_jump", keys = "Space", words = "Jump - hold it to go higher", from = 6f, to = 26f, at = new Vector2(14f, 7.5f), done = new Vector2(19f, 4.6f) },
        new() { id = "lesson_strike", keys = "LMB", words = "Strike", from = 24f, to = 56f, at = new Vector2(40f, 9.5f), done = new Vector2(48f, -99f) },
        new() { id = "lesson_down", after = "hook_seen", keys = "", words = "The hanging town lies below. Jump in.", from = 160f, to = 186f, at = new Vector2(177f, 0f), done = new Vector2(999f, 0f) },
    };

    [Header("When he is hurt and nobody is near")]
    [SerializeField] private string healId = "lesson_heal";
    [SerializeField] private float hurtBelow = 0.8f;
    [SerializeField] private float quiet = 7f;
    [SerializeField] private float healHeight = 4f;

    [Header("Whoever has struck so often knows it")]
    [SerializeField] private string strikeId = "lesson_strike";
    [SerializeField] private int enough = 3;

    [Header("While something hangs over him")]
    [SerializeField] private string upId = "lesson_up";
    [SerializeField] private float upPast = 86f;
    private int ups;
    private const float HealStays = 7f;
    private float healSaid;
    private int lastHp;

    [Header("From here on nothing is said of healing until he knows why he may want to stay hurt")]
    [SerializeField] private float hushFrom = 140f;
    [SerializeField] private string hushUntil = "hook_seen";

    [SerializeField] private float fade = 3f;

    // What stands for a key on a pad: a picture and what is written on it. The second of a pair has none, one stick is enough.
    private static readonly Dictionary<string, (string face, string label)> Pad = new() {
        ["A"] = ("stick", ""), ["D"] = ("", ""), ["W"] = ("stick_up", ""), ["Space"] = ("button", "A"), ["LMB"] = ("button", "X"), ["F"] = ("shoulder", "LB") };
    // In dots: from a key to the next, from the last key to the words, round all of it, and the height of a capital.
    private const int Between = 4, Before = 6, Round = 10, Capital = 7;
    private const float Dot = 1f / 16f;
    private static readonly Color Bone = new Color32(240, 228, 196, 255);

    private class Cap { public SpriteRenderer face; public TMP_Text label; }
    private readonly List<Cap> caps = new();
    private readonly Dictionary<string, Sprite> faces = new();

    private TMP_Text words;
    private SpriteRenderer plate;
    private Transform player;
    private PlayerHealth health;
    private PlayerInput input;
    private string showing = "";
    private string wanted = "";
    private Vector2 spot;
    private string line = "", keyLine = "";
    private float shown, held;
    private int blows;
    private bool pad;

    private void Start() {
        foreach (Sprite s in Resources.LoadAll<Sprite>("Pixel/Keys")) faces[s.name] = s;
        foreach (TMP_Text t in GetComponentsInChildren<TMP_Text>(true)) {
            // One line of words is enough: the first is kept, the others belong to the old page of keys.
            if (words == null && !t.transform.parent.name.StartsWith("Key ")) words = t;
            else t.gameObject.SetActive(false);
        }
        // The smooth keys of before.
        foreach (Transform t in GetComponentsInChildren<Transform>(true)) if (t.name.StartsWith("Key ")) t.gameObject.SetActive(false);
        if (words == null) return;
        words.color = Bone;
        int order = words.GetComponent<Renderer>().sortingOrder;
        plate = Face("Plate", order - 2);
        for (int i = 0; i < 2; i++) {
            TMP_Text label = Instantiate(words, transform);
            label.GetComponent<Renderer>().sortingOrder = order;
            caps.Add(new Cap { face = Face("Cap", order - 1), label = label });
        }
        WorldWords.LiftOverInk(gameObject);
        Lay();
        Fade(0f);
    }

    private SpriteRenderer Face(string called, int order) {
        var r = new GameObject(called).AddComponent<SpriteRenderer>();
        r.transform.SetParent(transform, false);
        // A dot of a key is a dot of the picture, whatever this object was scaled to.
        Vector3 s = transform.lossyScale;
        r.transform.localScale = new Vector3(1f / s.x, 1f / s.y, 1f);
        r.sharedMaterial = new Material(Shader.Find("Sprites/Default"));
        r.sortingLayerID = words.GetComponent<Renderer>().sortingLayerID;
        r.sortingOrder = order;
        return r;
    }

    private static string said = "";
    private static Vector2 saidAt;
    private static float saidUntil;

    // A line that belongs to a moment and not to a place.
    public static void Say(string what, Vector2 at, float seconds) {
        said = what;
        saidAt = at;
        saidUntil = Time.time + seconds;
    }

    private bool Learned(string id) => GameManager.Instance.HasSeenEvent(id);

    private void Learn(string id) {
        if (Learned(id)) return;
        GameManager.Instance.RegisterEvent(id);
        if (id == road[0].id) GameManager.Instance.activeRun.freshRun = false;
    }

    private void Update() {
        if (GameManager.Instance == null || GameManager.Instance.activeRun == null || words == null) return;
        if (player == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            player = p.transform;
            health = p.GetComponent<PlayerHealth>();
            input = p.GetComponent<PlayerInput>();
        }

        wanted = GameManager.Instance.IsLoading || UIState.Busy ? "" : Pick();

        // The old words go out before the new ones come.
        if (showing != wanted || pad != GameInput.UsingGamepad && shown > 0f) {
            shown = Mathf.MoveTowards(shown, 0f, Time.deltaTime * fade * 2f);
            if (shown <= 0f) Lay();
        } else if (showing != "") {
            // It hangs there for less than a second: its words may not take a third of that to come.
            shown = Mathf.MoveTowards(shown, 1f, Time.deltaTime * (showing == upId ? fade * 4f : fade));
        }
        Fade(shown);
    }

    private string Pick() {
        Vector2 me = player.position;

        if (Time.time < saidUntil) {
            spot = saidAt;
            line = said;
            keyLine = "";
            return "said";
        }
        if (!Learned(upId)) {
            if (me.x > upPast && me.y < 20f) Learn(upId);
            else if (Overhead(me, out Vector2 bird)) {
                if (showing == upId && input != null && input.AttackPressed && input.LookUpHeld && ++ups >= enough) Learn(upId);
                if (showing != upId) spot = bird + Vector2.up * 2.5f;
                line = "Strike up";
                keyLine = "W LMB";
                return upId;
            }
        }

        if (showing == strikeId && input != null && input.AttackPressed && ++blows >= enough) Learn(strikeId);
        if (showing == healId && input != null && input.HealAbilityHeld) {
            held += Time.deltaTime;
            if (held > 0.6f) Learn(healId);
        }
        if (health != null) {
            if (health.CurrentHP < lastHp) healSaid = 0f;
            lastHp = health.CurrentHP;
        }
        if (showing == healId) healSaid += Time.deltaTime;
        if (!Learned(healId) && healSaid < HealStays && (me.x < hushFrom || Learned(hushUntil)) && health != null && health.CurrentHP > 0 && health.CurrentHP < health.MaxHP * hurtBelow && Alone(me)) {
            if (showing != healId) spot = me + Vector2.up * healHeight;
            // He walked off with it unread: it comes along.
            else if (Mathf.Abs(spot.x - me.x) > 9f) return "";
            line = "Hold to heal";
            keyLine = "F";
            return healId;
        }

        foreach (Lesson l in road) {
            if (Learned(l.id)) continue;
            // Falls from the sky at the start: nothing is said before he stands.
            if (me.y > 20f) return "";
            if (me.x >= l.done.x && me.y >= l.done.y) { Learn(l.id); continue; }
            if (me.x < l.from || me.x > l.to) continue;
            if (!string.IsNullOrEmpty(l.after) && !Learned(l.after)) continue;
            spot = l.at;
            line = l.words;
            keyLine = l.keys;
            return l.id;
        }
        return "";
    }

    private static bool Overhead(Vector2 me, out Vector2 bird) {
        bird = default;
        foreach (FlyingEnemyAI e in FindObjectsByType<FlyingEnemyAI>(FindObjectsSortMode.None)) {
            bird = e.transform.position;
            if (Mathf.Abs(bird.x - me.x) < 2f && bird.y > me.y + 1f && bird.y < me.y + 10f && e.TryGetComponent(out EnemyState s) && s.IsAttacking && !s.IsDead) return true;
        }
        return false;
    }

    private bool Alone(Vector2 me) {
        foreach (EnemyHealth e in FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None))
            if (Vector2.Distance(e.transform.position, me) < quiet) return false;
        return true;
    }

    // Keys side by side, then the words, the whole row centred on its spot and every edge on a dot.
    private void Lay() {
        showing = wanted;
        pad = GameInput.UsingGamepad;
        foreach (Cap c in caps) { c.face.enabled = false; c.label.text = ""; }
        plate.enabled = showing != "";
        words.text = showing == "" ? "" : line;
        if (showing == "") return;

        var row = new List<(Cap cap, Sprite face, string label, int wide)>();
        int all = 0;
        foreach (string key in keyLine.Split(' ', StringSplitOptions.RemoveEmptyEntries)) {
            var (name, label) = pad && Pad.TryGetValue(key, out var onPad) ? onPad : key == "LMB" ? ("mouse_left", "") : ("key", key.ToUpperInvariant());
            if (name == "" || row.Count == caps.Count || !faces.TryGetValue(name, out Sprite face)) continue;
            Cap cap = caps[row.Count];
            int wide = (int)face.rect.width;
            // A longer word makes a wider key: its middle is repeated, whole pieces only.
            if (label.Length > 1 && face.border.x > 0f) {
                int ends = (int)(face.border.x + face.border.z), piece = wide - ends;
                wide = ends + piece * Mathf.Max(1, Mathf.CeilToInt((Wide(cap.label, label) + 8f - ends) / piece));
            }
            row.Add((cap, face, label, wide));
            all += wide + Between;
        }
        if (row.Count > 0) all += Before - Between;
        int text = Mathf.CeilToInt(Wide(words, line));
        all += text;

        Vector2 left = new(Mathf.Round(spot.x * 16f) * Dot - all / 2 * Dot, Mathf.Round(spot.y * 16f) * Dot);
        if (faces.TryGetValue("plate", out Sprite back)) {
            int ends = (int)(back.border.x + back.border.z), piece = (int)back.rect.width - ends;
            int wide = ends + piece * Mathf.Max(1, Mathf.CeilToInt((all + 2f * Round - ends) / piece));
            Show(plate, back, wide, left.x + (all - wide) * 0.5f * Dot, left.y);
        }
        float x = left.x;
        foreach (var (cap, face, label, wide) in row) {
            Show(cap.face, face, wide, x, left.y);
            float high = face.rect.height, top = face.name == "shoulder" ? 1f : 4f;
            if (label != "") Write(cap.label, x + Mathf.Floor((wide - Wide(cap.label, label) + 1f) * 0.5f) * Dot, left.y + (Mathf.Floor(high * 0.5f) - top - Capital) * Dot);
            x += (wide + Between) * Dot;
        }
        if (row.Count > 0) x += (Before - Between) * Dot;
        Write(words, x, left.y - 4f * Dot);
    }

    // In dots. The words are left standing in the letters they will be shown in.
    private static float Wide(TMP_Text t, string what) {
        t.text = what;
        t.enableWordWrapping = false;
        DotLetters.Cut(t, 0);
        t.ForceMeshUpdate();
        int n = t.textInfo.characterCount;
        return n == 0 ? 0f : (t.textInfo.characterInfo[n - 1].xAdvance - t.textInfo.characterInfo[0].origin) * Mathf.Abs(t.transform.lossyScale.x) / Dot;
    }

    private static void Show(SpriteRenderer r, Sprite face, int wide, float left, float middle) {
        r.enabled = true;
        r.sprite = face;
        r.drawMode = face.border.x > 0f ? SpriteDrawMode.Tiled : SpriteDrawMode.Simple;
        if (r.drawMode == SpriteDrawMode.Tiled) r.size = new Vector2(wide, face.rect.height) * Dot;
        // An uneven height has its middle inside a dot.
        r.transform.position = new Vector3(left + wide * 0.5f * Dot, middle + (face.rect.height % 2f) * 0.5f * Dot, r.transform.position.z);
    }

    // So that its first letter begins at x and its line stands on y.
    private static void Write(TMP_Text t, float x, float y) {
        t.ForceMeshUpdate();
        if (t.textInfo.characterCount == 0) return;
        TMP_CharacterInfo first = t.textInfo.characterInfo[0];
        t.transform.position += new Vector3(x, y, 0f) - Vector3.Scale(t.transform.TransformPoint(new Vector3(first.origin, first.baseLine, 0f)), new Vector3(1f, 1f, 0f));
        DotLetters.Settle(t);
    }

    private void Fade(float k) {
        plate.color = new Color(1f, 1f, 1f, k);
        foreach (Cap c in caps) { c.face.color = plate.color; c.label.alpha = k; }
        words.alpha = k;
    }
}

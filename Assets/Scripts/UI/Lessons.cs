using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

// One key at a time, in the place where it is needed, and it stays until the player has done it.
// All of them at once is a page nobody reads. Uses the key caps that lie under this object ("Key <name>").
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

    [SerializeField] private float gap = 0.3f;
    [SerializeField] private float fade = 3f;

    private readonly Dictionary<string, Transform> caps = new();
    private readonly Dictionary<string, TMP_Text> marks = new();
    private readonly Dictionary<string, string> keyboard = new();
    private static readonly Dictionary<string, string> Pad = new() { ["A"] = "LS", ["D"] = "", ["Space"] = "A", ["LMB"] = "X", ["F"] = "LB", ["W"] = "LS" };

    private TMP_Text words;
    private SpriteRenderer plate;
    private readonly List<(SpriteRenderer sr, float a)> sprites = new();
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
        WorldWords.LiftOverInk(gameObject);
        int lowest = 0;
        foreach (Transform t in GetComponentsInChildren<Transform>(true)) {
            if (!t.name.StartsWith("Key ")) continue;
            string key = t.name.Substring(4);
            caps[key] = t;
            marks[key] = t.GetComponentInChildren<TMP_Text>(true);
            if (marks[key] != null) keyboard[key] = marks[key].text;
        }
        foreach (TMP_Text t in GetComponentsInChildren<TMP_Text>(true)) {
            if (t.transform.parent.name.StartsWith("Key ")) continue;
            // One line of words is enough: the first is kept, the others belong to the old page of keys.
            if (words == null) words = t;
            else t.gameObject.SetActive(false);
        }
        foreach (SpriteRenderer sr in GetComponentsInChildren<SpriteRenderer>(true)) {
            sprites.Add((sr, 1f));
            lowest = Mathf.Min(lowest, sr.sortingOrder);
        }
        plate = WorldWords.Plate(transform, lowest - 1);
        plate.color = new Color(plate.color.r, plate.color.g, plate.color.b, 0.6f);
        sprites.Add((plate, plate.color.a));
        foreach (Transform cap in caps.Values) cap.gameObject.SetActive(false);
        Fade(0f);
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

    // Caps side by side, then the words, the whole row centred on its spot.
    private void Lay() {
        showing = wanted;
        pad = GameInput.UsingGamepad;
        foreach (Transform cap in caps.Values) cap.gameObject.SetActive(false);
        if (showing == "") return;

        transform.position = new Vector3(spot.x, spot.y, transform.position.z);
        float x = spot.x;
        foreach (string key in keyLine.Split(' ', StringSplitOptions.RemoveEmptyEntries)) {
            if (!caps.TryGetValue(key, out Transform cap)) continue;
            string label = pad && Pad.TryGetValue(key, out string p) ? p : keyboard.GetValueOrDefault(key, key);
            if (label == "") continue;
            if (marks[key] != null) { marks[key].text = label; marks[key].color = Color.black; }
            cap.gameObject.SetActive(true);
            x = Put(cap, cap.GetComponentInChildren<SpriteRenderer>(true).bounds, x) + gap;
        }
        words.text = line;
        words.ForceMeshUpdate();
        x = Put(words.transform, words.GetComponent<Renderer>().bounds, x);

        // It was laid from the middle to the right.
        float back = (x - spot.x) * 0.5f;
        foreach (Transform cap in caps.Values) if (cap.gameObject.activeSelf) cap.position += Vector3.left * back;
        words.transform.position += Vector3.left * back;
        DotLetters.Settle(words);
        WorldWords.Fit(plate, Vector2.zero, new Vector2((x - spot.x) * 1.2f + 1.5f, 2.6f));
    }

    private float Put(Transform t, Bounds b, float left) {
        t.position += new Vector3(left - b.min.x, spot.y - b.center.y, 0f);
        return left + b.size.x;
    }

    private void Fade(float k) {
        foreach (var (sr, a) in sprites) { Color c = sr.color; c.a = a * k; sr.color = c; }
        foreach (TMP_Text t in marks.Values) if (t != null) t.alpha = k;
        if (words != null) words.alpha = k;
    }
}

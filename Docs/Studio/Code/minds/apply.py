# Puts the Weigher's mind (Design/05_minds.md b, 02_foes.md d) into the project.
#   py -3 Docs/Studio/Code/minds/apply.py out <folder>   writes the changed files there, to compile them outside Unity
#   py -3 Docs/Studio/Code/minds/apply.py go             writes them into the project, once
# Then in Unity: MindBuilder.Weigher() (numbers in the prefab).
import os, sys, uuid
B = 'Assets/Scripts/Enemy/BossSpecials/Regions/RegionBoss.cs'; W = 'Assets/Scripts/Enemy/Town/Weigher.cs'
S = None
for d, _, f in os.walk('Assets/Scripts'):
    if 'SpriteClips.cs' in f: S = os.path.join(d, 'SpriteClips.cs').replace('\\', '/')
files = {}
def edit(path, *pairs):
    t = files.get(path) or open(path, encoding='utf-8-sig', newline='').read().replace('\r\n', '\n')
    for a, b in pairs:
        assert t.count(a) == 1, (path, t.count(a), a[:90])
        t = t.replace(a, b)
    files[path] = t

edit(S, ('    private Clip Find(string clip) {\n', '    // A picture that is still to be drawn: whoever asks first can show something else.\n    public bool Has(string clip) => Find(clip) is { frames: { Length: > 0 } };\n\n    private Clip Find(string clip) {\n'))
edit(B,
('    protected virtual string Opener(int phase) => null;\n', '''    protected virtual string Opener(int phase) => null;
    // Which of these comes next (Docs/Studio/Design/05_minds.md). By lot, unless this one looks at what he does. Asked between two strings only, never inside one.
    protected virtual string Choose(List<string> may) => may[Random.Range(0, may.Count)];
    // What it has noticed about him, gone with the fight.
    protected virtual void Forget() { }
'''),
('        bag.Clear();\n        Doing = "";\n        BossBar.Hide();\n', '        bag.Clear();\n        Forget();\n        Doing = "";\n        BossBar.Hide();\n'),
('choices.Count == 0 ? last : choices[Random.Range(0, choices.Count)];', 'choices.Count == 0 ? last : Choose(choices);'))

edit(W,
('using System.Collections;\n', 'using System.Collections;\nusing System.Collections.Generic;\n'),
('''//            up over her, and her bill is stuck in the wicker: that is the moment to hit her. Twice in phase 2, three times in phase 3.
''', '''//            up over her, and her bill is stuck in the wicker: that is the moment to hit her.
'''),
('''// From a third of her life on the rope is going, and the pans do not hang still.
''', '''// From a third of her life on the rope is going, and the pans do not hang still.
// Her mind (Docs/Studio/Design/05_minds.md): she counts how he gets away from the lone Drop. One clang of her irons: she has noticed. Two: next time
// she has an answer, and who knows that can fool her. Between the strings she picks by where he stands, so he can call the one he likes.
'''),
('squatTime = 0.45f', 'squatTime = 0.5f'),
('    [SerializeField] private float shadowTime = 0.62f;\n', '''    [Tooltip("From leaving the pan to landing, in each part")] [SerializeField] private float[] awayTime = { 1.29f, 1.12f, 1.1f };
    [Tooltip("So long before she lands the shadow no longer follows him")] [SerializeField] private float[] stillTime = { 0.62f, 0.5f, 0.5f };
'''),
('''    [Tooltip("How long her bill is stuck after the last one. Whoever was thrown is in the air for almost two seconds, and has to come down in time to use it")]
    [SerializeField] private float stuckTime = 1.8f;
''', '''    [Tooltip("Stuck when he was thrown over her. He is in the air for a second and a half, and has to come down in time to use it")]
    [SerializeField] private float crossedTime = 2.8f;
    [Tooltip("Stuck when he only stepped aside, and when he stepped the other way than she expected")] [SerializeField] private float steppedTime = 0.9f;
    [SerializeField] private float fooledTime = 1.4f;
'''),
('drawTime = 0.46f', 'drawTime = 0.5f'), ('scoopRest = 0.55f', 'scoopRest = 0.9f'), ('againTime = 0.24f', 'againTime = 0.3f'),
('''    [SerializeField] private float lastSway = 1.1f;
''', '''    [SerializeField] private float lastSway = 1.1f;

    [Header("Her mind")]
    [Tooltip("So far beside him the shadow lies, on the side he always steps to")] [SerializeField] private float lead = 1.5f;
    [Tooltip("So much of the pan has to be left on his other side, or she does not do it")] [SerializeField] private float room = 2f;
    [Tooltip("Nearer than this on her pan: pecks. Further: sweeps")] [SerializeField] private float close = 4.5f;
'''),
('''    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Drop", "Scoop" } : new[] { "Drop", "Scoop", "Pecks" };
    protected override string Opener(int phase) => "Drop";
''', '''    private enum Habit { None, Cross, StepLeft, StepRight }
    private Habit habit;
    private int seen, others = 2;
    private bool warned;
    private string before = "";
    public string Mind => $"{habit} {seen}{(warned ? " warned" : "")}";

    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Drop", "Scoop" } : new[] { "Drop", "Scoop", "Pecks", "DropScoop" };
    protected override string Opener(int phase) => "Drop";

    protected override void Forget() {
        habit = Habit.None;
        seen = 0;
        others = 2;
        warned = false;
        before = "";
    }

    // By where he stands. Every third string is the lone Drop: that is the one she counts.
    protected override string Choose(List<string> may) {
        if (others >= (Phase == 1 ? 1 : 2)) return "Drop";
        if (Phase == 1) return "Scoop";
        string[] table = { "Pecks", "Scoop", Phase == 2 ? "DropScoop" : "Scoop" };
        int line = !SamePan ? 2 : Gap <= close ? 0 : 1;
        // Never the same twice running: then the next line.
        while (table[line] == before) line = (line + 1) % table.Length;
        return table[line];
    }
'''),
('clips.Now == "stuck" || clips.Now == "free"', 'clips.Now is "stuck" or "free" or "outwitted" or "count1" or "count2"'),
('''        if (move == "Drop") for (int i = phase; i > 0; i--) yield return Drop(i == 1 ? stuckTime : betweenDrops, i == phase);
        else {
            if (!SamePan) yield return Hop();
            if (move == "Pecks") yield return Pecks();
            else for (int i = 1; i <= phase; i++) yield return Scoop(i == 1, i == phase);
        }
''', '''        before = move;
        others = move == "Drop" ? 0 : others + 1;
        switch (move) {
            case "Drop":
                yield return Drop(true, phase < 3, true);
                // Who was not taken in by her answer has his opening now, and not after one more.
                if (phase == 3 && !opened) yield return Drop(false, true, false);
                break;
            case "DropScoop":
                yield return Drop(true, false, false);
                yield return Scoop(false, true);
                break;
            case "Pecks":
                if (!SamePan) yield return Hop();
                yield return Pecks(phase < 3);
                if (phase == 3) yield return Drop(true, true, false);
                break;
            default:
                // A sweep and one back in the second part, one more in the third. Not after a hop: her landing sinks the pan, and a full jump would come down inside the third.
                int sweeps = SamePan ? phase : Mathf.Min(phase, 2);
                if (!SamePan) yield return Hop();
                for (int i = 1; i <= sweeps; i++) yield return Scoop(i == 1, i == sweeps);
                break;
        }
'''),
)
t = files[W]; a = t.index('    private IEnumerator Drop('); b = t.index('    private IEnumerator Scoop(')
files[W] = t[:a] + '''    private bool opened;

    // counts: the lone one. Only this is counted, and only this is answered.
    private IEnumerator Drop(bool first, bool last, bool counts) {
        float squat = Windup(first ? squatTime : againTime), shadow = awayTime[phase - 1] - above / riseSpeed - fallTime, lies = shadow + fallTime - stillTime[phase - 1];
        // Which pan she wants is decided now, and nothing about it changes any more.
        int his = scales.SideOf(player.position.x), want = his;
        bool thinks = counts && Phase > 1 && warned, turns = thinks && habit == Habit.Cross;
        float aside = !thinks || turns ? 0f : habit == Habit.StepRight ? lead : -lead;
        if (turns) want = 1 - his;
        opened = false;

        // Toward the pan she wants. Is she on it already and he on the other, then away from him.
        if (turns && want != side) Face(scales.Centre(want) >= transform.position.x ? 1 : -1);
        else if (turns) Face(player.position.x >= transform.position.x ? -1 : 1);
        else Face();
        SoundManager.Play(SoundId.BruteTell);
        Squash(1.2f, 0.82f);
        string look = want == side ? "squat_near" : "squat_far";
        clips.Play(clips.Has(look) ? look : "squat", squat);
        yield return new WaitForSeconds(squat);
        Squash(0.8f, 1.25f);

        stands = false;
        scales.Stand(-1, 0f);
        side = want;
        clips.Play("rise");
        SoundManager.Play(SoundId.MatriarchGust);
        float y = transform.position.y, top = y + above, x = Aim(aside);
        // The shadow is there from the moment she leaves.
        while (y < top) {
            y += riseSpeed * Time.deltaTime;
            x = Mathf.MoveTowards(x, Aim(aside), 40f * Time.deltaTime);
            Mark(x, 0.4f);
            Trail();
            transform.position = new Vector3(transform.position.x, y, 0f);
            yield return null;
        }
        Show(false);
        for (float t = 0f; t < shadow; t += Time.deltaTime) {
            // It follows him for a while, then it lies where it lies.
            bool still = t >= lies;
            if (!still) x = Mathf.MoveTowards(x, Aim(aside), 40f * Time.deltaTime);
            else if (aside != 0f && (x - player.position.x) * aside <= 0f && t - Time.deltaTime < lies) aside = 0f;
            Mark(x, still ? 1f : 0.55f);
            yield return null;
        }
        Show(true);
        // Near the rim she turns inward: her bill has to hit wicker, not air.
        float off = x - scales.Centre(side);
        Face(Mathf.Abs(off) > 2f ? (off > 0f ? -1 : 1) : player.position.x >= x ? 1 : -1);
        clips.Play("fall");
        SoundManager.Play(SoundId.MatriarchDive);
        for (float t = 0f; t < fallTime; t += Time.deltaTime) {
            float k = t / fallTime;
            transform.position = new Vector3(x, Mathf.Lerp(Floor + above, Floor, k * k), 0f);
            Trail();
            // It hangs on her, and would come down with her.
            Mark(x, 1f);
            yield return null;
        }
        marker.enabled = false;
        transform.position = new Vector3(x, Floor, 0f);
        stands = true;
        int life = Life;
        float stood = player.position.x;
        scales.Stand(side, weight);
        scales.Slam(side);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.35f, 2.6f);
        Squash(1.3f, 0.74f);
        clips.Play("stuck");
        health.Staggered = true;
        yield return Hit(landing, 0.12f);

        bool hit = Life < life, over = scales.SideOf(stood) != side, answered = turns || aside != 0f;
        // Away from it the old way after all: that is only an ordinary step.
        bool fooled = answered && !hit && (over || !turns && (stood - x) * aside < 0f);
        int clangs = counts ? Count(hit, over, answered, stood < x) : 0;
        opened = last || fooled;
        float open = !opened ? betweenDrops : over ? crossedTime : fooled ? fooledTime : steppedTime;
        // Her irons hang silent for a moment: he was the cleverer one.
        if (fooled && clips.Has("outwitted")) {
            clips.Play("outwitted", 0.4f);
            yield return new WaitForSeconds(0.4f);
            clips.Play("stuck");
            open -= 0.4f;
        }
        yield return new WaitForSeconds(open);
        health.Staggered = false;
        // In the third part one more Drop follows at once: she taps for it all the same, in the time she has.
        string taps = "count" + clangs;
        clips.Play(clangs > 0 && clips.Has(taps) ? taps : "free");
        if (clangs > 0) StartCoroutine(Tap(clangs));
        yield return new WaitForSeconds(opened ? 0.3f : 0.1f);
    }

    private int Life => player.TryGetComponent(out PlayerHealth his) ? his.CurrentHP : 0;

    // Where her shadow belongs on the pan she wants: under him, or on the side he always steps to. In the middle while he is not on it.
    private float Aim(float aside) {
        float x = player.position.x;
        if (scales.SideOf(x) != side) return scales.Centre(side);
        float left = aside > 0f ? x - Left : Right - x;
        return Inside(aside != 0f && left >= room ? x + aside : x);
    }

    // How he got away from it. Returns how often she taps her irons.
    private int Count(bool hit, bool over, bool answered, bool left) {
        // One answer, then she forgets. And who was hit has shown her nothing.
        bool fell = player.position.y < Mathf.Min(scales.Top(0), scales.Top(1)) - 3f;
        if (answered || hit) { habit = Habit.None; seen = 0; warned = false; return 0; }
        if (fell) return 0;
        Habit now = over ? Habit.Cross : left ? Habit.StepLeft : Habit.StepRight;
        seen = now == habit ? seen + 1 : 1;
        habit = now;
        // Two clangs, then an answer: one rule for the whole fight, and he has to have heard it.
        warned = seen >= 2;
        return warned ? 2 : 1;
    }

    private IEnumerator Tap(int times) {
        for (int i = 0; i < times; i++) {
            SoundManager.PlayFrom(SoundId.Clang, transform.position);
            yield return new WaitForSeconds(0.14f);
        }
    }

''' + t[b:]
edit(W, ('    private IEnumerator Pecks() {\n', '    private IEnumerator Pecks(bool ends) {\n'),
('''            scoop.gameObject.SetActive(false);
        }
        clips.Play("lift");
''', '''            scoop.gameObject.SetActive(false);
        }
        if (!ends) { yield return new WaitForSeconds(betweenDrops); yield break; }
        clips.Play("lift");
'''))
files['Assets/Editor/MindBuilder.cs'] = '''using UnityEditor;
using UnityEngine;

// The numbers of Docs/Studio/Design/02_foes.md d and 05_minds.md b, in the prefab: it keeps its own copy of every one.
public static class MindBuilder {
    [MenuItem("Ashenlum/Bosses/The Weigher: her mind")]
    public static void Weigher() {
        GameObject go = PrefabUtility.LoadPrefabContents(TownAssets.Boss);
        MireAssets.Set(go.GetComponent<Weigher>(), "squatTime", 0.5f, "crossedTime", 2.8f, "steppedTime", 0.9f, "fooledTime", 1.4f,
            "drawTime", 0.5f, "scoopRest", 0.9f, "againTime", 0.3f);
        MireAssets.Set(go.GetComponentInChildren<MireMotherHealth>(true), "maxHp", 135);
        PrefabUtility.SaveAsPrefabAsset(go, TownAssets.Boss);
        PrefabUtility.UnloadPrefabContents(go);
        Debug.Log("[MIND] the Weigher");
    }
}
'''
edit('Assets/Editor/TownAssets.cs', ('"maxHp", 125', '"maxHp", 135'))
edit('Assets/Editor/Rig.cs', ('                case "stand": yield return Stand(F(p[1])); break;\n', '                case "stand": yield return Stand(F(p[1])); break;\n                case "weigh": yield return Weigh(p[1], int.Parse(p[2]), F(p[3])); break;\n'),
('    // Seconds on one spot: what it costs, and where he ends.\n', '''    // The Weigher's mind. weigh <how> <part> <seconds>: her life is held in that part, his is filled up before every string.
    // cross: always to the other pan. left, right: always the same step. fool: crosses until she has tapped twice, then stays. foolstep: the same with a step.
    // With -gap or -rim behind it he waits on that side of his pan. The log says from where she looked which way, and where she landed.
    private static IEnumerator Weigh(string how, int part, float seconds) {
        Weigher she = Object.FindFirstObjectByType<Weigher>();
        Scales scales = Object.FindFirstObjectByType<Scales>();
        if (she == null || scales == null) { Log("no Weigher here"); yield break; }
        SpriteClips clips = she.GetComponentInChildren<SpriteClips>();
        SpriteRenderer shadow = null;
        foreach (SpriteRenderer r in she.GetComponentsInChildren<SpriteRenderer>(true)) if (r.name == "Shadow") shadow = r;
        FieldInfo hers = typeof(MireMotherHealth).GetField("hp", Any), his = typeof(PlayerHealth).GetField("hp", Any);
        int whole = (int)hers.GetValue(she.Health);
        string doing = "", mind = "", clip = "", story = "", waits = how.EndsWith("-gap") ? "gap" : how.EndsWith("-rim") ? "rim" : "";
        how = how.Split('-')[0];
        int answers = 0;
        float began = 0f, stuck = 0f, since = Time.time, away = 0f;
        int pan = 0, life = 100;
        Vector2 stood = Spot;
        bool warned = false;
        while (Time.time - since < seconds) {
            hers.SetValue(she.Health, Mathf.RoundToInt(whole * (part == 1 ? 0.9f : part == 2 ? 0.5f : 0.2f)));
            if (she.Doing != doing) {
                if (doing != "") Log($"{how} {part} {doing} {N(Time.time - began)} s, stuck {N(stuck)}, cost {life - Life.CurrentHP}, from pan {pan} x {N(stood.x)} to {scales.SideOf(Spot.x)} x {N(Spot.x)}, '{mind}' -> '{she.Mind}'{story}");
                doing = she.Doing; mind = she.Mind; warned = mind.Contains("warned"); began = Time.time; stuck = 0f; story = ""; pan = scales.SideOf(Spot.x); stood = Spot;
                his.SetValue(Life, 100); life = 100; away = 0f;
            }
            if (clips.Now != clip) {
                clip = clips.Now;
                story += $" {clip}@{N(Time.time - began)}";
                if (clip.StartsWith("squat")) { story += $"[looks {(clips.transform.localScale.x > 0f ? "right" : "left")} from {N(she.transform.position.x)}, he {N(Spot.x)}]"; if (doing == "Drop" && warned && part > 1) answers++; }
                if (clip == "stuck") story += $"[lands {N(she.transform.position.x)}]";
            }
            if (clip is "stuck" or "outwitted") stuck += Time.deltaTime;

            float want = 0f; bool jump = false;
            bool falls = shadow.enabled && doing.Contains("Drop"), still = falls && shadow.color.a > 0.9f;
            float mark = shadow.transform.position.x;
            bool mine = falls && scales.SideOf(mark) == scales.SideOf(Spot.x);
            if (how is "cross" or "fool") {
                if (mine && away == 0f && !(how == "fool" && warned)) away = scales.SideOf(Spot.x) == 0 ? 1f : -1f;
                if (away != 0f) {
                    float goal = scales.Centre(away > 0f ? 1 : 0);
                    if ((goal - Spot.x) * away <= 0f) want = 0f;
                    else { want = away; jump = Mathf.Abs(Spot.x - 152f) < 3.2f; }
                }
            } else if (still && mine) {
                float way = how == "right" ? 1f : -1f;
                if (how == "foolstep" && warned) way = 1f;
                if ((Spot.x - mark) * way < 3.3f) want = way;
            }
            if (!falls && (doing == "" || waits != "")) {
                // Back to the middle of his pan, so that there is room on both sides, or to the side asked for.
                int on = scales.SideOf(Spot.x);
                float middle = scales.Centre(on) + (waits == "" ? 0f : waits == "gap" == (on == 0) ? 4f : -4f);
                if (Mathf.Abs(middle - Spot.x) > 0.6f) want = Mathf.Sign(middle - Spot.x);
            }
            keys = new PlayerInput.Scripted { move = new Vector2(want, 0f), jump = jump };
            yield return null;
        }
        Keys("");
        hers.SetValue(she.Health, whole);
        Log($"{how} {waits} {part}: {answers} answers in {N(seconds)} s");
    }

    // Seconds on one spot: what it costs, and where he ends.
'''))
how = sys.argv[1]
for p, t in files.items():
    to = os.path.join(sys.argv[2], os.path.basename(p)) if how == 'out' else p
    crlf = os.path.exists(p) and b'\r\n' in open(p, 'rb').read()
    os.makedirs(os.path.dirname(to), exist_ok=True)
    open(to, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n') if crlf else t)
    if how == 'go' and not os.path.exists(p + '.meta'): open(p + '.meta', 'w', newline='\n').write('fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
    print(to)

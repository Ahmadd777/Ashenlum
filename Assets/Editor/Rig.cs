using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

// A test bench that plays by a list of plain orders and writes down what happened. It pushes the frames itself, because the game stands
// still in an editor nobody looks at; a frame is then always 0.02 s, so nothing here may judge how fast or smooth something feels.
//   Rig.Go("at 30 6; hp 100; hold d 1.2; shot near; fight press 5");  result in Temp/rig/log.txt, last line END
public static class Rig {
    private const string Folder = "Temp/rig";
    private const BindingFlags Any = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
    private static readonly Stack<IEnumerator> work = new();
    private static PlayerInput.Scripted keys;
    private static int last, waited;

    public static void Go(string orders) {
        Directory.CreateDirectory(Folder);
        File.WriteAllText(Folder + "/log.txt", "");
        work.Clear();
        keys = default;
        PlayerInput.Autoplay = () => keys;
        work.Push(Orders(orders));
        EditorApplication.update -= Push;
        EditorApplication.update += Push;
    }

    private static double pushed;

    private static void Push() {
        if (!EditorApplication.isPlaying) { EditorApplication.update -= Push; return; }
        // One push a frame. Every push moves the clock, but the frame only comes some pushes later, and then timers ran ahead of everything else.
        // In the background the editor ticks rarely: then a little time counts as well as the pushes, and it is asked to tick again.
        if (Time.frameCount == last && waited++ < 12 && EditorApplication.timeSinceStartup - pushed < 0.06) { EditorApplication.QueuePlayerLoopUpdate(); return; }
        pushed = EditorApplication.timeSinceStartup;
        waited = 0;
        if (Time.frameCount == last) { EditorApplication.Step(); return; }
        last = Time.frameCount;
        try {
            while (work.Count > 0) {
                if (!work.Peek().MoveNext()) { work.Pop(); continue; }
                if (work.Peek().Current is IEnumerator inner) { work.Push(inner); continue; }
                EditorApplication.Step();
                return;
            }
        } catch (Exception e) { Log("FAULT " + e); work.Clear(); }
        keys = default;
        Log("END");
        EditorApplication.update -= Push;
    }

    private static void Log(string line) => File.AppendAllText(Folder + "/log.txt", line + "\n");
    private static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
    private static string N(float f) => f.ToString("0.00", CultureInfo.InvariantCulture);
    private static GameObject Hero => GameObject.FindGameObjectWithTag("Player");
    private static PlayerHealth Life => Hero.GetComponent<PlayerHealth>();
    private static Vector2 Spot => Hero != null ? (Vector2)Hero.transform.position : Vector2.zero;
    private static void Shot(string name) => ScreenCapture.CaptureScreenshot($"{Folder}/{name}.png");

    private static IEnumerator Orders(string orders) {
        foreach (string order in orders.Split(';')) {
            string[] p = order.Trim().Split(' ', StringSplitOptions.RemoveEmptyEntries);
            if (p.Length == 0) continue;
            switch (p[0]) {
                case "new": Log(Hands.Sit()); yield return Wait(1f); break;
                case "opening": yield return Opening(p.Length > 1 ? p[1] : ""); break;
                case "ready": while (Hero == null || UIState.Busy || GameManager.Instance.IsLoading) yield return null; yield return Wait(0.5f); break;
                case "go": GameManager.Instance.GoToScene(p[1], p.Length > 2 ? p[2] : ""); yield return Wait(0.5f); break;
                case "at": Put(new Vector2(F(p[1]), F(p[2]))); yield return Wait(0.3f); break;
                case "hp": typeof(PlayerHealth).GetField("hp", Any).SetValue(Life, int.Parse(p[1])); GameManager.Instance.activeRun.currentHp = int.Parse(p[1]); yield return null; break;
                case "wait": yield return Wait(F(p[1])); break;
                case "hold": Keys(p[1]); yield return Wait(F(p[2])); Keys(""); yield return null; break;
                case "shot": yield return Wait(0.1f); Shot(p[1]); yield return Wait(0.1f); break;
                case "say": Log($"{order.Trim()[3..]}: {Where()}"); break;
                case "film": yield return Film(p[1], F(p[2]), p.Length > 3 ? p[3] : "", p.Length > 4 ? F(p[4]) : 0.1f); break;
                case "fight": yield return Fight(p[1], int.Parse(p[2]), p.Length > 3 ? F(p[3]) : 0f); break;
                case "stand": yield return Stand(F(p[1])); break;
                case "key": GameInput.PressNextFrame((KeyCode)Enum.Parse(typeof(KeyCode), p[1])); yield return Wait(0.1f); break;
                case "talk":
                    for (int line = 0; line < 20 && (DialogueManager.IsDialogueActive || line < 1); line++) {
                        yield return Wait(2.2f);
                        Log($"  {Words()}");
                        UIInput.AdvanceFrame = Time.frameCount + 1;
                        yield return Wait(0.2f);
                    }
                    break;
                case "map": Log($"map {MapSeen()}"); break;
                default: Log("no such order: " + p[0]); break;
            }
        }
    }

    private static string MapSeen() => GameManager.Instance.activeRun.ToSave() is object o ? JsonUtility.ToJson(o) : "";

    private static string Where() => $"{SceneManager.GetActiveScene().name} x {N(Spot.x)} y {N(Spot.y)} life {(Hero ? Life.CurrentHP : -1)} time {N(Time.time)} frame {Time.frameCount} scale {Time.timeScale} busy {UIState.Busy} words '{Words()}'";

    // Every word on the screen right now, prompts and lessons too.
    private static string Words() {
        var all = new List<string>();
        foreach (TMPro.TMP_Text t in Object.FindObjectsByType<TMPro.TMP_Text>(FindObjectsSortMode.None))
            if (t.isActiveAndEnabled && t.text != null && t.text.Length > 3 && (t is TMPro.TextMeshProUGUI && t.canvasRenderer != null ? t.canvasRenderer.GetInheritedAlpha() : 1f) * t.alpha > 0.2f) all.Add(t.text.Replace("\n", " "));
        return string.Join(" | ", all);
    }

    private static void Keys(string held) {
        var k = new HashSet<string>(held.Split('+'));
        keys = new PlayerInput.Scripted {
            move = new Vector2((k.Contains("d") ? 1f : 0f) - (k.Contains("a") ? 1f : 0f), (k.Contains("w") ? 1f : 0f) - (k.Contains("s") ? 1f : 0f)),
            jump = k.Contains("space"), dash = k.Contains("shift"), attack = k.Contains("hit"), use = k.Contains("e"), heal = k.Contains("f"),
        };
    }

    private static void Put(Vector2 at) {
        var b = Hero.GetComponent<Rigidbody2D>();
        b.position = at;
        Hero.transform.position = at;
        b.linearVelocity = Vector2.zero;
    }

    private static IEnumerator Wait(float seconds) { for (float t = 0f; t < seconds; t += Time.unscaledDeltaTime) yield return null; }

    // A new game with both hands on the keys: nothing may happen before the words are over.
    private static IEnumerator Opening(string held) {
        Log(Hands.Sit());
        PlayerInput.Autoplay = () => keys;
        Keys(held);
        float from = 0f, x = float.NaN;
        int n = 0;
        string said = null;
        while (Object.FindFirstObjectByType<FirstWords>() is FirstWords w && from < 60f) {
            var t = w.GetComponentInChildren<TMPro.TMP_Text>();
            if (t != null && t.text != said) { said = t.text; Log($"{N(from)} '{said}'"); n = 0; }
            if (n++ == 50) Shot("word_" + N(from));
            if (UIState.CutsceneActive && Hero != null) { if (float.IsNaN(x)) x = Spot.x; else if (Mathf.Abs(Spot.x - x) > 0.05f) { Log($"MOVED EARLY at {N(from)}"); x = Spot.x; } }
            yield return null;
            from += Time.unscaledDeltaTime;
        }
        Keys("");
        Log($"free after {N(from)} s, run clock {N((float)GameManager.Instance.activeRun.runTime)}, {Where()}");
    }

    // Pictures every gap seconds while keys are held.
    private static IEnumerator Film(string name, float seconds, string held, float gap) {
        Keys(held == "-" ? "" : held);
        int n = 0;
        float next = 0f;
        for (float t = 0f; t < seconds; t += Time.unscaledDeltaTime) {
            if (t >= next) { Shot($"{name}_{n:000}"); Log($"{name} {n} t {N(t)} {SceneManager.GetActiveScene().name} {N(Spot.x)} {N(Spot.y)} life {(Hero ? Life.CurrentHP : -1)}"); n++; next += gap; }
            yield return null;
        }
        Keys("");
    }

    // Seconds on one spot: what it costs, and where he ends.
    private static IEnumerator Stand(float seconds) {
        int before = Life.CurrentHP;
        yield return Wait(seconds);
        Log($"stood {seconds} s, cost {before - Life.CurrentHP}, {Where()}");
    }

    // The first bird, n times over. press: walks at it and strikes. answer: two blows, back at the warning, in again when the beak is stuck.
    // stay: stands at the distance and does nothing. back: goes away from that distance when it warns.
    // hop: presses and hops beside it all the time. over: jumps over it in the warning and answers from behind.
    private static IEnumerator Fight(string how, int times, float far) {
        EnemyHealth foe = null;
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (e.name.Contains("ember_kiwi_1") || e.GetComponentInParent<Transform>().root.name.Contains("ember_kiwi_1")) foe = e;
        if (foe == null) { Log("no bird"); yield break; }
        var state = foe.GetComponent<EnemyState>();
        var beak = foe.GetComponent<StuckBeak>();
        FieldInfo left = typeof(EnemyHealth).GetField("hp", Any);
        int hits = 0, warnings = 0;
        for (int i = 0; i < times; i++) {
            left.SetValue(foe, 1);
            foe.ResetToSpawn();
            typeof(PlayerHealth).GetField("hp", Any).SetValue(Life, 100);
            Keys("");
            Put(new Vector2(54f, 5.9f));
            yield return Wait(0.3f);
            int life = Life.CurrentHP, blows = 0, warned = 0, full = (int)left.GetValue(foe), was = full;
            float from = -1f, nextBlow = 0f, start = Time.time;
            bool attacking = false;
            float warns = 0f, past = 0f, hop = 0f;
            string story = "";
            while (Time.time - start < 25f && foe.gameObject.activeInHierarchy && !state.IsDead && Life.CurrentHP > 0) {
                float gap = Mathf.Abs(foe.transform.position.x - Spot.x), dir = Mathf.Sign(foe.transform.position.x - Spot.x);
                bool warn = state.IsAttacking && !beak.Stuck;
                if (state.IsAttacking && !attacking) { warned++; if (from < 0f) from = Time.time; story += $" warn@{N(Time.time - from)}({N(gap)} at {N(foe.transform.position.x)})"; }
                if (!state.IsAttacking && attacking && (how == "stay" || how == "back")) break;
                attacking = state.IsAttacking;
                int now = (int)left.GetValue(foe);
                if (now != was) { story += $" -{was - now}@{N(Time.time - (from < 0f ? Time.time : from))}"; was = now; }
                if (Life.CurrentHP != life) { story += $" HURT{life - Life.CurrentHP}@{N(Time.time - from)}"; hits++; life = Life.CurrentHP; }

                warns = warn ? warns + Time.deltaTime : 0f;
                float want = 0f;
                if (how == "over" && warns > 0.1f && past == 0f && gap < 4.5f) { past = dir; hop = 0.3f; }
                if (how == "over" && !state.IsAttacking) past = 0f;
                if (how == "hop" && hop <= -0.55f) hop = 0.25f;
                hop -= Time.deltaTime;
                if (past != 0f) want = (Spot.x - foe.transform.position.x) * past < 1.8f ? past : 0f;
                else if (how == "hop") want = gap > 1.4f ? dir : 0f;
                else if (how == "over") want = gap > (beak.Stuck ? 1.6f : 3f) ? dir : 0f;
                else if (how == "stay") want = attacking || gap < far ? 0f : dir;
                else if (how == "back") want = warn ? (gap < 6.5f ? -dir : 0f) : gap > far ? dir : 0f;
                else if (how == "press") want = gap > 1.6f ? dir : 0f;
                else want = warn ? (gap < 5.5f ? -dir : 0f) : gap > 1.6f ? dir : 0f;
                keys = new PlayerInput.Scripted { move = new Vector2(want, 0f), jump = hop > 0f && how is "hop" or "over" };
                // He strikes only what he looks at, as fast as a hand does.
                if ((how is "press" or "hop" || (how == "answer" && !warn) || (how == "over" && beak.Stuck)) && gap < 2.4f && Time.time >= nextBlow) { keys.attack = true; keys.move.x = dir; nextBlow = Time.time + 0.3f; blows++; }
                yield return null;
            }
            warnings += warned;
            Log($"{how} {far} #{i}: {(state.IsDead || !foe.gameObject.activeInHierarchy ? "won" : Life.CurrentHP <= 0 ? "DEAD" : "over")} {N(Time.time - (from < 0f ? start : from))} s after the first warning, cost {100 - Life.CurrentHP}, presses {blows}, its life {full}:{story}");
            Keys("");
            yield return Wait(0.4f);
        }
        Log($"{how} {far}: hurt {hits} times in {warnings} warnings");
    }
}

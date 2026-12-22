using System.Collections.Generic;
using System.Globalization;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Walks the player through a route with scripted key presses and reports what went wrong, so a
// level can be proved passable without a person playing it. Uses save slot 3 only.
// A route is "x,floor,mode,extra; ...":
//   at    start here (teleport)          walk  just walk (or fall)
//   jump  jump when the goal is higher   feed  stand here and feed the lamp
//   over  stand at x = extra, go up (jump or spore cap), then steer over to x
//   n     jump when passing x = n; extra = seconds until a dash (0 = none)
public static class Playtest {
    public static string Report = "";
    private static bool begun;

    public static void Begin() {
        EditorSceneManager.OpenScene("Assets/Scenes/MainMenu.unity");
        begun = false;
        EditorApplication.isPlaying = true;
    }

    // Pictures of the game as the player sees it, one per spot, into Temp/shots.
    public static void Shoot(string spots) {
        System.IO.Directory.CreateDirectory("Temp/shots");
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        string[] list = spots.Split(';');
        int i = 0; float next = Time.time;
        bool placed = false;
        void Tick() {
            if (!EditorApplication.isPlaying || i >= list.Length) { EditorApplication.update -= Tick; return; }
            if (Time.time < next) return;
            string[] p = list[i].Trim().Split(',');
            if (!placed) { body.position = new Vector2(float.Parse(p[1], CultureInfo.InvariantCulture), float.Parse(p[2], CultureInfo.InvariantCulture) + 1.3f); body.linearVelocity = Vector2.zero; placed = true; next = Time.time + 2f; return; }
            ScreenCapture.CaptureScreenshot($"Temp/shots/{p[0]}.png");
            placed = false; i++; next = Time.time + 0.3f;
        }
        EditorApplication.update += Tick;
    }

    // Call again until it says ready: each call does the next step.
    public static string Enter(string scene, string entrance) {
        if (!EditorApplication.isPlaying) return "not playing yet";
        Application.runInBackground = true;
        if (!begun) { begun = true; GameManager.Instance.LoadProfile(2); return "loading slot 3"; }
        if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != scene) { GameManager.Instance.GoToScene(scene, entrance); return "going to " + scene; }
        return "ready";
    }

    public static void Forget(params string[] events) {
        foreach (string e in events) GameManager.Instance.activeRun.seenEvents.Remove(e);
    }

    public static void Walk(string route, bool enemies = false) {
        GameRunProfile run = GameManager.Instance.activeRun;
        run.isDashUnlocked = true;
        run.isDoubleJumpUnlocked = run.isWallJumpUnlocked = false;
        if (!enemies) foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) e.gameObject.SetActive(false);

        var goals = new List<(float x, float y, string mode, float at, float extra)>();
        float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        foreach (string part in route.Split(';')) {
            string[] p = part.Trim().Split(',');
            if (p.Length < 3) continue;
            bool number = float.TryParse(p[2], NumberStyles.Float, CultureInfo.InvariantCulture, out float at);
            goals.Add((F(p[0]), F(p[1]), number ? "pass" : p[2].Trim(), at, p.Length > 3 ? F(p[3]) : 0f));
        }

        GameObject player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var move = player.GetComponent<PlayerMovement>();
        var health = player.GetComponent<PlayerHealth>();
        int g = 0, stuck = 0, lost = 0, last = health.CurrentHP;
        float started = Time.time, jumpUntil = 0f, dashAt = -1f, peak = -999f;
        bool used = false, done = false;
        string log = "";
        Report = "running";

        void Next() { g++; started = Time.time; jumpUntil = 0f; dashAt = -1f; used = false; peak = -999f; }

        PlayerInput.Autoplay = () => {
            var s = new PlayerInput.Scripted();
            // Twice as fast; the physics step stays the same, so the jumps do too.
            if (Time.timeScale == 1f) Time.timeScale = done ? 1f : 2f;
            if (done || player == null) return s;
            if (health.CurrentHP < last) lost += last - health.CurrentHP;
            if (health.CurrentHP < 50) health.Heal(100);
            last = health.CurrentHP;
            if (g >= goals.Count) {
                done = true;
                Time.timeScale = 1f;
                Report = $"stuck={stuck} health lost={lost} {log}";
                Debug.Log("[WALK] " + Report);
                return s;
            }

            var goal = goals[g];
            if (goal.mode == "at") { body.position = new Vector2(goal.x, goal.y + 1.3f); body.linearVelocity = Vector2.zero; Next(); return s; }

            float x = body.position.x, feet = body.position.y - 1.19f;
            peak = Mathf.Max(peak, feet);
            bool ground = move.LastOnGroundTime > 0.1f;
            bool there = ground && Mathf.Abs(x - goal.x) < 1.4f && Mathf.Abs(feet - goal.y) < 0.6f;
            if (there && goal.mode == "feed")
                foreach (HungryLamp l in Object.FindObjectsByType<HungryLamp>(FindObjectsSortMode.None))
                    if (Mathf.Abs(l.transform.position.x - goal.x) < 2f && Mathf.Abs(l.transform.position.y - goal.y) < 2f) l.SendMessage("Interact");
            if (there) { Next(); return s; }
            if (Time.time - started > 9f) {
                stuck++;
                log += $"| {g}: ({goal.x},{goal.y}) stopped at ({x:0.0},{feet:0.0}) peak {peak:0.0} ";
                body.position = new Vector2(goal.x, goal.y + 1.3f);
                body.linearVelocity = Vector2.zero;
                Next();
                return s;
            }

            bool risen = feet > goal.y - 0.2f;
            float tx = goal.mode == "over" && !risen ? goal.extra : goal.x, dir = Mathf.Sign(tx - x);
            s.move = new Vector2(Mathf.Abs(tx - x) < 0.2f ? 0f : dir, 0f);
            bool want = goal.mode == "jump" ? goal.y > feet + 0.5f
                : goal.mode == "over" ? !risen && Mathf.Abs(x - tx) < 0.5f
                : goal.mode == "pass" && !used && (dir > 0f ? x >= goal.at && x < goal.at + 1.5f : x <= goal.at && x > goal.at - 1.5f);
            if (ground && want && Time.time > jumpUntil + 0.1f) {
                jumpUntil = Time.time + 0.7f;
                used = true;
                if (goal.mode == "pass" && goal.extra > 0f) dashAt = Time.time + goal.extra;
            }
            s.jump = Time.time < jumpUntil;
            s.dash = dashAt > 0f && Time.time > dashAt && Time.time < dashAt + 0.2f;
            return s;
        };
    }
}

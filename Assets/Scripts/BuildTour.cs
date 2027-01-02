#if DEVELOPMENT_BUILD
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

// The built game checks itself: "Ashenlum.exe -tour" goes through every scene, writes the frame time and
// the errors of each to Player.log, keeps a picture of it, and quits. Only in development builds. It
// never loads a slot, and a run without a slot is never saved.
// "Ashenlum.exe -throat" falls from the abbey into the hanging town three times and writes down how long the picture stood still.
// "Ashenlum.exe -first" presses New Game like a player and finds its way from the first word to the market of the hanging town. It writes
// into a free slot: put the saves aside before it (Tools/watch/saves.sh). With "-cold" too it never wakes the bird, with "-sixty" it draws 60 pictures a second.
// "Ashenlum.exe -walk" does the same for the lit way between the hanging town and the glass house, three times there and back.
public class BuildTour : MonoBehaviour {
    private int errors;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (!Asked("-tour") && !Asked("-throat") && !Asked("-walk") && !Asked("-first")) return;
        DontDestroyOnLoad(new GameObject("Build tour", typeof(BuildTour)));
    }

    private static bool Asked(string what) => System.Array.IndexOf(System.Environment.GetCommandLineArgs(), what) >= 0;

    private void OnEnable() => Application.logMessageReceived += Count;
    private void OnDisable() => Application.logMessageReceived -= Count;

    private void Count(string text, string stack, LogType type) {
        if (type != LogType.Log && type != LogType.Warning) errors++;
    }

    private IEnumerator Start() {
        Application.runInBackground = true;
        QualitySettings.vSyncCount = 0;
        Application.targetFrameRate = -1;
        string folder = System.IO.Path.Combine(Application.persistentDataPath, "Tour");
        System.IO.Directory.CreateDirectory(folder);
        yield return new WaitForSecondsRealtime(2f);

        if (Asked("-first")) { yield return First(); Application.Quit(); yield break; }
        GameManager.Instance.activeRun = new GameRunProfile { freshRun = true };
        if (Asked("-throat")) { yield return Fall(); Application.Quit(); yield break; }
        if (Asked("-walk")) { yield return Walk(); Application.Quit(); yield break; }
        for (int i = 1; i < SceneManager.sceneCountInBuildSettings; i++) {
            string scene = System.IO.Path.GetFileNameWithoutExtension(SceneUtility.GetScenePathByBuildIndex(i));
            errors = 0;
            float asked = Time.realtimeSinceStartup;
            GameManager.Instance.GoToScene(scene, "");
            while (SceneManager.GetActiveScene().name != scene && Time.realtimeSinceStartup - asked < 20f) yield return null;
            float load = Time.realtimeSinceStartup - asked;
            yield return new WaitForSecondsRealtime(3f);

            int frames = 0;
            float worst = 0f, began = Time.realtimeSinceStartup;
            while (Time.realtimeSinceStartup - began < 2.5f) {
                yield return null;
                frames++;
                worst = Mathf.Max(worst, Time.unscaledDeltaTime);
            }
            float mean = (Time.realtimeSinceStartup - began) / frames;
            ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(folder, scene + ".png"));
            Debug.Log($"[TOUR] {scene}: here {SceneManager.GetActiveScene().name == scene}, player {GameObject.FindGameObjectWithTag("Player") != null}, load {load:0.0} s, frame {mean * 1000f:0.0} ms, worst {worst * 1000f:0} ms, errors {errors}");
            yield return new WaitForSecondsRealtime(0.5f);
        }
        Debug.Log("[TOUR] done");
        Application.Quit();
    }

    // No clever player: to the right, striking, over whatever stops it. Enough to show that the way from the menu to the town is open.
    private IEnumerator First() {
        string Here() {
            GameObject h = GameObject.FindGameObjectWithTag("Player");
            return $"{SceneManager.GetActiveScene().name} {(h != null ? h.transform.position.x : 0f):0.0} {(h != null ? h.transform.position.y : 0f):0.0}, speed {(h != null ? h.GetComponent<Rigidbody2D>().linearVelocity : Vector2.zero)}, pull {(h != null ? h.GetComponent<Rigidbody2D>().gravityScale : 0f):0.0}, life {(h != null ? h.GetComponent<PlayerHealth>().CurrentHP : 0)}, clock {Time.timeScale}, busy {UIState.Busy}, frame {Time.frameCount}, slot {GameManager.Instance.CurrentProfileId}, errors {errors}";
        }
        if (Asked("-sixty")) Application.targetFrameRate = 60;
        Debug.Log($"[FIRST] menu: {Here()}");
        bool began = GameManager.Instance.StartNewGame();
        Debug.Log($"[FIRST] new game: {began}");
        if (!began) yield break;
        float start = Time.realtimeSinceStartup, still = 0f, told = 0f, free = -1f, holds = 0f, next = 0f, top = -999f;
        bool jump = false, strike = false, use = false;
        float way = 0f;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = new Vector2(way, 0f), jump = jump, attack = strike, use = use };
        while (Time.realtimeSinceStartup - start < (Asked("-cold") ? 90f : 200f)) {
            yield return null;
            float now = Time.realtimeSinceStartup - start;
            if (now - told > 5f) { told = now; Debug.Log($"[FIRST] {now:0} s: {Here()}, highest {top:0.0}"); top = -999f; }
            if (DialogueManager.IsDialogueActive) { way = 0f; if (Time.frameCount % 40 == 0) UIInput.AdvanceFrame = Time.frameCount + 1; continue; }
            GameObject h = GameObject.FindGameObjectWithTag("Player");
            if (h == null || UIState.Busy || GameManager.Instance.IsLoading) { way = 0f; continue; }
            if (free < 0f) { free = now; Debug.Log($"[FIRST] may move after {now:0.0} s: {Here()}"); }
            string place = SceneManager.GetActiveScene().name;
            float x = h.transform.position.x;
            top = Mathf.Max(top, h.transform.position.y);
            if (place == "Town" && x > 62f) { Debug.Log($"[FIRST] the market after {now:0} s: {Here()}"); break; }
            bool abbey = place == "Emberfall", bird = abbey && x > 146f && x < (now > 60f ? 153.5f : 149f);
            way = 1f;
            strike = Time.time % 0.5f < 0.1f;
            // The sleeping bird is pressed for, the thorns are jumped.
            use = bird && !Asked("-cold") && Time.time % 0.6f < 0.1f;
            if (bird && Time.time % 6f < 3f) way = 0f;
            still = Mathf.Abs(h.GetComponent<Rigidbody2D>().linearVelocity.x) < 1f ? still + Time.deltaTime : 0f;
            // Once pressed it stays pressed, or he drops back as soon as he clears the edge.
            if (now > next && (still > 0.25f || abbey && x > 104f && x < 106f)) { holds = now + 0.5f; next = now + 1.1f; }
            jump = now < holds;
        }
        way = 0f;
        PlayerInput.Autoplay = null;
        yield return new WaitForSecondsRealtime(3f);
        Debug.Log($"[FIRST] done: {Here()}");
    }

    // With the picture tied to the screen, as a player has it.
    // Every way down: where it begins, where he is dropped, where he has to land.
    private static readonly (string from, string to, float x, float y)[] Down = {
        ("Emberfall", "Town", 180f, -10f), ("Emberfall", "Town", 180f, -10f), ("Emberfall", "Town", 180f, -10f),
        ("Sky", "Glass", -29f, 44f), ("Sky", "Glass", -29f, 44f), ("Sky", "Glass", -29f, 44f) };

    private IEnumerator Fall() {
        QualitySettings.vSyncCount = 1;
        foreach (var (from, to, x, y) in Down) {
            GameManager.Instance.GoToScene(from, "");
            while (SceneManager.GetActiveScene().name != from) yield return null;
            yield return new WaitForSecondsRealtime(4f);
            var hero = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
            hero.position = new Vector2(x, y);
            hero.linearVelocity = Vector2.zero;

            var told = new System.Text.StringBuilder();
            float began = Time.realtimeSinceStartup, crossed = -1f, still = 0f, worstBefore = 0f, worstAfter = 0f;
            while (Time.realtimeSinceStartup - began < 12f && (crossed < 0f || Time.realtimeSinceStartup - crossed < 2f)) {
                yield return null;
                float took = Time.unscaledDeltaTime * 1000f;
                bool there = SceneManager.GetActiveScene().name == to;
                if (there && crossed < 0f) crossed = Time.realtimeSinceStartup;
                if (took > 25f) { still += took; told.Append($" {(there ? to : from)} {took:0}"); }
                if (there) worstAfter = Mathf.Max(worstAfter, took); else worstBefore = Mathf.Max(worstBefore, took);
            }
            Debug.Log($"[THROAT] {from} to {to}: arrived {crossed > 0f}, long frames{told} ms, together {still:0} ms, worst before {worstBefore:0}, after {worstAfter:0}, errors {errors}");
        }
        Debug.Log("[THROAT] done");
    }

    // Every way from one place to the next that is walked: where he starts, which way he goes, and how far apart the two numbers of its middle are.
    private static readonly (string from, string door, string to, float way, float apart, Vector2 at)[] Sideways = {
        ("Town", "Town_1", "Glass", 1f, 192f, default), ("Street", "Mire_1", "Glass", 1f, 198f, default), ("Engine", "Cinder_1", "Street", 1f, 261.75f, default), ("Sky", "Spires_1", "Engine", -1f, -232f, default), ("Sky", "Spires_2", "Book", -1f, 250f, new Vector2(37f, 77f)),
        ("Glass", "Right_5", "MirrorLake", 1f, 316f, default), ("Street", "Mire_4", "MirrorLake", 1f, 330f, default), ("Book", "Archive_2", "MirrorLake", -1f, 260f, default) };

    private IEnumerator Walk() {
        QualitySettings.vSyncCount = 1;
        float way = 0f;
        int kind = 0;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = new Vector2(way, 0f), jump = way != 0f && kind == 1 && Time.time % 0.9f < 0.35f, dash = way != 0f && kind == 2 && Time.time % 0.8f < 0.1f };
        foreach (var p in Sideways) {
        GameManager.Instance.GoToScene(p.from, p.door);
        while (SceneManager.GetActiveScene().name != p.from) yield return null;
        yield return new WaitForSecondsRealtime(4f);
        // Where the way begins behind a jump he is put down after it.
        if (p.at != default) { GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>().position = p.at; yield return new WaitForSecondsRealtime(1f); }
        for (int trip = 1; trip <= 6; trip++) {
            bool there = trip % 2 == 1;
            string to = there ? p.to : p.from;
            way = there ? p.way : -p.way;
            var told = new System.Text.StringBuilder();
            kind = (trip - 1) / 2;
            var steps = new System.Collections.Generic.List<string>();
            float last = float.NaN;
            int after = -1;
            float began = Time.realtimeSinceStartup, crossed = -1f, still = 0f, worst = 0f, slowest = 99f;
            Rigidbody2D hero = null;
            while (Time.realtimeSinceStartup - began < 12f && (crossed < 0f || Time.realtimeSinceStartup - crossed < 1.1f)) {
                yield return null;
                float took = Time.unscaledDeltaTime * 1000f, at = Time.realtimeSinceStartup - began;
                if (crossed < 0f && SceneManager.GetActiveScene().name == to) crossed = Time.realtimeSinceStartup;
                if (hero == null) { GameObject h = GameObject.FindGameObjectWithTag("Player"); if (h != null) hero = h.GetComponent<Rigidbody2D>(); }
                if (hero != null && at > 0.6f) slowest = Mathf.Min(slowest, Mathf.Abs(hero.linearVelocity.x));
                if (took > 25f) { still += took; told.Append($" {(crossed > 0f ? "after" : "before")} {took:0} at {(hero != null ? hero.position.x : 0f):0}"); }
                worst = Mathf.Max(worst, took);
                // Every frame around the change: how far he came and how fast he was. The same middle has another number in each of the two places.
                if (hero == null) continue;
                float x = hero.transform.position.x, moved = x - last;
                last = x;
                if (crossed > 0f) after++;
                steps.Add($"{(after == 0 ? "| " : "")}{(moved - p.apart * Mathf.Round(moved / p.apart)):0.00}/{hero.linearVelocity.x:0}");
                if (after < 0 && steps.Count > 8) steps.RemoveAt(0);
                if (after > 12) steps.RemoveAt(steps.Count - 1);
            }
            way = 0f;
            Debug.Log($"[WALK] {(kind == 0 ? "running" : kind == 1 ? "jumping" : "dashing")}, step/speed: {string.Join(" ", steps)}");
            Debug.Log($"[WALK] trip {trip} to {to}: arrived {crossed > 0f}, long frames{told} ms, together {still:0} ms, worst {worst:0}, slowest he ran {slowest:0.0}, errors {errors}");
            yield return new WaitForSecondsRealtime(1.5f);
        }
        }
        PlayerInput.Autoplay = null;
        Debug.Log("[WALK] done");
    }
}
#endif

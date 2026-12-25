#if DEVELOPMENT_BUILD
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

// The built game checks itself: "Ashenlum.exe -tour" goes through every scene, writes the frame time and
// the errors of each to Player.log, keeps a picture of it, and quits. Only in development builds. It
// never loads a slot, and a run without a slot is never saved.
// "Ashenlum.exe -throat" falls from the abbey into the hanging town three times and writes down how long the picture stood still.
public class BuildTour : MonoBehaviour {
    private int errors;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (!Asked("-tour") && !Asked("-throat")) return;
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

        GameManager.Instance.activeRun = new GameRunProfile { freshRun = true };
        if (Asked("-throat")) { yield return Fall(); Application.Quit(); yield break; }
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

    // With the picture tied to the screen, as a player has it.
    private IEnumerator Fall() {
        QualitySettings.vSyncCount = 1;
        for (int round = 1; round <= 3; round++) {
            GameManager.Instance.GoToScene("Emberfall", "");
            while (SceneManager.GetActiveScene().name != "Emberfall") yield return null;
            yield return new WaitForSecondsRealtime(4f);
            var hero = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
            hero.position = new Vector2(180f, -10f);
            hero.linearVelocity = Vector2.zero;

            var told = new System.Text.StringBuilder();
            float began = Time.realtimeSinceStartup, crossed = -1f, still = 0f, worstBefore = 0f, worstAfter = 0f;
            while (Time.realtimeSinceStartup - began < 12f && (crossed < 0f || Time.realtimeSinceStartup - crossed < 2f)) {
                yield return null;
                float took = Time.unscaledDeltaTime * 1000f;
                bool there = SceneManager.GetActiveScene().name == "Town";
                if (there && crossed < 0f) crossed = Time.realtimeSinceStartup;
                if (took > 25f) { still += took; told.Append($" {(there ? "town" : "abbey")} {took:0}"); }
                if (there) worstAfter = Mathf.Max(worstAfter, took); else worstBefore = Mathf.Max(worstBefore, took);
            }
            Debug.Log($"[THROAT] round {round}: arrived {crossed > 0f}, long frames{told} ms, together {still:0} ms, worst before {worstBefore:0}, after {worstAfter:0}, errors {errors}");
        }
        Debug.Log("[THROAT] done");
    }
}
#endif

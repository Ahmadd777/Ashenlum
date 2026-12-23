#if DEVELOPMENT_BUILD
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

// The built game checks itself: "Ashenlum.exe -tour" goes through every scene, writes the frame time and
// the errors of each to Player.log, keeps a picture of it, and quits. Only in development builds. It
// never loads a slot, and a run without a slot is never saved.
public class BuildTour : MonoBehaviour {
    private int errors;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-tour") < 0) return;
        DontDestroyOnLoad(new GameObject("Build tour", typeof(BuildTour)));
    }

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
}
#endif

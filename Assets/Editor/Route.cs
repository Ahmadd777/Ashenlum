using System.Collections;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor.Media;
using UnityEngine;
using UnityEngine.SceneManagement;

// Plays a way through the game from a few lines of text and films it. In play mode (Playtest.Begin first): Route.Play("Temp/route.txt").
//   slot 2 | scene Town | scene Right Right_2 (by that entrance) | put 16 60 | wait 1.5 | film Temp/a.mp4 | stills Temp/a | watch Temp/a.txt | cut (ends film, stills and watch)
//   run 34 | leap 66 | hop 0.4 | hold 1 0.5 | strike 3 | land | cross Town
// What happened stands in <route>.log, a line for every step, and DONE at the end.
public static class Route {
    private const int Wide = 1280, High = 720, Rate = 30, StillEvery = 8;

    private static float way;
    private static bool jump, strike, watching;
    private static Rigidbody2D hero;
    private static PlayerMovement movement;
    private static PlayerHealth health;
    private static Camera eye;
    private static MediaEncoder film;
    private static string stills, log;
    private static int frame;
    private static StringBuilder notes;

    public static void Play(string file) {
        log = file + ".log";
        File.WriteAllText(log, "");
        way = 0f;
        jump = strike = watching = false;
        GameManager.Instance.StartCoroutine(Run(File.ReadAllLines(file)));
    }

    private static bool Find() {
        if (hero != null && eye != null) return true;
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        eye = Object.FindFirstObjectByType<Camera>();
        if (p == null || eye == null) return false;
        hero = p.GetComponent<Rigidbody2D>();
        movement = p.GetComponent<PlayerMovement>();
        health = p.GetComponent<PlayerHealth>();
        return true;
    }

    private static float Number(string s) => float.Parse(s, CultureInfo.InvariantCulture);

    private static void Note(string what) {
        if (!Find()) { File.AppendAllText(log, what + " (no hero)\n"); return; }
        Vector2 on = hero.position - (Vector2)eye.transform.position;
        File.AppendAllText(log, $"{what}: {hero.position.x:0.0},{hero.position.y:0.0} speed {hero.linearVelocity.x:0},{hero.linearVelocity.y:0} {(movement.LastOnGroundTime > 0f ? "stands" : "air")} hp {health.CurrentHP} screen {on.x:0.0},{on.y:0.0} still {frame / StillEvery}\n");
    }

    private static IEnumerator Run(string[] lines) {
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = new Vector2(way, 0f), jump = jump, attack = strike };
        foreach (string line in lines) {
            string[] w = line.Split(' ');
            switch (w[0]) {
                case "slot": GameManager.Instance.LoadProfile(int.Parse(w[1])); yield return new WaitForSecondsRealtime(5f); break;
                case "scene": hero = null; GameManager.Instance.GoToScene(w[1], w.Length > 2 ? w[2] : ""); yield return new WaitForSecondsRealtime(5f); Find(); break;
                case "put": Find(); hero.position = new Vector2(Number(w[1]), Number(w[2])); hero.linearVelocity = Vector2.zero; break;
                case "wait": yield return new WaitForSeconds(Number(w[1])); break;
                case "film":
                    film = new MediaEncoder(w[1], new VideoTrackAttributes { frameRate = new MediaRational(Rate), width = Wide, height = High, includeAlpha = false, bitRateMode = UnityEditor.VideoBitrateMode.High });
                    Begin();
                    break;
                case "stills": stills = w[1]; Directory.CreateDirectory(stills); Begin(); break;
                case "watch": watching = true; notes = new StringBuilder(); GameManager.Instance.StartCoroutine(Watch(w[1])); break;
                case "cut": End(); break;
                case "run": yield return To(Number(w[1])); break;
                case "leap": way = Mathf.Sign(Number(w[1]) - hero.position.x); jump = true; yield return To(Number(w[1])); jump = false; yield return Land(); break;
                case "hop": jump = true; yield return new WaitForSeconds(Number(w[1])); jump = false; break;
                case "hold": way = Number(w[1]); yield return new WaitForSeconds(Number(w[2])); way = 0f; break;
                case "strike": for (int i = 0; i < int.Parse(w[1]); i++) { strike = true; yield return null; yield return null; strike = false; yield return new WaitForSeconds(0.42f); } break;
                case "land": yield return Land(); break;
                case "cross": while (SceneManager.GetActiveScene().name != w[1]) yield return null; hero = null; yield return null; break;
                default: continue;
            }
            Note(line);
        }
        End();
        PlayerInput.Autoplay = null;
        File.AppendAllText(log, "DONE\n");
    }

    private static IEnumerator To(float x) {
        Find();
        float side = Mathf.Sign(x - hero.position.x), last = hero.position.x, stuck = 0f;
        way = side;
        while (hero != null && (x - hero.position.x) * side > 0f && stuck < 0.6f) {
            yield return null;
            if (hero == null) break;
            stuck = Mathf.Abs(hero.position.x - last) < 0.01f ? stuck + Time.deltaTime : 0f;
            last = hero.position.x;
        }
        way = 0f;
        if (stuck >= 0.6f) Note("STUCK");
    }

    private static IEnumerator Land() {
        for (float t = 0f; t < 9f && (!Find() || movement.LastOnGroundTime <= 0f); t += Time.deltaTime) yield return null;
    }

    private static void Begin() {
        if (Time.captureFramerate == Rate) return;
        frame = 0;
        Time.captureFramerate = Rate;
        GameManager.Instance.StartCoroutine(Shoot());
    }

    private static void End() {
        Time.captureFramerate = 0;
        watching = false;
        stills = null;
        film?.Dispose();
        film = null;
    }

    private static IEnumerator Shoot() {
        var small = new Texture2D(Wide, High, TextureFormat.RGBA32, false);
        var to = new Color32[Wide * High];
        while (Time.captureFramerate == Rate) {
            yield return new WaitForEndOfFrame();
            if (Time.captureFramerate != Rate) break;
            bool still = stills != null && frame % StillEvery == 0;
            if (film != null || still) {
                Texture2D t = ScreenCapture.CaptureScreenshotAsTexture();
                Color32[] from = t.GetPixels32();
                for (int y = 0; y < High; y++) {
                    int row = y * t.height / High * t.width;
                    for (int x = 0; x < Wide; x++) to[y * Wide + x] = from[row + x * t.width / Wide];
                }
                Object.Destroy(t);
                small.SetPixels32(to);
                small.Apply();
                film?.AddFrame(small);
                if (still) File.WriteAllBytes($"{stills}/{frame / StillEvery:000}.png", small.EncodeToPNG());
            }
            frame++;
        }
        Object.Destroy(small);
    }

    // Real time, frame by frame: does the picture jump, does it stand still?
    private static IEnumerator Watch(string file) {
        float last = Time.realtimeSinceStartup;
        while (watching) {
            yield return new WaitForEndOfFrame();
            if (!Find()) continue;
            float now = Time.realtimeSinceStartup;
            Vector2 on = (Vector2)(hero.transform.position - eye.transform.position);
            notes.AppendLine($"{SceneManager.GetActiveScene().name} {(now - last) * 1000f:0} ms at {hero.transform.position.x:0.00},{hero.transform.position.y:0.00} speed {hero.linearVelocity.y:0.0} screen {on.x:0.00},{on.y:0.00}");
            last = now;
        }
        File.WriteAllText(file, notes.ToString());
    }
}

using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEngine;
using UnityEngine.EventSystems;

// A pair of hands for a test player who has never seen the game. He names real keys, they are pressed for
// that long, the game stops, and he gets one picture: three moments on the way and how it ended.
// He is told nothing else, so what he does not understand is what a new player does not understand.
//   Hands.Sit()                                    a new game, by the real New Game path
//   Hands.Do("d 0.8, d+space 0.4, mouse1, wait 1") then read Temp/hands/001.png, 002.png ...
// Time stands still while he thinks, so this tests understanding, not how hard a fight is.
public static class Hands {
    private const string Folder = "Temp/hands";
    private const int Wide = 1280, High = 720, SmallWide = 426, SmallHigh = 240;

    private static readonly HashSet<string> known = new() { "a", "d", "w", "s", "space", "shift", "mouse1", "f", "e", "m", "tab", "esc", "wait" };
    private static int step;
    private static bool moving;

    public static string Sit() {
        if (!EditorApplication.isPlaying) return "start play mode first";
        // Any slot can be Ahmad's own game. Tools/watch/saves.sh keep has to come first.
        string kept = Path.Combine(Application.persistentDataPath, "..", "Ashenlum-kept", "save_slot.json");
        if (!File.Exists(kept)) return "his saves are not kept: run Tools/watch/saves.sh keep";

        if (Directory.Exists(Folder)) Directory.Delete(Folder, true);
        Directory.CreateDirectory(Folder);
        step = 0;
        moving = false;
        Application.runInBackground = true;
        GameManager.Instance.DeleteProfile(2);
        return GameManager.Instance.StartNewGame() ? "sitting" : "no free slot";
    }

    public static string Do(string keys) {
        if (!EditorApplication.isPlaying) return "not playing";
        if (moving) return "still moving";

        var plan = new List<(HashSet<string> keys, float time)>();
        foreach (string part in keys.Split(',')) {
            string[] p = part.Trim().Split(' ');
            var held = new HashSet<string>(p[0].ToLowerInvariant().Split('+'));
            foreach (string k in held) if (!known.Contains(k) && !k.StartsWith("click:")) return $"these hands cannot press '{k}' yet";
            plan.Add((held, p.Length > 1 ? Mathf.Clamp(float.Parse(p[1], CultureInfo.InvariantCulture), 0.05f, 6f) : 0.15f));
        }

        moving = true;
        EditorApplication.isPaused = false;
        GameManager.Instance.StartCoroutine(Move(plan));
        return $"{Folder}/{step + 1:000}.png";
    }

    private static IEnumerator Move(List<(HashSet<string> keys, float time)> plan) {
        float total = 0f;
        foreach (var p in plan) total += p.time;

        var now = new HashSet<string>();
        PlayerInput.Autoplay = () => new PlayerInput.Scripted {
            move = new Vector2((now.Contains("d") ? 1f : 0f) - (now.Contains("a") ? 1f : 0f), (now.Contains("w") ? 1f : 0f) - (now.Contains("s") ? 1f : 0f)),
            jump = now.Contains("space"), dash = now.Contains("shift"), attack = now.Contains("mouse1"), heal = now.Contains("f"),
        };

        var sheet = new Texture2D(Wide, High + SmallHigh, TextureFormat.RGB24, false);
        sheet.SetPixels32(new Color32[Wide * (High + SmallHigh)]);
        // Counted by hand: after a pause the clock jumps by as long as he was thinking, and the press would be over at once.
        float gone = 0f;
        int small = 0;

        foreach (var (keys, time) in plan) {
            now = keys;
            if (keys.Contains("e")) Use();
            if (keys.Contains("m")) GameInput.PressNextFrame(KeyCode.M);
            if (keys.Contains("tab")) GameInput.PressNextFrame(KeyCode.Tab);
            if (keys.Contains("esc")) GameInput.PressNextFrame(KeyCode.Escape);
            foreach (string k in keys) if (k.StartsWith("click:")) Click(k);
            for (float until = gone + time; gone < until;) {
                yield return new WaitForEndOfFrame();
                gone += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
                if (small < 3 && gone >= total * (small + 0.5f) / 3.5f) Paste(sheet, small++ * (SmallWide + 1), High, SmallWide, SmallHigh);
            }
        }

        now = new HashSet<string>();
        yield return null;
        yield return new WaitForEndOfFrame();
        Paste(sheet, 0, 0, Wide, High);
        step++;
        File.WriteAllBytes($"{Folder}/{step:000}.png", sheet.EncodeToPNG());
        Object.Destroy(sheet);
        moving = false;
        EditorApplication.isPaused = true;
    }

    // "click:640:700" is a spot on the picture he was given, small pictures included.
    private static void Click(string spot) {
        string[] p = spot.Split(':');
        var pointer = new PointerEventData(EventSystem.current) {
            position = new Vector2(float.Parse(p[1], CultureInfo.InvariantCulture) / Wide * Screen.width, (1f - (float.Parse(p[2], CultureInfo.InvariantCulture) - SmallHigh) / High) * Screen.height)
        };
        var hit = new List<RaycastResult>();
        EventSystem.current.RaycastAll(pointer, hit);
        if (hit.Count > 0) ExecuteEvents.ExecuteHierarchy(hit[0].gameObject, pointer, ExecuteEvents.pointerClickHandler);
    }

    // The key itself cannot be faked, so the thing in reach is told directly, under the same conditions.
    private static void Use() {
        if (UIState.Busy) return;
        const BindingFlags any = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        foreach (Interactable i in Object.FindObjectsByType<Interactable>(FindObjectsSortMode.None)) {
            if (!(bool)typeof(Interactable).GetProperty("PlayerInRange", any).GetValue(i)) continue;
            if (!(bool)typeof(Interactable).GetProperty("CanInteract", any).GetValue(i)) continue;
            i.SendMessage("Interact");
            return;
        }
    }

    private static void Paste(Texture2D sheet, int x, int y, int w, int h) {
        Texture2D shot = ScreenCapture.CaptureScreenshotAsTexture();
        // Linear: the shot is read as plain numbers, and anything else shows him a brighter game than ours.
        RenderTexture small = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear);
        RenderTexture before = RenderTexture.active;
        shot.filterMode = FilterMode.Bilinear;
        Graphics.Blit(shot, small);
        RenderTexture.active = small;
        sheet.ReadPixels(new Rect(0, 0, w, h), x, y);
        RenderTexture.active = before;
        RenderTexture.ReleaseTemporary(small);
        Object.Destroy(shot);
    }
}

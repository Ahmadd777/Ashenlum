using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Who he is and why he gets up: five short lines on black before a new game begins. The place loads behind them and waits.
// Any key goes to the next line, a key that is held goes past all of them.
public class FirstWords : MonoBehaviour {
    private static readonly string[] Lines = {
        "THE KING TOOK THE FIRE.", "THE COLD CAME. YOU FROZE TO DEATH.", "YOU HELD YOUR DAUGHTER. SHE LIVES.", "ONE SPARK FELL INTO YOU.", "GET UP.",
    };
    private const float Stays = 2.3f, In = 0.5f, Out = 0.35f, HoldToSkip = 0.9f;

    private bool free;
    private float held;
    private bool all;
    private IEnumerator telling;

    // For tests that only want to play.
    public static bool Silent;

    public static void Say() {
        if (Silent) return;
        var go = new GameObject("First words");
        DontDestroyOnLoad(go);
        var c = go.AddComponent<Canvas>();
        c.renderMode = RenderMode.ScreenSpaceOverlay;
        c.sortingOrder = 32000;
        var s = go.AddComponent<CanvasScaler>();
        s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        s.referenceResolution = new Vector2(1920f, 1080f);
        var w = go.AddComponent<FirstWords>();
        w.telling = w.Tell();
        w.telling.MoveNext();
    }

    private T Whole<T>(string title) where T : Graphic {
        var g = new GameObject(title).AddComponent<T>();
        g.rectTransform.SetParent(transform, false);
        g.rectTransform.anchorMin = Vector2.zero;
        g.rectTransform.anchorMax = Vector2.one;
        g.rectTransform.offsetMin = g.rectTransform.offsetMax = Vector2.zero;
        return g;
    }

    private void Update() {
        // The place is there: nothing in it moves before he may.
        if (!free && GameManager.Instance != null && !GameManager.Instance.IsLoading && GameObject.FindGameObjectWithTag("Player") != null && !TimeManager.Holds(this)) TimeManager.Freeze(this);
        // The press that began the game is not meant for the words.
        held = Input.anyKey ? held + Time.unscaledDeltaTime : 0f;
        if (held > HoldToSkip) all = true;
        // Not a coroutine: one that waits while the place is loaded was lost there, and the screen stayed black. So it may only yield null.
        telling.MoveNext();
    }

    private IEnumerator Tell() {
        UIState.CutsceneActive = true;
        Image black = Whole<Image>("Black");
        black.color = Color.black;
        TextMeshProUGUI text = Whole<TextMeshProUGUI>("Words");
        text.alignment = TextAlignmentOptions.Center;
        text.fontSize = 48f;
        text.color = new Color(1f, 0.95f, 0.82f, 0f);
        DotLetters.Set(text);
        while (Input.anyKey) yield return null;
        held = 0f;
        for (float t = 0f; t < 0.6f; t += Time.unscaledDeltaTime) yield return null;

        foreach (string line in Lines) {
            if (all) break;
            text.text = line;
            bool next = false;
            for (float t = 0f; t < In + Stays && !next && !all; t += Time.unscaledDeltaTime) {
                text.alpha = Mathf.Clamp01(t / In);
                yield return null;
                next = Input.anyKeyDown;
            }
            for (float t = 0f; t < Out && !all; t += Time.unscaledDeltaTime) { text.alpha = Mathf.Min(text.alpha, 1f - t / Out); yield return null; }
            text.alpha = 0f;
        }
        text.alpha = 0f;

        while (GameManager.Instance.IsLoading || GameObject.FindGameObjectWithTag("Player") == null) yield return null;
        // The key that ended the words must not jump or strike.
        while (Input.anyKey) yield return null;
        free = true;
        TimeManager.Release(this);
        UIState.CutsceneActive = false;
        for (float t = 0f; t < 0.8f; t += Time.unscaledDeltaTime) { black.color = new Color(0f, 0f, 0f, 1f - t / 0.8f); yield return null; }
        Destroy(gameObject);
    }

    // Taken away in the middle it must not leave the game standing.
    private void OnDestroy() {
        if (free) return;
        TimeManager.Release(this);
        UIState.CutsceneActive = false;
    }
}

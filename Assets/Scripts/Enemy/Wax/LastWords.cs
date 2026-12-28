using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// The two ends of the game in a few plain words on black, until they have a film of their own.
public class LastWords : MonoBehaviour {
    private static readonly string[] Keep = { "YOU TOOK THE LAST FLAME.", "IT IS WARM HERE.", "NOBODY ELSE IS WARM.", "SIT DOWN. IT IS YOURS NOW. FOREVER." };
    private static readonly string[] Give = { "YOU GAVE EVERYTHING.", "THE NIGHT CAME.", "IT WAS ONLY ONE NIGHT.", "THEN IT WAS MORNING." };

    public static void Say(bool gave) {
        var go = new GameObject("Last words");
        DontDestroyOnLoad(go);
        var c = go.AddComponent<Canvas>();
        c.renderMode = RenderMode.ScreenSpaceOverlay;
        c.sortingOrder = 32000;
        var s = go.AddComponent<CanvasScaler>();
        s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        s.referenceResolution = new Vector2(1920f, 1080f);
        go.AddComponent<LastWords>().StartCoroutine(go.GetComponent<LastWords>().Tell(gave));
    }

    private T Whole<T>(string name) where T : Graphic {
        var g = new GameObject(name).AddComponent<T>();
        g.rectTransform.SetParent(transform, false);
        g.rectTransform.anchorMin = Vector2.zero;
        g.rectTransform.anchorMax = Vector2.one;
        g.rectTransform.offsetMin = g.rectTransform.offsetMax = Vector2.zero;
        return g;
    }

    private IEnumerator Tell(bool gave) {
        UIState.CutsceneActive = true;
        MusicDirector.FightOver();
        Image black = Whole<Image>("Black");
        TextMeshProUGUI text = Whole<TextMeshProUGUI>("Words");
        text.alignment = TextAlignmentOptions.Center;
        text.fontSize = 48f;
        text.color = new Color(1f, 0.95f, 0.82f, 0f);
        DotLetters.Set(text);
        // The gift goes out slowly. What is taken is taken at once.
        for (float t = 0f, all = gave ? 3f : 1.2f; t < all; t += Time.unscaledDeltaTime) { black.color = new Color(0f, 0f, 0f, t / all); yield return null; }
        black.color = Color.black;
        yield return new WaitForSecondsRealtime(gave ? 2f : 0.8f);
        foreach (string line in gave ? Give : Keep) yield return Line(text, line, 2.6f);
        // Morning, the only one in the game.
        if (gave) for (float t = 0f; t < 2.5f; t += Time.unscaledDeltaTime) { black.color = Color.Lerp(Color.black, new Color(0.98f, 0.78f, 0.52f), t / 2.5f); yield return null; }
        text.color = gave ? new Color(0.2f, 0.08f, 0.12f, 0f) : text.color;
        yield return Line(text, "ASHENLUM", 4f);
        UIState.CutsceneActive = false;
        TimeManager.Release(this);
        if (GameManager.Instance != null) GameManager.Instance.GoToScene("MainMenu", "");
        yield return new WaitForSecondsRealtime(1.5f);
        Destroy(gameObject);
    }

    private static IEnumerator Line(TMP_Text text, string line, float stays) {
        text.text = line;
        Color c = text.color;
        for (float t = 0f; t < 0.6f; t += Time.unscaledDeltaTime) { text.color = new Color(c.r, c.g, c.b, t / 0.6f); yield return null; }
        text.color = new Color(c.r, c.g, c.b, 1f);
        yield return new WaitForSecondsRealtime(stays);
        for (float t = 0f; t < 0.6f; t += Time.unscaledDeltaTime) { text.color = new Color(c.r, c.g, c.b, 1f - t / 0.6f); yield return null; }
        text.color = new Color(c.r, c.g, c.b, 0f);
    }
}

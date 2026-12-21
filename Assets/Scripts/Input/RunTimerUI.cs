using TMPro;
using UnityEngine;

// The in-game timer speedrunners race against. GameManager counts the time
// (GameRunProfile.runTime): it runs during play, deaths and menus, and stops for loading
// screens and the pause menu, so every machine is timed the same.
// This only shows it. Off by default; F7 turns it on and the choice is remembered.
public class RunTimerUI : MonoBehaviour {
    private const string PrefKey = "ShowRunTimer";

    [SerializeField] private KeyCode toggleKey = KeyCode.F7;

    private TextMeshProUGUI label;
    private bool visible;

    private void Awake() {
        visible = PlayerPrefs.GetInt(PrefKey, 0) == 1;
        Build();
    }

    private void Build() {
        var canvasGo = new GameObject("RunTimerCanvas");
        canvasGo.transform.SetParent(transform, false);

        var canvas = canvasGo.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        // Above the HUD and the fader, so a run is timed on screen even through fades.
        canvas.sortingOrder = 1000;

        var scaler = canvasGo.AddComponent<UnityEngine.UI.CanvasScaler>();
        scaler.uiScaleMode = UnityEngine.UI.CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920, 1080);

        var textGo = new GameObject("RunTimer");
        textGo.transform.SetParent(canvasGo.transform, false);

        label = textGo.AddComponent<TextMeshProUGUI>();
        label.fontSize = 36;
        label.alignment = TextAlignmentOptions.TopRight;
        label.raycastTarget = false;
        label.color = new Color(1f, 1f, 1f, 0.9f);

        RectTransform rect = label.rectTransform;
        rect.anchorMin = rect.anchorMax = rect.pivot = new Vector2(1f, 1f);
        rect.anchoredPosition = new Vector2(-32f, -24f);
        rect.sizeDelta = new Vector2(400f, 60f);

        label.gameObject.SetActive(false);
    }

    private void Update() {
        if (Input.GetKeyDown(toggleKey)) {
            visible = !visible;
            PlayerPrefs.SetInt(PrefKey, visible ? 1 : 0);
        }

        GameManager gm = GameManager.Instance;
        bool inRun = gm != null && gm.CurrentProfileId >= 0;

        bool show = visible && inRun;
        if (label.gameObject.activeSelf != show) label.gameObject.SetActive(show);

        if (show) label.text = Format(gm.activeRun.runTime);
    }

    // 1:05:09.42 - hours only once a run passes an hour.
    public static string Format(double seconds) {
        int whole = (int)seconds;
        int h = whole / 3600;
        int m = whole / 60 % 60;
        int s = whole % 60;
        int cs = (int)((seconds - whole) * 100);

        return h > 0 ? $"{h}:{m:00}:{s:00}.{cs:00}" : $"{m}:{s:00}.{cs:00}";
    }
}

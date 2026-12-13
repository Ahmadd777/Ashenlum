using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using TMPro;

public class SceneFader : MonoBehaviour {
    public static SceneFader Instance;

    [SerializeField] private Image blackPanel;

    [Header("Death Screen")]
    // Left empty, one is made on the black panel.
    [SerializeField] private TMP_Text deathText;
    [SerializeField] private TMP_FontAsset deathFont;
    [SerializeField] private Color deathColor = new Color(0.8f, 0.1f, 0.1f);
    [SerializeField] private string deathMessage = "You died";
    // A dim, not black, so the room stays visible behind the text.
    [SerializeField, Range(0f, 1f)] private float deathDim = 0.65f;
    // Lets the explosion show before the dim starts.
    [SerializeField] private float deathPause = 0.4f;
    [SerializeField] private float deathFade = 0.25f;
    [SerializeField] private float deathHold = 0.8f;

    private void Awake() {
        if (Instance == null) {
            Instance = this;
            Color c = blackPanel.color;
            c.a = 0f;
            blackPanel.color = c;

            if (deathText == null) deathText = MakeDeathText();
            SetTextAlpha(0f);
        }
        else {
            Destroy(gameObject);
        }
    }

    public IEnumerator FadeOut(float duration) {
        yield return Fade(0f, 1f, duration);
    }

    public IEnumerator FadeIn(float duration) {
        yield return Fade(1f, 0f, duration);
    }

    // Dim and text together, then straight to black for the respawn's own fade in.
    public IEnumerator DeathScreen() {
        deathText.text = deathMessage;
        yield return new WaitForSecondsRealtime(deathPause);

        for (float t = 0f; t < deathFade; t += Time.unscaledDeltaTime) {
            float k = t / deathFade;
            SetPanelAlpha(Mathf.Lerp(0f, deathDim, k));
            SetTextAlpha(k);
            yield return null;
        }

        SetPanelAlpha(deathDim);
        SetTextAlpha(1f);
        yield return new WaitForSecondsRealtime(deathHold);

        SetTextAlpha(0f);
        SetBlack();
    }

    private void SetPanelAlpha(float a) {
        Color c = blackPanel.color;
        c.a = a;
        blackPanel.color = c;
    }

    private IEnumerator Fade(float from, float to, float duration) {
        float timer = 0f;

        Color c = blackPanel.color;
        c.a = from;
        blackPanel.color = c;

        while (timer < duration) {
            timer += Time.unscaledDeltaTime;

            c.a = Mathf.Lerp(from, to, timer / duration);
            blackPanel.color = c;

            yield return null;
        }

        c.a = to;
        blackPanel.color = c;
    }

    private void SetTextAlpha(float a) {
        Color c = deathText.color;
        c.a = a;
        deathText.color = c;
    }

    // A child of the panel draws on top of it.
    private TMP_Text MakeDeathText() {
        GameObject go = new GameObject("Death Text", typeof(RectTransform));
        go.transform.SetParent(blackPanel.transform, false);

        RectTransform rect = (RectTransform)go.transform;
        rect.anchorMin = Vector2.zero;
        rect.anchorMax = Vector2.one;
        rect.offsetMin = rect.offsetMax = Vector2.zero;

        TextMeshProUGUI text = go.AddComponent<TextMeshProUGUI>();
        text.alignment = TextAlignmentOptions.Center;
        if (deathFont != null) text.font = deathFont;
        text.fontSize = 64;
        text.color = deathColor;
        text.raycastTarget = false;
        return text;
    }

    public void SetBlack() {
        Color c = blackPanel.color;
        c.a = 1f;
        blackPanel.color = c;
    }
}

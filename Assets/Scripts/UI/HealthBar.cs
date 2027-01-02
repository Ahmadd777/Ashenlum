using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Grows with max HP and changes its colour with the tier. Less life is shown on him and on his blow, not on the edge of the picture.
public class HealthBar : MonoBehaviour {
    [Header("References")]
    [SerializeField] private Slider healthSlider;
    [SerializeField] private Slider easeHealthSlider;
    [SerializeField] private RectTransform barTransform;
    [SerializeField] private Image fillImage;      // the health bar fill graphic
    [SerializeField] private Volume globalVolume;  // drag your Global Volume here
    [SerializeField] private float widthPerHP = 2f;

    [Header("Colors")]
    [SerializeField] private Color highColor = Color.white;
    [SerializeField] private Color midColor = new Color(0.7f, 0.4f, 0.9f);
    [SerializeField] private Color lowColor = new Color(0.6f, 0.1f, 0.8f);

    [Header("Stability Icon")]
    [SerializeField] private Image stabilityIcon;
    [SerializeField] private Sprite highIcon;
    [SerializeField] private Sprite midIcon;
    [SerializeField] private Sprite lowIcon;

    [Header("Settings")]
    [SerializeField] private float lerpSpeed = 5f;
    [SerializeField] private float colorLerpSpeed = 6f;

    private PlayerHealth playerHealth;

    private void Start() {
        FindPlayer();
        if (globalVolume != null)
            if (globalVolume.profile.TryGet(out Vignette vignette)) vignette.intensity.value = 0f;
    }

    private void OnEnable() {
        if (GameManager.Instance != null)
            GameManager.Instance.OnSceneReady += FindPlayer;
    }

    private void OnDisable() {
        if (GameManager.Instance != null)
            GameManager.Instance.OnSceneReady -= FindPlayer;
    }

    private void FindPlayer() {
        playerHealth = FindFirstObjectByType<PlayerHealth>();
        if (playerHealth != null) {
            float percent = (float)playerHealth.CurrentHP / playerHealth.MaxHP;
            healthSlider.value = percent;
            easeHealthSlider.value = percent;
        }
    }

    private void Update() {
        if (playerHealth == null) return;

        float percent = (float)playerHealth.CurrentHP / playerHealth.MaxHP;
        healthSlider.value = Offered(percent);
        easeHealthSlider.value = Mathf.Lerp(easeHealthSlider.value, percent, lerpSpeed * Time.deltaTime);

        // Left pivot: the extra width from max HP upgrades extends rightward on its own.
        float width = playerHealth.MaxHP * widthPerHP;
        barTransform.sizeDelta = new Vector2(width, barTransform.sizeDelta.y);

        UpdateStabilityVisuals();
    }

    // Something in reach wants a piece of his life: that piece blinks for as long as he stands there.
    private static int asked;
    private static int askedFrame = -9;
    public static void Ask(int life) { asked = life; askedFrame = Time.frameCount; }

    private float Offered(float percent) {
        if (Time.frameCount - askedFrame > 1) return percent;
        easeHealthSlider.value = Mathf.Max(easeHealthSlider.value, percent);
        bool gone = Mathf.Repeat(Time.unscaledTime, 0.7f) < 0.35f;
        return gone ? Mathf.Max(0f, percent - (float)asked / playerHealth.MaxHP) : percent;
    }

    private void UpdateStabilityVisuals() {
        PlayerHealth.StabilityState stability = playerHealth.CurrentStabilityState;

        Color targetColor;
        Sprite targetIcon;

        switch (stability) {
            case PlayerHealth.StabilityState.High:
                targetColor = highColor;
                targetIcon = highIcon;
                break;
            case PlayerHealth.StabilityState.Mid:
                targetColor = midColor;
                targetIcon = midIcon;
                break;
            default:
                targetColor = lowColor;
                targetIcon = lowIcon;
                break;
        }

        // Bar color
        if (fillImage != null)
            fillImage.color = Color.Lerp(fillImage.color, targetColor, colorLerpSpeed * Time.deltaTime);

        // Assigning a sprite dirties the canvas, so only on an actual tier change.
        if (stabilityIcon != null && stabilityIcon.sprite != targetIcon)
            stabilityIcon.sprite = targetIcon;
    }
}

using UnityEngine;
using UnityEngine.UI;

// Stands on the life bar where a third is left. Cold above it, burning below: this is what ties the fire on his blade to his life.
public class BarWick : MonoBehaviour {
    [SerializeField] private Image picture;
    [SerializeField] private Sprite cold;
    [SerializeField] private Sprite[] caught, burns, goesOut;
    [SerializeField] private float catchTime = 0.06f, burnTime = 0.11f, outTime = 0.08f;
    [Tooltip("Back in the fire sooner than this it makes no sound")] [SerializeField] private float quiet = 3f;

    private PlayerHealth life;
    private bool burning;
    private float since, leftAt = -99f;

    private void Update() {
        // Another scene, another hero: what he brings with him is no news.
        if (life == null) {
            life = FindFirstObjectByType<PlayerHealth>();
            if (life == null) return;
            burning = Low;
            since = Time.unscaledTime - 9f;
        }
        if (Low != burning) {
            burning = Low;
            since = Time.unscaledTime;
            if (!burning) leftAt = Time.unscaledTime;
            if (life.CurrentHP > 0 && (!burning || Time.unscaledTime - leftAt > quiet)) SoundManager.Play(burning ? SoundId.FlameUp : SoundId.FlameDown);
        }
        float t = Time.unscaledTime - since, first = burning ? caught.Length * catchTime : goesOut.Length * outTime;
        picture.sprite = t < first ? burning ? caught[(int)(t / catchTime)] : goesOut[(int)(t / outTime)] : burning ? burns[(int)((t - first) / burnTime) % burns.Length] : cold;
    }

    private bool Low => life.CurrentHP > 0 && life.CurrentStabilityState == PlayerHealth.StabilityState.Low;
}

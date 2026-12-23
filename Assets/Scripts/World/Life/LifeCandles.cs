using UnityEngine;
using UnityEngine.Rendering.Universal;

// Candles left for the dead. They light as he walks by and stay lit until he leaves the region, so
// a road already walked looks different from one that was not.
public class LifeCandles : MonoBehaviour {
    [SerializeField] private Transform[] flames;
    [SerializeField] private Light2D glow;
    [SerializeField] private float reach = 4f;
    [SerializeField] private float intensity = 1.1f;

    private float lit;
    private bool burning;

    private void Awake() => Show();

    private void Update() {
        if (!burning) {
            if (Vector2.Distance(LifeSense.Position, transform.position) > reach) return;
            burning = true;
            SoundManager.PlayFrom(SoundId.Ignite, transform.position);
        }
        lit = Mathf.MoveTowards(lit, 1f, Time.deltaTime * 1.4f);
        Show();
    }

    private void Show() {
        glow.enabled = lit > 0f;
        glow.intensity = intensity * lit * (0.9f + 0.1f * Mathf.Sin(Time.time * 9f + transform.position.x));
        for (int i = 0; i < flames.Length; i++) {
            // One wick after the other.
            float k = Mathf.Clamp01(lit * flames.Length - i);
            flames[i].localScale = new Vector3(k, k * (1f + 0.14f * Mathf.Sin(Time.time * (8f + i) + i * 2f)), 1f);
        }
    }
}

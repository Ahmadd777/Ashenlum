using UnityEngine;
using UnityEngine.Rendering.Universal;
using static PlayerHealth;

// The Librarian's light, carried. It keeps the dark off, wakes lamps as he passes and shows what is
// hidden near him. It burns widest when he is nearly out.
[DisallowMultipleComponent]
public class PlayerLantern : MonoBehaviour {
    // By stability: steady, kindled, ember.
    [SerializeField] private Vector3 radius = new Vector3(6f, 8f, 11f);
    [SerializeField] private float wakesLamps = 3.5f;
    [SerializeField] private Color color = new Color(0.82f, 0.9f, 1f);

    private static PlayerLantern current;
    private PlayerHealth health;
    private Light2D glow;
    private float now;

    // 0 without it.
    public static float Radius => current != null ? current.now : 0f;
    public static bool Owned => GameManager.Instance != null && GameManager.Instance.activeRun != null && GameManager.Instance.activeRun.isLanternUnlocked;

    private void Awake() => health = GetComponentInParent<PlayerHealth>();
    private void OnEnable() => current = this;
    private void OnDisable() { if (current == this) current = null; }

    private void Update() {
        float want = !Owned ? 0f : health.CurrentStabilityState == StabilityState.High ? radius.x
            : health.CurrentStabilityState == StabilityState.Mid ? radius.y : radius.z;
        now = Mathf.MoveTowards(now, want, 8f * Time.deltaTime);
        if (now <= 0f) return;
        if (glow == null) {
            glow = new GameObject("Lantern").AddComponent<Light2D>();
            glow.transform.SetParent(transform, false);
            glow.transform.localPosition = new Vector3(0f, 0.6f, 0f);
            glow.lightType = Light2D.LightType.Point;
            glow.color = color;
            glow.pointLightInnerRadius = 0f;
        }
        glow.intensity = 0.7f + 0.05f * Mathf.Sin(Time.time * 7f);
        glow.pointLightOuterRadius = now * 1.4f;
        foreach (OilLamp l in OilLamp.All)
            if (!l.Lit && l.Wakes && Vector2.Distance(l.transform.position, transform.position) < wakesLamps) l.Light();
    }
}

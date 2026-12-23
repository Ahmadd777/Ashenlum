using UnityEngine;
using UnityEngine.Rendering.Universal;

// A flower that feeds on danger: a closed bud to a healthy bird, wide open and bright to a dying
// one. The same bargain as the blade, shown by the ground he walks on.
public class LifeBloom : MonoBehaviour {
    [SerializeField] private Light2D glow;
    [SerializeField] private float reach = 9f;
    [SerializeField] private float shut = 0.55f;
    [SerializeField] private float open = 1.25f;
    [SerializeField] private float dim = 0.25f;
    [SerializeField] private float bright = 1.5f;

    private float k, phase;

    private void Awake() => phase = transform.position.x;
    private void Start() => Sleep(!GetComponent<SpriteRenderer>().isVisible);
    private void OnBecameVisible() => Sleep(false);
    private void OnBecameInvisible() => Sleep(true);

    private void Sleep(bool asleep) {
        enabled = !asleep;
        if (glow != null) glow.enabled = !asleep;
    }

    private void Update() {
        float near = 1f - Mathf.Clamp01(Vector2.Distance(LifeSense.Position, transform.position) / reach);
        k = Mathf.MoveTowards(k, Mathf.Clamp01(near * 1.6f) * (0.25f + 0.75f * LifeSense.Danger), Time.deltaTime * 1.6f);
        float breath = 1f + Mathf.Sin(Time.time * 1.7f + phase) * 0.05f;
        transform.localScale = Vector3.one * (Mathf.Lerp(shut, open, k) * breath);
        if (glow != null) glow.intensity = Mathf.Lerp(dim, bright, k) * breath;
    }
}

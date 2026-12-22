using UnityEngine;
using UnityEngine.Rendering.Universal;

// The furnace itself, or anything else that comes alight once its igniters burn.
public class FurnaceFire : MonoBehaviour {
    [SerializeField] private string igniters;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Light2D glow;
    [SerializeField] private float brightness = 1.5f;
    [SerializeField] private float time = 2.5f;

    private bool burning;
    private float heat;

    private void OnEnable() => Igniter.Lit += Check;
    private void OnDisable() => Igniter.Lit -= Check;

    // Start, not Awake, so GameManager is up.
    private void Start() {
        Check();
        heat = burning ? 1f : 0f;
        Show();
    }

    private void Check() => burning = Igniter.AllLit(igniters);

    private void Update() {
        if (!burning) return;
        heat = Mathf.MoveTowards(heat, 1f, Time.deltaTime / time);
        Show();
    }

    private void Show() {
        float flicker = 0.85f + Mathf.PerlinNoise(Time.time * 2.4f, transform.position.x) * 0.3f;
        sprite.color = new Color(1f, 1f, 1f, heat);
        glow.intensity = brightness * heat * flicker;
    }
}

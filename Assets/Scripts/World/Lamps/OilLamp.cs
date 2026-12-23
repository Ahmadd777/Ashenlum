using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A lamp of the Archive. Strike it and it burns. Inside its light the dark cannot take anything, and
// things made of ink cannot stand.
public class OilLamp : MonoBehaviour, IDamageable {
    public static readonly List<OilLamp> All = new();
    public static event System.Action<OilLamp> WasLit;

    [SerializeField] private Light2D glow;
    [SerializeField] private SpriteRenderer flame;
    [SerializeField] private float radius = 7f;
    [SerializeField] private bool startsLit;
    // 0 burns for good.
    [SerializeField] private float burns = 0f;
    // Whether the carried Lantern lights it in passing. A boss's lamps ask for a real blow.
    [SerializeField] private bool wakes = true;

    private float light0, since, level;
    private Vector3 size;

    public bool Lit { get; private set; }
    public bool Wakes => wakes;
    public float Radius => radius;

    private void Awake() {
        light0 = glow.intensity;
        size = flame.transform.localScale;
        Lit = startsLit;
        level = Lit ? 1f : 0f;
        Show();
    }

    private void OnEnable() => All.Add(this);
    private void OnDisable() => All.Remove(this);

    public static bool InLight(Vector2 at) {
        foreach (OilLamp l in All) if (l.Lit && Vector2.Distance(l.transform.position, at) < l.radius) return true;
        return false;
    }

    // The nearest one that burns.
    public static OilLamp Nearest(Vector2 at, float within) {
        OilLamp best = null;
        foreach (OilLamp l in All) {
            float d = Vector2.Distance(l.transform.position, at);
            // Always-lit lamps are part of the building. Nobody goes to put those out.
            if (!l.Lit || l.startsLit || d > within || Mathf.Abs(l.transform.position.y - at.y) > 4f) continue;
            within = d;
            best = l;
        }
        return best;
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        Light();
        return false;
    }

    public void Light() {
        since = 0f;
        if (Lit) return;
        Lit = true;
        SoundManager.PlayFrom(SoundId.LampFeed, transform.position);
        LightFlash.Ring(transform.position, radius * 0.5f, 0.2f, glow.color);
        WasLit?.Invoke(this);
    }

    public void PutOut() {
        if (!Lit) return;
        Lit = false;
        SoundManager.PlayFrom(SoundId.LampOut, transform.position);
    }

    private void Update() {
        since += Time.deltaTime;
        if (Lit && burns > 0f && since > burns) PutOut();
        level = Mathf.MoveTowards(level, Lit ? 1f : 0f, 5f * Time.deltaTime);
        Show();
    }

    private void Show() {
        float dying = Lit && burns > 0f ? Mathf.Clamp01((burns - since) / 3f) * 0.6f + 0.4f : 1f;
        float flicker = 0.92f + 0.08f * Mathf.Sin(Time.time * 11f + transform.position.x);
        glow.intensity = light0 * level * flicker * dying;
        flame.enabled = level > 0.02f;
        flame.transform.localScale = new Vector3(size.x * level, size.y * level * flicker * dying, 1f);
    }
}

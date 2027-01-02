using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Something a lamp changes. It either wakes (a lily opens, a spore cap swells) or gives way
// (reeds part, a bog drains). Asleep it is still drawn, so the player sees what he could have.
public class LampSleeper : MonoBehaviour, IDamageable {
    [SerializeField] private string lampId;
    // Off: solid once the lamp burns. On: gone once the lamp burns.
    [SerializeField] private bool givesWay;
    // The lamp only sets it aglow; a blow of his own opens the way. Needs a collider that can be struck.
    [SerializeField] private bool byBlow;
    [SerializeField] private Color aglow = new Color(1f, 0.62f, 0.3f);

    [Header("Pictures instead of a tint")]
    [SerializeField] private Sprite[] hotFrames;
    [SerializeField] private float hotEach = 0.9f;
    [SerializeField] private Sprite[] dust;
    [SerializeField] private float dustEach = 0.06f;
    [Tooltip("From its foot")] [SerializeField] private Vector2 dustAt = new Vector2(0.5f, 2f);

    [Header("Look")]
    // Stretched around this object's own origin, so put that where the thing is rooted.
    [SerializeField] private Vector2 asleepScale = new Vector2(0.45f, 0.4f);
    [SerializeField] private Color asleepTint = new Color(0.4f, 0.42f, 0.55f);
    [SerializeField] private Vector2 sink;
    [SerializeField] private float time = 0.6f;

    private Collider2D[] colliders;
    private SpriteRenderer[] sprites;
    private Color[] colors;
    private Light2D[] lights;
    private float[] intensities;
    private Vector3 scale, home;

    private void Awake() {
        colliders = GetComponentsInChildren<Collider2D>(true);
        sprites = GetComponentsInChildren<SpriteRenderer>(true);
        lights = GetComponentsInChildren<Light2D>(true);
        colors = new Color[sprites.Length];
        for (int i = 0; i < sprites.Length; i++) colors[i] = sprites[i].color;
        intensities = new float[lights.Length];
        for (int i = 0; i < lights.Length; i++) intensities[i] = lights[i].intensity;
        scale = transform.localScale;
        home = transform.localPosition;
    }

    private void OnEnable() => HungryLamp.Fed += OnFed;
    private void OnDisable() => HungryLamp.Fed -= OnFed;

    // Start, not Awake, so GameManager is up.
    private void Start() {
        Finish(byBlow ? GameManager.Instance.HasSeenEvent(Way) : HungryLamp.IsLit(lampId));
        hot = byBlow && HungryLamp.IsLit(lampId);
    }

    // Struck before the lamp burns: whoever can wake it may answer.
    public static event System.Action<string, Vector2> ColdStruck;

    private string Way => lampId + "_way";
    private bool hot, open;

    // Waits for the lamp: a blow does nothing to it yet.
    public bool Cold => byBlow && !hot && !open;

    private void Update() {
        if (!hot || open) return;
        if (hotFrames != null && hotFrames.Length > 0) {
            foreach (SpriteRenderer s in sprites) s.sprite = hotFrames[(int)(Time.time / hotEach) % hotFrames.Length];
            return;
        }
        float k = 0.6f + 0.4f * Mathf.Sin(Time.time * 5f);
        for (int i = 0; i < sprites.Length; i++) sprites[i].color = Color.Lerp(colors[i], colors[i] * aglow, k);
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (!byBlow || open) return false;
        if (!hot) {
            SoundManager.PlayFrom(SoundId.ColdRoots, attackerPos);
            PixelDust.Puff(dust, dustEach, (Vector2)transform.position + dustAt, 40);
            ColdStruck?.Invoke(lampId, transform.position);
            return true;
        }
        open = true;
        GameManager.Instance.RegisterEvent(Way);
        SoundManager.PlayFrom(SoundId.Ignite, attackerPos);
        StartCoroutine(Change());
        return true;
    }

    private void OnFed(string id) {
        if (id != lampId) return;
        if (byBlow) hot = true;
        else StartCoroutine(Change());
    }

    private IEnumerator Change() {
        // A wall stops being one at once. A floor is only a floor when it has opened.
        if (givesWay) Solid(false);
        for (float t = 0f; t < time; t += Time.deltaTime) {
            Pose(t / time);
            yield return null;
        }
        Finish(true);
    }

    private void Finish(bool fed) {
        Solid(fed != givesWay);
        Pose(fed ? 1f : 0f);
        if (fed && givesWay) gameObject.SetActive(false);
    }

    private void Solid(bool on) {
        foreach (Collider2D c in colliders) if (c != null) c.enabled = on;
    }

    private void Pose(float k) {
        if (givesWay) {
            transform.localPosition = home + (Vector3)(sink * k);
            for (int i = 0; i < sprites.Length; i++) {
                Color c = colors[i];
                c.a *= 1f - k;
                sprites[i].color = c;
            }
            for (int i = 0; i < lights.Length; i++) lights[i].intensity = intensities[i] * (1f - k);
            return;
        }

        // Past full size and back: it opens like something alive.
        float open = k >= 1f ? 1f : 1f - Mathf.Pow(1f - k, 2f) * Mathf.Cos(k * 7f);
        transform.localScale = new Vector3(scale.x * Mathf.LerpUnclamped(asleepScale.x, 1f, open), scale.y * Mathf.LerpUnclamped(asleepScale.y, 1f, open), scale.z);
        for (int i = 0; i < sprites.Length; i++) sprites[i].color = Color.Lerp(colors[i] * asleepTint, colors[i], k);
        for (int i = 0; i < lights.Length; i++) lights[i].intensity = intensities[i] * k;
    }
}

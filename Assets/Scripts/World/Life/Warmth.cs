using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// The world is pale ash until the player gives a hearth some of his life. The nearest hearth
// decides, so walking out of a warmed part into a cold one is something the eye notices.
public class Warmth : MonoBehaviour {
    private const float ColdSaturation = -88f;
    private const float FadePerSecond = 0.55f;
    // Wide enough that standing between two hearths does not flicker.
    private const float Blend = 14f;

    private static Warmth instance;

    private readonly List<CheckPoint> hearths = new();
    private Volume volume;
    private LiftGammaGain tone;
    private Transform player;
    private float warm = 1f;
    private bool snap;

    public static float Now => instance == null ? 1f : instance.warm;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (instance != null) return;
        instance = new GameObject("Warmth").AddComponent<Warmth>();
        DontDestroyOnLoad(instance.gameObject);
    }

    private void Awake() {
        VolumeProfile profile = ScriptableObject.CreateInstance<VolumeProfile>();
        // Exposure stays untouched: it belongs to the brightness setting.
        ColorAdjustments color = profile.Add<ColorAdjustments>();
        color.saturation.Override(ColdSaturation);
        // Lifted greys, so a dark bird stands out from cold ground.
        tone = profile.Add<LiftGammaGain>();
        tone.gamma.Override(new Vector4(0.94f, 0.98f, 1.06f, 0.35f));

        volume = gameObject.AddComponent<Volume>();
        volume.isGlobal = true;
        volume.priority = 50f;
        volume.weight = 0f;
        volume.profile = profile;
    }

    private void Start() {
        if (GameManager.Instance != null) GameManager.Instance.OnSceneReady += Find;
        Find();
    }

    private void OnDestroy() {
        if (GameManager.Instance != null) GameManager.Instance.OnSceneReady -= Find;
    }

    private void Find() {
        hearths.Clear();
        hearths.AddRange(FindObjectsByType<CheckPoint>(FindObjectsSortMode.None));
        PlayerHealth health = FindFirstObjectByType<PlayerHealth>();
        player = health != null ? health.transform : null;
        // Where light already follows him the blacks must stay black.
        bool lit = FindFirstObjectByType<HeroGlow>() != null;
        tone.gamma.Override(new Vector4(0.94f, 0.98f, 1.06f, lit ? 0.04f : 0.35f));
        // A region walked into is already what it is. Only lighting a hearth is seen happening.
        snap = true;
    }

    private void Update() {
        float target = Target();
        warm = snap ? target : Mathf.MoveTowards(warm, target, FadePerSecond * Time.unscaledDeltaTime);
        snap = false;
        volume.weight = 1f - Mathf.SmoothStep(0f, 1f, warm);
    }

    // A place without hearths has nothing to ask for, so it keeps its colour.
    private float Target() {
        if (player == null) return 1f;

        float lit = float.MaxValue, cold = float.MaxValue;
        foreach (CheckPoint hearth in hearths) {
            if (hearth == null) continue;
            float away = Vector2.Distance(hearth.transform.position, player.position);
            if (hearth.Discovered) lit = Mathf.Min(lit, away);
            else                   cold = Mathf.Min(cold, away);
        }

        if (cold == float.MaxValue) return 1f;
        if (lit == float.MaxValue) return 0f;
        return Mathf.Clamp01(0.5f + (cold - lit) / (2f * Blend));
    }
}

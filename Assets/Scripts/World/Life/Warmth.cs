using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static PlayerHealth;

// Tells the ink (Assets/Shaders/Ink.shader) two things. How warm it is here: the world has no colour but fire until the
// player gives a hearth some of his life, and the nearest hearth decides. And where the hero burns: he is black in the
// dark, so his own fire is what shows him, and the less life he has left the brighter it gets.
public class Warmth : MonoBehaviour {
    private const float FadePerSecond = 0.55f;
    // Wide enough that standing between two hearths does not flicker.
    private const float Blend = 14f;

    private static Warmth instance;

    private readonly List<CheckPoint> hearths = new();
    private static readonly int Life = Shader.PropertyToID("_InkLife"), Hero = Shader.PropertyToID("_InkHero"), Gain = Shader.PropertyToID("_InkGain"), View = Shader.PropertyToID("_InkView");
    private static readonly int Doors = Shader.PropertyToID("_InkDoors"), DoorTints = Shader.PropertyToID("_InkDoorTints");
    private static readonly Vector4[] doors = new Vector4[8], tints = new Vector4[8];
    private PlayerHealth player;
    private float heat, reach;
    private float warm = 1f;
    private bool snap;

    public static float Now => instance == null ? 1f : instance.warm;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (instance != null) return;
        instance = new GameObject("Warmth").AddComponent<Warmth>();
        DontDestroyOnLoad(instance.gameObject);
    }

    // Every camera, just before it draws: the strokes have to lie still on the world while the camera moves.
    private static void Look(ScriptableRenderContext context, Camera camera) {
        Vector3 at = camera.transform.position;
        float tall = camera.orthographic ? camera.orthographicSize : 13.5f;
        Shader.SetGlobalVector(View, new Vector4(at.x, at.y, tall * camera.aspect, tall));
    }

    private void Start() {
        RenderPipelineManager.beginCameraRendering += Look;
        if (GameManager.Instance != null) GameManager.Instance.OnSceneReady += Find;
        Find();
    }

    private void OnDestroy() {
        RenderPipelineManager.beginCameraRendering -= Look;
        if (GameManager.Instance != null) GameManager.Instance.OnSceneReady -= Find;
        // The editor keeps the last picture of a run otherwise.
        Shader.SetGlobalFloat(Life, 1f);
        Shader.SetGlobalVector(Hero, Vector4.zero);
        Shader.SetGlobalFloat(Gain, 1f);
    }

    private void Find() {
        hearths.Clear();
        hearths.AddRange(FindObjectsByType<CheckPoint>(FindObjectsSortMode.None));
        player = FindFirstObjectByType<PlayerHealth>();
        // Two places were painted so dark that the ink leaves nothing of them.
        string scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
        Shader.SetGlobalFloat(Gain, scene == "Shop" ? 2.3f : scene == "Start" ? 1.5f : 1f);
        // A region walked into is already what it is. Only lighting a hearth is seen happening.
        snap = true;
    }

    private void Update() {
        float target = Target();
        warm = snap ? target : Mathf.MoveTowards(warm, target, FadePerSecond * Time.unscaledDeltaTime);
        Shader.SetGlobalFloat(Life, Mathf.SmoothStep(0f, 1f, warm));
        Burn();
        ShowDoors();
        snap = false;
    }

    // Every way out keeps the light and the colour of the region behind it.
    private static void ShowDoors() {
        for (int i = 0; i < doors.Length; i++) {
            bool here = i < DoorSign.All.Count;
            doors[i] = here ? DoorSign.All[i].Place : Vector4.zero;
            tints[i] = here ? (Vector4)DoorSign.All[i].Tint : Vector4.zero;
        }
        Shader.SetGlobalVectorArray(Doors, doors);
        Shader.SetGlobalVectorArray(DoorTints, tints);
    }

    private void Burn() {
        if (player == null) { Shader.SetGlobalVector(Hero, Vector4.zero); return; }

        StabilityState state = player.CurrentStabilityState;
        float hot = player.CurrentHP <= 0 ? 0f : state == StabilityState.Low ? 1f : state == StabilityState.Mid ? 0.62f : 0.36f;
        float far = player.CurrentHP <= 0 ? 2.5f : state == StabilityState.Low ? 9.5f : state == StabilityState.Mid ? 7.6f : 6.2f;
        float step = snap ? 1f : 1f - Mathf.Exp(-3f * Time.unscaledDeltaTime);
        heat = Mathf.Lerp(heat, hot, step);
        reach = Mathf.Lerp(reach, far, step);
        // Two slow waves that never meet twice in the same place: a fire, not a lamp.
        float flicker = 1f + 0.05f * Mathf.Sin(Time.time * 7.3f) + 0.035f * Mathf.Sin(Time.time * 12.7f);
        Vector3 at = player.transform.position;
        Shader.SetGlobalVector(Hero, new Vector4(at.x, at.y + 0.4f, reach * flicker, Mathf.Max(0.002f, heat)));
    }

    // A place without hearths has nothing to ask for, so it keeps its colour.
    private float Target() {
        if (player == null) return 1f;

        float lit = float.MaxValue, cold = float.MaxValue;
        foreach (CheckPoint hearth in hearths) {
            if (hearth == null) continue;
            float away = Vector2.Distance(hearth.transform.position, player.transform.position);
            if (hearth.Discovered) lit = Mathf.Min(lit, away);
            else                   cold = Mathf.Min(cold, away);
        }

        if (cold == float.MaxValue) return 1f;
        if (lit == float.MaxValue) return 0f;
        return Mathf.Clamp01(0.5f + (cold - lit) / (2f * Blend));
    }
}

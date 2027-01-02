using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Audio;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

// Static Play, so a missing manager is silence and no caller needs a reference.
public class SoundManager : MonoBehaviour {
    public static SoundManager Instance { get; private set; }

    [Header("Bank")]
    [SerializeField] private SoundBank bank;

    [Header("Mixer")]
    [SerializeField] private AudioMixer mixer;
    [SerializeField] private AudioMixerGroup sfxGroup;
    [SerializeField] private AudioMixerGroup musicGroup;

    [Header("Voices")]
    // Pool, not PlayOneShot: sounds need stopping and independent pitch.
    [SerializeField] private int voices = 24;

    // In units from the middle of the screen: full inside the first, silent past the second.
    [Header("Things that happen somewhere")]
    [SerializeField] private float near = 12f;
    [SerializeField] private float far = 34f;

    // Must match the mixer's exposed names exactly.
    [Header("Mixer parameters")]
    [SerializeField] private string masterParam = "MasterVolume";
    [SerializeField] private string sfxParam = "SFXVolume";
    [SerializeField] private string musicParam = "MusicVolume";

    private AudioSource[] pool;
    private int next;

    private Transform ears;

    public AudioMixerGroup SfxGroup => sfxGroup;
    public AudioMixerGroup MusicGroup => musicGroup;

    private readonly Dictionary<SoundId, float> nextAllowed = new();

    [Tooltip("How loud his own blows are while a warning runs. 0.56 is 5 dB less")] [SerializeField] private float underWarning = 0.56f;
    private static readonly HashSet<SoundId> Warns = Named((n) => n.Contains("Tell")), Hands = Named((n) => n != "HitTaken" && System.Array.Exists(HandNames, n.StartsWith));
    private static string[] HandNames => new[] { "Attack", "Swing", "Hit", "Kill", "Clang", "Dash", "Jump", "Land", "DoubleJump", "DrawCut" };
    private float warnUntil, hushUntil;
    // In her fight her warnings are all he has to go by, and her two irons the only thing that rings.
    [Tooltip("The same while the Weigher warns or taps her irons. 0.4 is 8 dB less")] [SerializeField] private float underHers = 0.4f;
    private static readonly HashSet<SoundId> Hers = Named((n) => System.Array.Exists(new[] { "WeigherSquat", "WeigherDraw", "WeigherPeckTell", "WeigherHopTell", "WeigherCount", "WeigherEye" }, n.StartsWith));
    private SoundId[] plays;
    private float[] fades;

    private static HashSet<SoundId> Named(System.Predicate<string> fits) {
        var found = new HashSet<SoundId>();
        foreach (SoundId id in System.Enum.GetValues(typeof(SoundId))) if (fits(id.ToString())) found.Add(id);
        return found;
    }

#if UNITY_EDITOR
    // For playtests by script: nobody is there to listen.
    public static readonly Dictionary<SoundId, int> Heard = new();
#endif

    // Persistent UI survives scene loads and would otherwise be hooked again.
    private static readonly HashSet<Button> hooked = new();

    private void Awake() {
        if (Instance != null && Instance != this) {
            Destroy(gameObject);
            return;
        }

        Instance = this;

        pool = new AudioSource[Mathf.Max(1, voices)];
        plays = new SoundId[pool.Length];
        fades = new float[pool.Length];
        for (int i = 0; i < pool.Length; i++) pool[i] = MakeSource($"SFX {i}", sfxGroup);

        // Pulled, so load order with GameSettings cannot matter.
        GameSettings.Load();
        GameSettings.ApplyAudio();

        SceneManager.sceneLoaded += HookScene;
    }

    private void OnDestroy() {
        if (Instance != this) return;

        Instance = null;
        SceneManager.sceneLoaded -= HookScene;
    }

    // ── ui clicks ────────────────────────────────────────────────────────────────

    private void HookScene(Scene scene, LoadSceneMode mode) {
        hooked.RemoveWhere(b => b == null);

        foreach (Button b in FindObjectsByType<Button>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            Hook(b);
    }

    // Buttons instantiated after a scene load miss the sweep and hook themselves.
    public static void Hook(Button button) {
        if (hooked.Add(button)) button.onClick.AddListener(() => Play(SoundId.UIClick));
    }

    private AudioSource MakeSource(string name, AudioMixerGroup group) {
        GameObject go = new GameObject(name);
        go.transform.SetParent(transform, false);

        AudioSource s = go.AddComponent<AudioSource>();
        s.playOnAwake = false;
        s.outputAudioMixerGroup = group;

        // 2D: the camera follows the player.
        s.spatialBlend = 0f;

        return s;
    }

    // ── one-shots ────────────────────────────────────────────────────────────────

    public static void Play(SoundId id) => Instance?.PlayInternal(id, null);

    // Faster and as much higher: a warning that got shorter has to end when it strikes.
    public static void Play(SoundId id, float speed) => Instance?.PlayInternal(id, null, 1f, 0f, speed);

    // Takes back what still rings of it.
    public static void Fade(SoundId id, float seconds) {
        if (Instance == null) return;
        for (int i = 0; i < Instance.pool.Length; i++)
            if (Instance.pool[i].isPlaying && Instance.plays[i] == id) Instance.fades[i] = Instance.pool[i].volume / Mathf.Max(0.01f, seconds);
    }

    private void Update() {
        for (int i = 0; i < pool.Length; i++) {
            if (fades[i] <= 0f) continue;
            pool[i].volume -= fades[i] * Time.unscaledDeltaTime;
            if (pool[i].volume > 0f) continue;
            pool[i].Stop();
            fades[i] = 0f;
        }
    }

    public static void PlayAt(SoundId id, Vector3 position) =>
        Instance?.PlayInternal(id, position);

    // For creatures and machines: quieter and to one side the further off they are. Not 3D sound,
    // because the camera stands so far back that everything would be equally faint.
    public static void PlayFrom(SoundId id, Vector3 position, float loudness = 1f) {
        if (Instance == null) return;

        if (Instance.ears == null) {
            AudioListener listener = FindFirstObjectByType<AudioListener>();
            if (listener == null) return;
            Instance.ears = listener.transform;
        }

        Vector2 off = position - Instance.ears.position;
        float volume = Mathf.InverseLerp(Instance.far, Instance.near, off.magnitude);
        if (volume > 0f) Instance.PlayInternal(id, null, volume * loudness, Mathf.Clamp(off.x / Instance.far, -0.7f, 0.7f));
    }

    private void PlayInternal(SoundId id, Vector3? position, float scale = 1f, float pan = 0f, float speed = 1f) {
        if (bank == null) return;

        SoundBank.Entry entry = bank.Find(id);
        if (entry == null || entry.clips == null || entry.clips.Length == 0) return;

        // Unscaled, so a sound asked for while frozen still belongs to now.
        if (nextAllowed.TryGetValue(id, out float allowed) && Time.unscaledTime < allowed)
            return;

        nextAllowed[id] = Time.unscaledTime + entry.minInterval;

        AudioClip clip = entry.clips[Random.Range(0, entry.clips.Length)];
        if (clip == null) return;

        AudioSource s = Take();
        int voice = System.Array.IndexOf(pool, s);
        plays[voice] = id;
        fades[voice] = 0f;

        // His own blows step back while a creature warns, or they cover the one sound that can save him.
        if (Hers.Contains(id)) hushUntil = Mathf.Max(hushUntil, Time.unscaledTime + (id is SoundId.WeigherCount or SoundId.WeigherCountTwo or SoundId.WeigherEye ? 0.6f : clip.length / speed));
        else if (Hands.Contains(id) && Time.unscaledTime < hushUntil) scale *= underHers;
        else if (Warns.Contains(id)) warnUntil = Mathf.Max(warnUntil, Time.unscaledTime + clip.length);
        else if (Hands.Contains(id) && Time.unscaledTime < warnUntil) scale *= underWarning;

        s.clip = clip;
        s.volume = entry.volume * scale;
        s.panStereo = pan;
        s.pitch = speed * (1f + Random.Range(-entry.pitchVariance, entry.pitchVariance));

        if (position.HasValue) {
            s.transform.position = position.Value;
            s.spatialBlend = 1f;
        }
        else {
            s.transform.localPosition = Vector3.zero;
            s.spatialBlend = 0f;
        }

        s.Play();
#if UNITY_EDITOR
        Heard[id] = Heard.TryGetValue(id, out int times) ? times + 1 : 1;
#endif
    }

    // Steals the oldest only when every voice is busy.
    private AudioSource Take() {
        for (int i = 0; i < pool.Length; i++) {
            AudioSource s = pool[(next + i) % pool.Length];
            if (!s.isPlaying) {
                next = (next + i + 1) % pool.Length;
                return s;
            }
        }

        AudioSource oldest = pool[next];
        next = (next + 1) % pool.Length;
        return oldest;
    }

    // ── volume, for the settings menu ────────────────────────────────────────────

    public void SetMasterVolume(float v) => SetVolume(masterParam, v);
    public void SetSfxVolume(float v) => SetVolume(sfxParam, v);
    public void SetMusicVolume(float v) => SetVolume(musicParam, v);

    // Mixer volume is logarithmic dB; a raw 0-1 slider wastes half its travel.
    private void SetVolume(string param, float linear) {
        if (mixer == null || string.IsNullOrEmpty(param)) return;

        float db = linear <= 0.0001f ? -80f : Mathf.Log10(Mathf.Clamp01(linear)) * 20f;

        if (!mixer.SetFloat(param, db))
            Debug.LogWarning($"[SoundManager] Mixer has no exposed parameter '{param}'.", this);
    }

    public float GetVolume(string param) {
        if (mixer == null || !mixer.GetFloat(param, out float db)) return 1f;
        return db <= -80f ? 0f : Mathf.Pow(10f, db / 20f);
    }
}

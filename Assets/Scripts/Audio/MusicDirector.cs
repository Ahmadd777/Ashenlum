using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using static PlayerHealth;

// What is playing: a track and an air for every region, the boss's own while he fights, and drums
// under it all when the player is close to death. The files come from Tools/audio/music.py.
public class MusicDirector : MonoBehaviour {
    // Every file rings on for this long after its loop. The next round starts under the ringing.
    private const float Tail = 4f;
    private const float EmberLoop = 80f / 3f;
    private const float AirLoop = 56f;
    // Out in the world the tune comes once and then leaves him alone with the wind for a while. Music that never stops
    // is wallpaper, and a boss has nothing left to add. Two rounds of the drums, so they stay on the beat.
    private const float Hush = 2f * EmberLoop;
    // Under the blows, not over them.
    private const float MusicVolume = 0.62f;

    private struct Place {
        public string track, air;
        public bool danger;
        public Place(string track, string air, bool danger = true) { this.track = track; this.air = air; this.danger = danger; }
    }

    private static readonly Dictionary<string, Place> places = new() {
        { "MainMenu", new Place("Menu", null, false) },
        { "Emberfall", new Place("Ashfall", "AirAshfall") },
        { "Town", new Place("Ashfall", "AirSpires") },
        { "Glass", new Place("Verdant", "AirVerdant") },
        { "Start", new Place("Ashfall", "AirAshfall") },
        { "Right", new Place("Verdant", "AirVerdant") },
        { "Mire", new Place("Mire", "AirMire") },
        { "Street", new Place("Mire", "AirMire") },
        { "CinderWorks", new Place("Cinder", "AirCinder") },
        // Its own four blows are its music (Beat). A tune beside them would drift away with the first pause.
        { "Engine", new Place(null, "AirCinder") },
        { "Sky", new Place("Spires", "AirSpires") },
        { "Swift", new Place("Spires", "AirSpires") },
        { "Book", new Place("Archive", "AirArchive") },
        { "DimArchive", new Place("Archive", "AirArchive") },
        { "MirrorLake", new Place("Lake", "AirLake") },
        { "Shop", new Place("Shop", "AirShop", false) },
        { "Finish", new Place("Throne", "AirThrone") },
        { "Bones", new Place("Throne", "AirThrone") },
        { "Ascent", new Place("Throne", "AirThrone") },
    };

    // Seconds from one round to the next: bars x 240 / beats a minute, as in the score.
    private static readonly Dictionary<string, float> loops = new() {
        { "BossBird", 32f * 240f / 144f }, { "BossMother", 64f }, { "BossWarden", 32f * 240f / 108f }, { "BossKing", 32f * 240f / 132f },
        { "BossMatriarch", 32f * 240f / 144f }, { "BossLibrarian", 64f }, { "BossMirror", 32f * 240f / 132f },
    };

    private static MusicDirector instance;

    private readonly List<Loop> playing = new();
    private Loop track, air, ember;
    private Place place;
    private string fight;
    private float quietUntil;
    private PlayerHealth player;
    private bool foes;
    private float lookAt, foesUntil;

    public static string Now => instance == null || instance.track == null ? "nothing" : $"{instance.track.Name} {instance.track.Level:0.00}, air {(instance.air == null ? "none" : instance.air.Name)}, ember {(instance.ember == null ? 0f : instance.ember.Level):0.00}";

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (instance != null) return;
        instance = new GameObject("Music Director").AddComponent<MusicDirector>();
        DontDestroyOnLoad(instance.gameObject);
    }

    public static void Fight(string name) {
        if (instance == null) return;
        instance.fight = name;
        instance.quietUntil = 0f;
        instance.Choose(0.6f);
    }

    // A breath of silence after the last blow, then the region comes back.
    public static void FightOver() {
        SoundManager.Play(SoundId.BossDown);
        if (instance == null) return;
        instance.fight = null;
        instance.quietUntil = Time.unscaledTime + 5f;
        instance.Swap(ref instance.track, null, 0f, 1f, 2f);
        instance.Swap(ref instance.ember, null, 0f, 1f, 1f);
    }

    // The track goes, the place stays: whoever won knows it before the gate opens.
    public static void Silence(float fade) {
        if (instance?.track != null) instance.track.FadeTo(0f, fade, false);
    }

    // A hole in the music, for a moment that has to be quiet: 12 dB down, and back.
    public static void Dip() => dipAt = Time.unscaledTime;

    private static float dipAt = -9f;
    private static float Dipped {
        get {
            float t = Time.unscaledTime - dipAt;
            return t < 0.05f ? Mathf.Lerp(1f, 0.25f, t / 0.05f) : t < 0.45f ? 0.25f : Mathf.Lerp(0.25f, 1f, (t - 0.45f) / 0.5f);
        }
    }

    private void Awake() => SceneManager.sceneLoaded += Arrived;
    private void OnDestroy() => SceneManager.sceneLoaded -= Arrived;
    private void Start() => Arrived(SceneManager.GetActiveScene(), LoadSceneMode.Single);

    private void Arrived(Scene scene, LoadSceneMode mode) {
        if (mode == LoadSceneMode.Additive) return;
        // Dying in a fight reloads the scene, so this also ends the fight.
        fight = null;
        quietUntil = 0f;
        places.TryGetValue(scene.name, out place);
        Choose(2.5f);
    }

    private void Choose(float fade) {
        if (SoundManager.Instance == null) return;

        string want = fight ?? place.track;
        if (track == null || track.Name != want) {
            Swap(ref track, want, loops.TryGetValue(want ?? "", out float l) ? l : place.danger ? 80f + Hush : 80f, 1f, fade);
            // Started on the same beat as its region and kept silent, so it is always in time.
            Swap(ref ember, fight == null && place.danger ? "Ember" : null, EmberLoop, 0f, 1f);
        }

        if (air == null || air.Name != place.air) Swap(ref air, place.air, AirLoop, 1f, fade, true);
    }

    private void Swap(ref Loop slot, string name, float length, float level, float fade, bool effect = false) {
        if (slot != null) slot.FadeTo(0f, fade, true);
        slot = null;
        if (string.IsNullOrEmpty(name)) return;

        AudioClip clip = Resources.Load<AudioClip>("Music/" + name);
        if (clip == null) { Debug.LogWarning($"[MusicDirector] No track called '{name}'.", this); return; }

        slot = new Loop(gameObject, clip, length, effect ? SoundManager.Instance.SfxGroup : SoundManager.Instance.MusicGroup);
        slot.FadeTo(level, fade, false);
        playing.Add(slot);
    }

    private void Update() {
        if (quietUntil > 0f && Time.unscaledTime > quietUntil) { quietUntil = 0f; Choose(3f); }

        if (ember != null) {
            if (player == null) player = FindFirstObjectByType<PlayerHealth>();
            bool low = player != null && player.CurrentHP > 0 && player.CurrentStabilityState == StabilityState.Low && FoesNear();
            ember.FadeTo(low ? 0.68f : 0f, low ? 0.8f : 2.5f, false);
        }

        for (int i = playing.Count - 1; i >= 0; i--)
            if (!playing[i].Tick()) playing.RemoveAt(i);
    }

    // Looked up twice a second, and it stays a moment after the last one fell, so it does not flicker between two foes.
    private bool FoesNear() {
        if (Time.unscaledTime < lookAt) return foes;
        lookAt = Time.unscaledTime + 0.5f;
        Vector2 at = player.transform.position;
        Weigher her = FindFirstObjectByType<Weigher>();
        if (her != null && her.Fighting) return foes = false;
        foreach (EnemyState foe in FindObjectsByType<EnemyState>(FindObjectsSortMode.None))
            if (!foe.IsDead && Mathf.Abs(foe.transform.position.x - at.x) < 16f && Mathf.Abs(foe.transform.position.y - at.y) < 9f) { foesUntil = Time.unscaledTime + 3f; break; }
        return foes = Time.unscaledTime < foesUntil;
    }

    // Two sources taking turns, booked on the audio clock so a slow frame cannot break the beat.
    private class Loop {
        public readonly string Name;
        public float Level { get; private set; }

        private readonly AudioSource[] pair = new AudioSource[2];
        private readonly float length;
        private double nextAt;
        private int turn;
        private float target, speed;
        private bool ending;
        private readonly float loudest;
        private readonly bool tune;

        public Loop(GameObject on, AudioClip clip, float length, UnityEngine.Audio.AudioMixerGroup group) {
            Name = clip.name;
            this.length = length;
            tune = group == SoundManager.Instance.MusicGroup;
            loudest = group == SoundManager.Instance.MusicGroup ? MusicVolume : 1f;
            for (int i = 0; i < 2; i++) {
                pair[i] = on.AddComponent<AudioSource>();
                pair[i].playOnAwake = false;
                pair[i].clip = clip;
                pair[i].outputAudioMixerGroup = group;
                pair[i].volume = 0f;
                pair[i].priority = 0;
            }
            nextAt = AudioSettings.dspTime + 0.25;
            Book();
        }

        private void Book() {
            pair[turn].PlayScheduled(nextAt);
            nextAt += length;
            turn = 1 - turn;
        }

        public void FadeTo(float level, float seconds, bool end) {
            target = level;
            speed = 1f / Mathf.Max(0.05f, seconds);
            ending |= end;
        }

        public bool Tick() {
            Level = Mathf.MoveTowards(Level, target, speed * Time.unscaledDeltaTime);
            // An ear hears equal steps in power, not in volume.
            foreach (AudioSource s in pair) s.volume = Level * Level * loudest * (tune ? Dipped : 1f);

            if (ending && Level <= 0f) {
                foreach (AudioSource s in pair) Destroy(s);
                return false;
            }

            // Booked only once the other one has finished ringing: a source plays one round at a time.
            if (AudioSettings.dspTime > nextAt - length + Tail + 1f) Book();
            return true;
        }
    }
}

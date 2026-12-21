using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using static PlayerState;

// Echo of your last life: a ghost that replays your path from the last respawn to where you died.
//
// When you die with lumens, the echo starts walking the moment you respawn. Break your shade
// before the echo reaches it and you win a bonus on top of your lumens. A race against
// yourself, every death, with no menu: speedrunners get it for free, everyone else gets a
// reason to play the same stretch better.
//
// Kept in memory only: quitting the game ends the race. Spawns itself, like GamepadSupport.
public class RunEcho : MonoBehaviour {
    private struct Sample {
        public float time;
        public string scene;
        public Vector2 position;
        public Sprite sprite;
        public bool flip;
    }

    // Seconds between samples. The ghost blends between them, so this can stay coarse.
    private const float SampleInterval = 0.05f;
    // About ten minutes; a longer life simply stops recording its tail.
    private const int MaxSamples = 12000;
    // Share of the dropped lumens paid on top when you beat your echo.
    private const float BonusShare = 0.25f;

    private static readonly Color GhostTint = new Color(0.6f, 0.85f, 1f, 0.45f);

    public static RunEcho Instance { get; private set; }

    private List<Sample> recording = new();
    private List<Sample> echo = new();

    private float lifeClock;
    private float nextSample;

    private bool awaitingRespawn;
    private bool racing;
    private float raceClock;

    private PlayerMovement player;
    private SpriteRenderer playerSprite;
    private PlayerState playerState;

    private GameObject ghost;
    private SpriteRenderer ghostSprite;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (Instance != null) return;
        var go = new GameObject("RunEcho");
        DontDestroyOnLoad(go);
        Instance = go.AddComponent<RunEcho>();
    }

    // Called by GameManager.PlayerDied, after the shade is dropped.
    public static void OnDeath(bool droppedShade) {
        if (Instance == null) return;
        Instance.EndLife(droppedShade);
    }

    // Called by GameManager.CollectShade, before the record is cleared.
    public static void OnShadeCollected(int droppedLumens) {
        if (Instance == null) return;
        Instance.ShadeCollected(droppedLumens);
    }

    private void EndLife(bool droppedShade) {
        StopRace();

        // A shade with nothing to race to is not a race.
        if (droppedShade && recording.Count > 1) {
            (echo, recording) = (recording, echo);
            awaitingRespawn = true;
        }

        recording.Clear();
        lifeClock = 0f;
        nextSample = 0f;
    }

    private void ShadeCollected(int droppedLumens) {
        if (!racing) return;

        bool won = raceClock < echo[echo.Count - 1].time;
        StopRace();

        if (!won || GameManager.Instance == null) return;

        int bonus = Mathf.Max(1, Mathf.CeilToInt(droppedLumens * BonusShare));
        GameManager.Instance.AddLumens(bonus);
        Toast.Show($"You beat your echo  +{bonus}", 3f, GhostTint * 1.6f);
    }

    private void Update() {
        // Loading screens and death fades are not part of either life.
        if (GameManager.Instance == null || GameManager.Instance.IsLoading) return;

        // Back on the menu, any life and race belong to a run that is no longer playing.
        if (SceneManager.GetActiveScene().name == "MainMenu") {
            StopRace();
            recording.Clear();
            lifeClock = 0f;
            nextSample = 0f;
            return;
        }

        FindPlayer();
        if (player == null) return;
        if (playerState != null && playerState.CurrentState == PlayerStateType.Dead) return;

        if (awaitingRespawn) {
            awaitingRespawn = false;
            racing = true;
            raceClock = 0f;
        }

        Record();
        if (racing) Replay();
    }

    private void FindPlayer() {
        if (player != null) return;

        player = FindFirstObjectByType<PlayerMovement>();
        if (player == null) return;

        playerSprite = player.GetComponent<SpriteRenderer>();
        playerState = player.GetComponentInParent<PlayerState>();
    }

    private void Record() {
        lifeClock += Time.deltaTime;
        if (lifeClock < nextSample || recording.Count >= MaxSamples) return;
        nextSample = lifeClock + SampleInterval;

        recording.Add(new Sample {
            time = lifeClock,
            scene = SceneManager.GetActiveScene().name,
            position = player.transform.position,
            sprite = playerSprite != null ? playerSprite.sprite : null,
            flip = playerSprite != null && playerSprite.flipX,
        });
    }

    private void Replay() {
        raceClock += Time.deltaTime;

        Sample last = echo[echo.Count - 1];
        if (raceClock >= last.time) {
            // The echo got there first: say so once, then let it fade.
            Toast.Show("Your echo reached your shade first", 2.5f, GhostTint * 1.6f);
            StopRace();
            return;
        }

        int i = FindIndex(raceClock);
        Sample a = echo[i];
        Sample b = echo[Mathf.Min(i + 1, echo.Count - 1)];

        bool here = a.scene == SceneManager.GetActiveScene().name;
        EnsureGhost();
        ghost.SetActive(here);
        if (!here) return;

        float span = b.time - a.time;
        float k = span > 0f && a.scene == b.scene ? Mathf.Clamp01((raceClock - a.time) / span) : 0f;
        ghost.transform.position = Vector2.Lerp(a.position, b.position, k);
        ghostSprite.sprite = a.sprite;
        ghostSprite.flipX = a.flip;

        if (playerSprite != null) {
            ghostSprite.sortingLayerID = playerSprite.sortingLayerID;
            ghostSprite.sortingOrder = playerSprite.sortingOrder - 1;
        }
    }

    // Binary search: samples are in time order.
    private int FindIndex(float t) {
        int lo = 0, hi = echo.Count - 1;
        while (lo < hi) {
            int mid = (lo + hi + 1) / 2;
            if (echo[mid].time <= t) lo = mid;
            else hi = mid - 1;
        }
        return lo;
    }

    private void EnsureGhost() {
        if (ghost != null) return;

        ghost = new GameObject("Echo");
        DontDestroyOnLoad(ghost);

        ghostSprite = ghost.AddComponent<SpriteRenderer>();
        ghostSprite.color = GhostTint;

        // Its own faint light, so it reads in the darkest rooms.
        Light2D glow = ghost.AddComponent<Light2D>();
        glow.lightType = Light2D.LightType.Point;
        glow.color = GhostTint;
        glow.intensity = 1.2f;
        glow.pointLightInnerRadius = 0f;
        glow.pointLightOuterRadius = 2.5f;
    }

    private void StopRace() {
        racing = false;
        awaitingRespawn = false;
        if (ghost != null) ghost.SetActive(false);
    }
}

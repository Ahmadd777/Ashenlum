using UnityEngine;
using UnityEngine.SceneManagement;
using static PlayerHealth;
using static PlayerState;

// The King of Light watches how you play and answers it, so two players get two different worlds.
//
//  - Stay near death too long and he sends the Light Hunter (LightHunter.cs): it follows you
//    through walls and between rooms, cannot be killed, and only a rest point sends it away.
//    The stability system rewards low light; this puts a clock on it.
//  - Play it safe for a long time and he grows wary: enemies wake with a Light Ward that
//    swallows the first hit (EnemyHealth). Caution still works, it just costs more.
//
// Spawns itself, like RunEcho. Tuning lives here as fields with defaults; nothing is saved,
// so a fresh session starts with a calm King.
public class KingWatch : MonoBehaviour {
    public static KingWatch Instance { get; private set; }

    // Seconds at Ember light (below 33%) before the Hunter comes. Healing above it resets the clock.
    private const float HunterAfter = 40f;
    // How quickly "how safely do you play" follows you. Larger is slower to change.
    private const float WarinessTimeConstant = 90f;
    // Share of recent time spent at full light (above 66%) that makes the King wary.
    private const float WaryAbove = 0.85f;
    private const float CalmBelow = 0.6f;

    private float lowClock;
    private float highShare = 0.5f;

    private LightHunter hunter;

    // Read by EnemyHealth when an enemy wakes.
    public static bool Wary { get; private set; }
    public static bool Hunting => Instance != null && Instance.hunter != null && Instance.hunter.isActiveAndEnabled;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (Instance != null) return;
        var go = new GameObject("KingWatch");
        DontDestroyOnLoad(go);
        Instance = go.AddComponent<KingWatch>();
    }

    private void Update() {
        if (GameManager.Instance == null || GameManager.Instance.IsLoading) return;

        if (SceneManager.GetActiveScene().name == "MainMenu") {
            ResetMood();
            return;
        }

        PlayerHealth health = FindFirstObjectByType<PlayerHealth>();
        if (health == null) return;

        PlayerState state = health.GetComponent<PlayerState>();
        if (state != null && state.CurrentState == PlayerStateType.Dead) {
            // Death answers the King too: the Hunter has what it came for.
            SendHunterAway(null);
            lowClock = 0f;
            return;
        }

        // A rest point is the only shelter from the Hunter.
        if (CheckPoint.Resting) {
            SendHunterAway("The Hunter loses your trail");
            lowClock = 0f;
        }

        // He hears of the bird only when the first of his own has fallen. Before that his words mean nothing to anybody.
        if (GameManager.Instance.activeRun == null || !GameManager.Instance.activeRun.defeatedBosses.Contains("Weigher")) {
            ResetMood();
            return;
        }

        StabilityState stability = health.CurrentStabilityState;
        TickHunter(stability, health);
        TickWariness(stability);
    }

    private void TickHunter(StabilityState stability, PlayerHealth health) {
        if (Hunting) return;

        // On the needle everybody is at one point of life all the time, and that is hard enough.
        lowClock = stability == StabilityState.Low && SwiftRoad.Here == null ? lowClock + Time.deltaTime : 0f;
        if (lowClock < HunterAfter) return;

        lowClock = 0f;
        if (hunter == null) hunter = LightHunter.Create();
        hunter.Begin(health.transform);
        Toast.Show("The King has sent his Hunter", 3f, new Color(1f, 0.85f, 0.5f));
    }

    private void TickWariness(StabilityState stability) {
        float atHigh = stability == StabilityState.High ? 1f : 0f;
        highShare = Mathf.Lerp(highShare, atHigh, Time.deltaTime / WarinessTimeConstant);

        if (!Wary && highShare > WaryAbove) {
            Wary = true;
            Toast.Show("The King grows wary of you", 3f, new Color(0.7f, 0.85f, 1f));
        }
        else if (Wary && highShare < CalmBelow) {
            Wary = false;
        }
    }

    private void SendHunterAway(string message) {
        if (!Hunting) return;
        hunter.End();
        if (message != null) Toast.Show(message, 2.5f);
    }

    private void ResetMood() {
        SendHunterAway(null);
        lowClock = 0f;
        highShare = 0.5f;
        Wary = false;
    }
}

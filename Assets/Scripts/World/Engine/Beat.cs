using System;
using System.Collections;
using UnityEngine;

// The machine has one heart, and everything in it moves on that (Docs/study/WORLDS.md, the engine). Whoever moves on the beat asks here where it is;
// nobody keeps a clock of his own, so nothing can ever drift apart. The four blows are played from here as well: they are the drums of the region.
[DefaultExecutionOrder(-50)]
public class Beat : MonoBehaviour {
    [SerializeField] private float perMinute = 72f;
    [Tooltip("What is heard on one, two, three and four")] [SerializeField] private SoundId[] blows;

    private static Beat here;

    private float now, pace;

    // Counted from the start of the scene: 6.25 is a quarter past the seventh blow. The one of a bar is every fourth.
    public static bool Runs => here != null;
    public static float Now => here != null ? here.now : 0f;
    public static int Count => Mathf.FloorToInt(Now);
    public static int Step => Count & 3;
    public static float Seconds => here != null ? 60f / here.pace : 0.83f;
    // Seconds since the last blow, and until the next one.
    public static float Since => (Now - Count) * Seconds;
    public static float Until => (1f - (Now - Count)) * Seconds;
    public static event Action<int> Struck;

    private void Awake() { here = this; pace = perMinute; }
    private void OnDestroy() { if (here == this) here = null; }

    // The one who crows it awake can drive it. 0: as it always was.
    public static void Pace(float blowsPerMinute) { if (here != null) here.pace = blowsPerMinute > 0f ? blowsPerMinute : here.perMinute; }

    // For whoever acts on it: so many blows from now, or until a certain blow of the bar comes round again.
    public static IEnumerator Wait(int blows) { for (int to = Count + blows; Count < to;) yield return null; }
    public static IEnumerator Till(int step) { for (int from = Count; Count == from || Step != step;) yield return null; }

    private void FixedUpdate() {
        int was = Mathf.FloorToInt(now);
        now += Time.fixedDeltaTime * pace / 60f;
        int count = Mathf.FloorToInt(now);
        if (count == was) return;
        if (blows != null && blows.Length == 4) SoundManager.Play(blows[count & 3]);
        Struck?.Invoke(count & 3);
    }

    // How far something is between home (0) and out (1), if it is out on every '1' of the pattern. It leaves on the blow and takes so many seconds.
    // Thrown: slow at first and then stopped short, so whoever stands on it flies on.
    public static float Out(string pattern, float takes, bool thrown = false) {
        int n = pattern.Length, step = Count % n;
        float want = pattern[step] == '1' ? 1f : 0f, had = pattern[(step + n - 1) % n] == '1' ? 1f : 0f;
        if (want == had) return want;
        float t = Mathf.Clamp01(Since / takes);
        return Mathf.Lerp(had, want, thrown && want > had ? t * t : Mathf.SmoothStep(0f, 1f, t));
    }

    // Is it about to move? For the shiver before.
    public static bool Changes(string pattern) {
        int n = pattern.Length, step = Count % n;
        return pattern[step] != pattern[(step + 1) % n];
    }
}

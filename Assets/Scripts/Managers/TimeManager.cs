using System.Collections.Generic;
using UnityEngine;

public class TimeManager : MonoBehaviour {
    public static TimeManager Instance;

    private static readonly HashSet<Object> holders = new HashSet<Object>();

    // Short stops, and the real time at which each is over. Counted in Update, never by a coroutine: one that was begun inside a
    // physics step waits on the game's own clock, and after a pause (another window, the editor) it can wait on a stopped one for ever.
    private static readonly Dictionary<Object, float> until = new Dictionary<Object, float>();
    private static readonly List<Object> over = new List<Object>();

    void Awake() {
        if (Instance == null) {
            Instance = this;
            DontDestroyOnLoad(transform.root.gameObject);
        }
        else {
            Destroy(gameObject);
        }
    }

    // ── Freeze stack ──────────────────────────────────────────────────────────
    public static void Freeze(Object owner) {
        if (owner == null) return;
        holders.Add(owner);
        Apply();
    }

    public static void Release(Object owner) {
        if (owner == null) return;
        holders.Remove(owner);
        until.Remove(owner);
        Apply();
    }

    public static void ReleaseAll() {
        holders.Clear();
        until.Clear();
        Apply();
    }

    // Stops the game for so many real seconds and lets it go by itself.
    public static void Hold(Object owner, float seconds) {
        if (owner == null) return;
        until[owner] = Time.realtimeSinceStartup + seconds;
        Freeze(owner);
    }

    public static bool Holds(Object owner) => owner != null && holders.Contains(owner);

    private void Update() {
        if (until.Count == 0) return;
        over.Clear();
        foreach (var stop in until) if (stop.Key == null || Time.realtimeSinceStartup >= stop.Value) over.Add(stop.Key);
        foreach (Object owner in over) {
            until.Remove(owner);
            holders.Remove(owner);
        }
        if (over.Count > 0) Apply();
    }

    private static void Apply() {
        // Drop anything Unity has destroyed since it registered.
        holders.RemoveWhere(o => o == null);
        Time.timeScale = holders.Count > 0 ? 0f : 1f;
    }

    // ── Hitstop ───────────────────────────────────────────────────────────────
    // A new one takes the place of the one before.
    public void HitStop(float duration) => Hold(this, duration);

    private void OnDisable() => Release(this);
}

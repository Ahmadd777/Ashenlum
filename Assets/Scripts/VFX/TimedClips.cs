using System;
using UnityEngine;

// Plays pictures that each stand for their own time. The pauses are what makes somebody look alive, and equal times kill them.
public class TimedClips : MonoBehaviour {
    [Serializable]
    public struct Clip {
        public string name;
        public bool loop;
        public Sprite[] frames;
        public int[] ms;
    }

    [SerializeField] private SpriteRenderer target;
    [SerializeField] private Clip[] clips;
    [SerializeField] private string first;

    private int now = -1, frame;
    private float left;

    public string Playing => now < 0 ? "" : clips[now].name;
    public bool Done { get; private set; }

    private void Awake() {
        if (now < 0 && !string.IsNullOrEmpty(first)) Play(first);
    }

    public void Play(string clip) {
        if (Playing == clip && !Done) return;
        for (int i = 0; i < clips.Length; i++) {
            if (clips[i].name != clip) continue;
            now = i;
            frame = 0;
            Done = false;
            left = clips[i].ms[0] * 0.001f;
            target.sprite = clips[i].frames[0];
            return;
        }
        Debug.LogError($"[TimedClips] '{name}' has no clip '{clip}'.", this);
    }

    // From so many seconds into it, also when it is the one that plays.
    public void Play(string clip, float from) {
        Done = true;
        Play(clip);
        left -= from;
    }

    private void Update() {
        if (now < 0 || Done) return;
        Clip c = clips[now];
        left -= Time.deltaTime;
        while (left <= 0f) {
            if (frame + 1 < c.frames.Length) frame++;
            else if (c.loop) frame = 0;
            else { Done = true; return; }
            left += Mathf.Max(1, c.ms[frame]) * 0.001f;
            target.sprite = c.frames[frame];
        }
    }
}

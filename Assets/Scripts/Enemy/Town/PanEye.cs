using System;
using System.Collections.Generic;
using UnityEngine;

// The eye that opens on the front of the pan, under his feet, when the Weigher knows what he always does (Docs/Studio/Design/05_minds.md, b2).
// It looks to where her shadow will go, goes along with it, and shuts when she has come down. A plain fall never has one.
public class PanEye : MonoBehaviour {
    [Serializable]
    public class Clip {
        public string name;
        public bool loop;
        public Sprite[] frames;
        public float[] times;
    }

    // In front of the pan, which is 3.
    private const int Order = 5;

    private Transform pan;
    private SpriteRenderer picture;
    private readonly Dictionary<string, Clip> clips = new();
    private Clip now;
    private float clock, x, top, copied;
    private int n;
    private bool shutting;

    public static PanEye Make(Clip[] drawn) {
        var eye = new GameObject("Eye in the shadow").AddComponent<PanEye>();
        eye.picture = eye.gameObject.AddComponent<SpriteRenderer>();
        eye.picture.sharedMaterial = PixelWorld.Plain;
        eye.picture.sortingOrder = Order;
        foreach (Clip c in drawn != null && drawn.Length > 0 ? drawn : Plain()) eye.clips[c.name] = c;
        eye.Hide();
        return eye;
    }

    // way: where she will go. over: to the other pan.
    public void Open(float at, float high, float way, bool over) {
        x = at;
        top = high;
        pan = null;
        shutting = false;
        picture.enabled = true;
        // Before a step it looks at him, and turns in the frame in which the shadow leaves. Over the gap it says so at once.
        Play("open", !over ? "up" : way < 0f ? "far_left" : "far_right");
    }

    public void Go(float way) => Play(way < 0f ? "go_left" : "go_right");

    public void Lie(float at, float high, bool there, bool settled) {
        x = at;
        top = high;
        if (settled) Play("still");
        else if (there && now?.name != "ahead") Play("there", "ahead");
    }

    // She is down, and the pan sinks under her with the eye on it. Who was not fooled gets no more of it.
    public void Shut(bool fooled, Transform on) {
        pan = on;
        shutting = true;
        Play(fooled ? "fooled" : "gone");
    }

    public void Ride(Transform on) => pan = on;

    public void Hide() {
        picture.enabled = false;
        now = null;
        next = null;
    }

    private string next;
    private void Play(string clip, string then = null) {
        if (now != null && now.name == clip) return;
        next = then;
        if (!clips.TryGetValue(clip, out Clip c)) return;
        now = c;
        n = 0;
        clock = 0f;
        picture.sprite = c.frames[0];
    }

    private void LateUpdate() {
        if (!picture.enabled || now == null) return;
        // On whole dots, or it swims on the boards.
        transform.position = new Vector3(Mathf.Round(x * 16f) / 16f, pan != null ? pan.position.y : top, 0f);
        if (now.name.StartsWith("go_") && Time.time >= copied) {
            copied = Time.time + 0.03f;
            Afterimage.Of(picture, new Color(1f, 1f, 1f, 0.6f));
        }
        clock += Time.deltaTime;
        // No time: that picture is held.
        while (now.times[n] > 0f && clock >= now.times[n]) {
            clock -= now.times[n];
            if (n + 1 < now.frames.Length) n++;
            else if (now.loop) n = 0;
            else if (next != null) { Play(next); return; }
            else if (shutting) { Hide(); return; }
            else { clock = 0f; break; }
        }
        picture.sprite = now.frames[n];
    }

    // Until it is drawn: a golden eye in two colours, made here.
    private static Clip[] Plain() {
        Sprite slit = Lens(2f, 0f), half = Lens(5f, 0f), open = Lens(8f, 0f), left = Lens(8f, -11f), right = Lens(8f, 11f);
        return new[] {
            One("open", 0.05f, slit, half), One("up", 1f, open), One("far_left", 1f, left), One("far_right", 1f, right),
            One("go_left", 1f, Lens(4f, -14f)), One("go_right", 1f, Lens(4f, 14f)), One("there", 1f, open), One("still", 1f, half),
            One("fooled", 0.13f, half, slit, slit), One("ahead", 1f, open), One("gone", 0.02f, half, slit)
        };
    }

    private static Clip One(string name, float each, params Sprite[] frames) {
        var times = new float[frames.Length];
        Array.Fill(times, each);
        return new Clip { name = name, frames = frames, times = times };
    }

    private static Sprite Lens(float high, float pupil) {
        const int w = 46, h = 22;
        var t = new Texture2D(w, h, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
        Color32 ink = new(14, 11, 18, 255), gold = new(255, 211, 92, 255), none = new(0, 0, 0, 0);
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++) {
                float u = i + 0.5f - w * 0.5f, v = j + 0.5f - h * 0.5f, lid = high * (1f - u * u / 441f);
                bool inside = Mathf.Abs(v) < lid, rim = Mathf.Abs(v) < lid + 2f && Mathf.Abs(u) < 23f;
                bool black = (u - pupil) * (u - pupil) + v * v < 14f;
                t.SetPixel(i, j, inside && !black ? gold : inside || rim ? ink : none);
            }
        t.Apply();
        return Sprite.Create(t, new Rect(0, 0, w, h), new Vector2(0.5f, 1.45f), 16f);
    }
}

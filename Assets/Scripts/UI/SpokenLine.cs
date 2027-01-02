using TMPro;
using UnityEngine;

// One line over somebody's head in the middle of a fight. No box, no key: he keeps the control.
public class SpokenLine : MonoBehaviour {
    private const float Syllable = 0.2f, Margin = 1.5f;
    private static SpokenLine now;

    private Transform who;
    private KeyRow row;
    private Vector3 began;
    private SoundId voice;
    private float until, shown, nextSound, line;
    private int syllables;

    public static void Over(Transform who, float high, string text, float seconds, SoundId voice) {
        if (now != null) Destroy(now.gameObject);
        now = new GameObject("Spoken line").AddComponent<SpokenLine>();
        var words = new GameObject("Words").AddComponent<TextMeshPro>();
        words.transform.SetParent(now.transform, false);
        words.rectTransform.sizeDelta = new Vector2(30f, 2f);
        words.alignment = TextAlignmentOptions.Left;
        words.sortingOrder = 60;
        now.who = who;
        now.voice = voice;
        now.until = Time.time + seconds;
        now.syllables = Mathf.Clamp(text.Length / 4, 1, 8);
        now.row = new KeyRow(now.transform, words, 0);
        now.row.Lay("", text, (Vector2)who.position + Vector2.up * high, false);
        now.row.Fade(0f);
        now.began = who.position;
        now.line = who.position.y + high;
    }

    public static void End() {
        if (now != null) now.until = Mathf.Min(now.until, Time.time);
    }

    private void Update() {
        bool over = who == null || Time.time >= until;
        shown = Mathf.MoveTowards(shown, over ? 0f : 1f, Time.deltaTime * 6f);
        row.Fade(shown);
        if (over) {
            if (shown <= 0f) Destroy(gameObject);
            return;
        }
        // With her, in whole dots, or its letters lose their edges.
        Vector3 off = who.position - began;
        // Her pan may lift her so high that the line would leave the picture.
        Camera eye = Camera.allCamerasCount > 0 ? Camera.allCameras[0] : null;
        if (eye != null) off.y = Mathf.Min(off.y, eye.transform.position.y + eye.orthographicSize - Margin - line);
        transform.position = new Vector3(Mathf.Round(off.x * 16f) / 16f, Mathf.Round(off.y * 16f) / 16f, 0f);
        if (syllables == 0 || Time.time < nextSound) return;
        syllables--;
        nextSound = Time.time + Syllable;
        SoundManager.Play(voice);
    }
}

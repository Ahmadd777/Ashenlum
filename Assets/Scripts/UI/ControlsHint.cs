using System.Collections.Generic;
using TMPro;
using UnityEngine;

// The key hints at the start of a new game. Fades as the player walks off and is gone for good
// once they are far enough.
public class ControlsHint : MonoBehaviour {
    [SerializeField] private float fadeStart = 3f;
    [SerializeField] private float fadeEnd = 9f;

    private Transform player;
    private readonly List<(SpriteRenderer sr, float a)> sprites = new();
    private readonly List<(TMP_Text text, float a)> texts = new();

    private void Start() {
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        if (run == null || !run.freshRun) { gameObject.SetActive(false); return; }

        foreach (SpriteRenderer sr in GetComponentsInChildren<SpriteRenderer>()) sprites.Add((sr, sr.color.a));
        foreach (TMP_Text t in GetComponentsInChildren<TMP_Text>()) texts.Add((t, t.color.a));
    }

    private void Update() {
        if (player == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            player = p.transform;
        }

        float dist = Vector2.Distance(player.position, transform.position);

        if (dist >= fadeEnd) {
            GameManager.Instance.activeRun.freshRun = false;
            gameObject.SetActive(false);
            return;
        }

        float k = 1f - Mathf.InverseLerp(fadeStart, fadeEnd, dist);

        foreach (var (sr, a) in sprites) { Color c = sr.color; c.a = a * k; sr.color = c; }
        foreach (var (t, a) in texts) { Color c = t.color; c.a = a * k; t.color = c; }
    }
}

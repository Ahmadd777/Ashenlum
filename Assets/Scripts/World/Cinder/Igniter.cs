using System;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A cold furnace eye. The Light Bolt wakes it for good, and everything that carries its id with it.
public class Igniter : MonoBehaviour, IBurnable {
    [SerializeField] private string igniterId;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Sprite burning;
    [SerializeField] private Light2D glow;
    [SerializeField] private float brightness = 1.6f;

    public static event Action Lit;

    private bool lit;
    private float since = 10f;

    // Several ids, separated by spaces: all of them must burn. None at all means it never slept.
    public static bool AllLit(string ids) {
        if (string.IsNullOrEmpty(ids)) return true;
        if (GameManager.Instance == null) return false;
        foreach (string id in ids.Split(' ')) if (!GameManager.Instance.HasSeenEvent(id)) return false;
        return true;
    }

    // Start, not Awake, so GameManager is up.
    private void Start() {
        if (string.IsNullOrEmpty(igniterId)) { Debug.LogError($"[Igniter] '{name}' has no id, so it cannot be saved.", this); return; }
        glow.intensity = 0f;
        if (AllLit(igniterId)) Show();
    }

    public void Burn() {
        if (lit || GameManager.Instance == null) return;
        GameManager.Instance.RegisterEvent(igniterId);
        since = 0f;
        Show();
        SoundManager.Play(SoundId.Ignite);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.5f, 1.2f, 2f);
        Lit?.Invoke();
    }

    private void Show() {
        lit = true;
        sprite.sprite = burning;
    }

    private void Update() {
        if (!lit) return;
        since += Time.deltaTime;
        // Flares when struck, then settles into a fire that is never quite still.
        glow.intensity = brightness * (0.85f + Mathf.PerlinNoise(Time.time * 3f, transform.position.x) * 0.3f + Mathf.Exp(-since * 3f) * 2f);
    }
}

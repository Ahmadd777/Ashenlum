using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A dead lamp that drinks health and burns for good. Paying makes the player weaker and so
// stronger, which is the whole game in one press. It never takes the last point, so no lamp can
// kill or lock anybody out.
public class HungryLamp : Interactable {
    // Everything a lamp wakes listens here, so a lamp does not need to know what it feeds.
    public static event Action<string> Fed;

    [SerializeField] private string lampId;
    [SerializeField] private int price = 30;
    [SerializeField] private string verb = "Feed the lamp";

    [Header("Look")]
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Light2D glow;
    [SerializeField] private Color dead = new Color(0.32f, 0.34f, 0.45f);
    [SerializeField] private float litIntensity = 1.7f;
    [SerializeField] private float litRadius = 10f;
    [SerializeField] private float lightTime = 0.6f;

    private bool lit;

    public static bool IsLit(string id) => GameManager.Instance != null && GameManager.Instance.HasSeenEvent(id);

    private void Start() {
        if (string.IsNullOrEmpty(lampId)) Debug.LogError($"[HungryLamp] '{name}' has no Lamp Id, so it cannot be saved.", this);
        lit = IsLit(lampId);
        Show(lit ? 1f : 0f);
    }

    protected override bool CanInteract => !lit;
    protected override string PromptVerb => $"{verb} ({price} health)";

    protected override void Interact() {
        PlayerHealth health = Player.GetComponentInParent<PlayerHealth>();
        if (health == null) return;

        lit = true;
        health.Drain(price);
        GameManager.Instance.RegisterEvent(lampId);
        SoundManager.Play(SoundId.LampFeed);
        StartCoroutine(Kindle());
        Fed?.Invoke(lampId);
    }

    private IEnumerator Kindle() {
        for (float t = 0f; t < lightTime; t += Time.deltaTime) {
            float k = t / lightTime;
            // Overshoots, the way a flame does when it catches.
            Show(k, 1f + Mathf.Sin(k * Mathf.PI) * 1.5f);
            yield return null;
        }
        Show(1f);
    }

    private void Show(float k, float flare = 1f) {
        if (sprite != null) sprite.color = Color.Lerp(dead, Color.white, k);
        if (glow == null) return;
        glow.intensity = litIntensity * k * flare;
        glow.pointLightOuterRadius = litRadius;
    }
}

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
    [Tooltip("Never brings him under this. 0: down to the last point")] [SerializeField] private int leaves;
    [Tooltip("What it takes from him when he has no more than that. Never the last point")] [SerializeField] private int fromLittle = 20;
    [SerializeField] private string verb = "Feed the lamp";

    [Header("Look")]
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Light2D glow;
    [SerializeField] private Color dead = new Color(0.32f, 0.34f, 0.45f);
    [SerializeField] private float litIntensity = 1.7f;
    [SerializeField] private float litRadius = 10f;
    [SerializeField] private float lightTime = 0.6f;

    [Header("What it gives back")]
    [SerializeField] private GameObject gift;
    [SerializeField] private int gifts;
    [SerializeField] private Vector2 giftFrom = new Vector2(0f, 2.5f);

    private bool lit;

    public static bool IsLit(string id) => GameManager.Instance != null && GameManager.Instance.HasSeenEvent(id);

    private void Start() {
        if (string.IsNullOrEmpty(lampId)) Debug.LogError($"[HungryLamp] '{name}' has no Lamp Id, so it cannot be saved.", this);
        lit = IsLit(lampId);
        Show(lit ? 1f : 0f);
    }

    protected override bool CanInteract => !lit;
    protected override string PromptVerb => Cost > 0 ? $"{verb} (you keep {Keeps} life)" : verb;
    protected override int LifePrice => Cost;

    // What is left, not what goes: a big number that goes sounded like all of it, and nobody dared.
    private int Keeps {
        get {
            PlayerHealth health = Player != null ? Player.GetComponentInParent<PlayerHealth>() : null;
            return health != null ? Mathf.Max(1, health.CurrentHP - Cost) : 0;
        }
    }

    private int Cost {
        get {
            PlayerHealth health = leaves > 0 && Player != null ? Player.GetComponentInParent<PlayerHealth>() : null;
            if (health == null) return price;
            int life = health.CurrentHP;
            return life > leaves ? Mathf.Min(price, life - leaves) : Mathf.Clamp(life - 1, 0, fromLittle);
        }
    }

    protected override void Interact() {
        PlayerHealth health = Player.GetComponentInParent<PlayerHealth>();
        if (health == null) return;

        lit = true;
        int cost = Cost;
        if (cost > 0) health.Drain(cost);
        GameManager.Instance.RegisterEvent(lampId);
        SoundManager.Play(SoundId.LampFeed);
        StartCoroutine(Kindle());
        Fed?.Invoke(lampId);
        if (gift != null) StartCoroutine(GiveBack());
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

    // One after the other, so it reads as thanks and not as something that broke.
    private IEnumerator GiveBack() {
        yield return new WaitForSeconds(lightTime);
        for (int i = 0; i < gifts; i++) {
            Vector2 beside = giftFrom + UnityEngine.Random.insideUnitCircle * 0.8f;
            Instantiate(gift, transform.position + (Vector3)beside, Quaternion.identity);
            yield return new WaitForSeconds(0.06f);
        }
    }

    private void Show(float k, float flare = 1f) {
        if (sprite != null) sprite.color = Color.Lerp(dead, Color.white, k);
        if (glow == null) return;
        glow.intensity = litIntensity * k * flare;
        glow.pointLightOuterRadius = litRadius;
    }
}

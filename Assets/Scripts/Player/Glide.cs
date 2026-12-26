using UnityEngine;
using static PlayerHealth;

// Jump held while falling: the cloak opens and he comes down slowly. Near death he weighs almost
// nothing and comes down slower still, so the longest crossings belong to whoever dares them.
[DisallowMultipleComponent]
public class Glide : MonoBehaviour {
    // By stability: steady, kindled, ember.
    [SerializeField] private Vector3 fallSpeed = new Vector3(5f, 4f, 2.8f);
    // A press this short is a jump and nothing else.
    [SerializeField] private float opensAfter = 0.05f;

    private PlayerMovement movement;
    private PlayerHealth health;
    private PlayerState state;
    private TrailRenderer trail;
    private float falling;

    public bool Gliding { get; private set; }

    // A stream of wind tells him every physics step where it goes. With his wings open he goes with it, up as well.
    private float blown = -1f;
    public Vector2 Wind { get; private set; }
    public bool InWind => Time.time - blown < 0.07f;
    public void Blow(Vector2 wind) {
        Wind = wind;
        blown = Time.time;
    }

    public float FallSpeed => health.CurrentStabilityState == StabilityState.High ? fallSpeed.x
        : health.CurrentStabilityState == StabilityState.Mid ? fallSpeed.y : fallSpeed.z;

    private void Awake() {
        movement = GetComponent<PlayerMovement>();
        health = GetComponentInParent<PlayerHealth>();
        state = GetComponentInParent<PlayerState>();
    }

    private void OnDisable() => Set(false);

    // PlayerMovement asks every frame, after it has ruled out dashes and walls.
    public bool Holds(bool jumpHeld) {
        bool can = jumpHeld && (movement.rb.linearVelocity.y < 0f || InWind) && movement.LastOnGroundTime <= 0f && !state.IsBusy
            && movement.MoveInput.y > -0.5f && GameManager.Instance != null && GameManager.Instance.activeRun.isGlideUnlocked;
        falling = can ? falling + Time.deltaTime : 0f;
        bool now = can && falling > opensAfter;
        if (now != Gliding) Set(now);
        return now;
    }

    private void Update() {
        // Landing, dashing or riding never reaches Holds again, so it is closed here as well.
        if (Gliding && (movement.LastOnGroundTime > 0f || state.IsDashing || movement.IsRiding)) Set(false);
    }

    private void Set(bool on) {
        if (Gliding == on) return;
        Gliding = on;
        if (on) SoundManager.Play(SoundId.Gust);
        // In dots his cloak itself is the wing.
        if (PixelWorld.Here) return;
        if (trail == null) {
            if (!on) return;
            trail = new GameObject("Glide trail").AddComponent<TrailRenderer>();
            trail.transform.SetParent(transform, false);
            trail.transform.localPosition = new Vector3(0f, 0.9f, 0f);
            trail.sharedMaterial = new Material(Shader.Find("Sprites/Default"));
            trail.time = 0.35f;
            trail.widthCurve = AnimationCurve.Linear(0f, 0.9f, 1f, 0f);
            trail.startColor = new Color(1f, 1f, 1f, 0.35f);
            trail.endColor = new Color(1f, 1f, 1f, 0f);
            trail.sortingOrder = 0;
        }
        trail.emitting = on;
    }
}

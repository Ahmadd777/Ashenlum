using System;
using UnityEngine;

// The water of the drowned street (Docs/study/WORLDS.md). It stands up to the roofs until somebody strikes a bell: then it sinks, the street
// comes up with everything that lived in it, and after a while the water comes back. He wades in it up to his chest, so it carries him up and
// down with it. What swims in it is worse than the water.
[RequireComponent(typeof(EdgeCollider2D))]
[DefaultExecutionOrder(-20)]
public class Tide : MonoBehaviour, ICarries {
    [SerializeField] private float high = 24f;
    [SerializeField] private float low = 6f;
    [Tooltip("How long the street stays dry")] [SerializeField] private float stays = 15f;
    [SerializeField] private float sinkTime = 1.9f;
    [SerializeField] private float riseTime = 6f;
    [Tooltip("So deep he stands in it")] [SerializeField] private float wade = 0.95f;
    [Tooltip("Deeper than this he is under water, which only happens where a roof holds him down")] [SerializeField] private float drowns = 3.2f;

    [Header("Parts")]
    [Tooltip("The picture: everything that goes up and down with it")] [SerializeField] private Transform water;
    [Tooltip("Bites whoever is under it")] [SerializeField] private Transform deep;
    [Tooltip("Where he is put back: the last dry place he stood on")] [SerializeField] private Transform dry;
    [SerializeField] private Transform[] slowly;
    [SerializeField] private float[] speeds;

    private static Tide here;
    private static bool held;

    private EdgeCollider2D skin;
    private PlayerMovement hero;
    private Rigidbody2D weight;
    private bool wasIn, begun;
    private enum Is { Full, Sinks, Out, Comes }

    private Is now = Is.Full;
    private float level, was, clock, from, extra, dryFor;

    public static bool Here => here != null;
    public static float Level => here != null ? here.level : -999f;
    public static float High => here != null ? here.high : 0f;
    public static float Low => here != null ? here.low : 0f;
    // The street is dry, or will be in a moment.
    public static bool Out => here != null && (here.now == Is.Sinks || here.now == Is.Out);
    public static bool Dry => here != null && here.now == Is.Out;
    // Somebody struck a bell.
    public static event Action Rung;

    public Vector2 Velocity => new(0f, (level - was) / Time.fixedDeltaTime);

    private void Awake() {
        here = this;
        held = false;
        skin = GetComponent<EdgeCollider2D>();
        level = was = high;
        dryFor = stays;
        Lay();
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) hero = p.GetComponent<PlayerMovement>();
        if (hero == null) return;
        dry.position = hero.transform.position;
        weight = hero.GetComponent<Rigidbody2D>();
    }

    private void OnDestroy() { if (here == this) here = null; }

    // Down with it. Struck again while the street is dry, it stays away longer.
    public static void Ring(float longer = 0f) {
        if (here == null) return;
        if (here.now == Is.Out) here.clock = 0f;
        else if (here.now != Is.Sinks) {
            here.from = here.level;
            here.Turn(Is.Sinks);
            SoundManager.Play(SoundId.WaterGoes);
        }
        here.extra = longer;
        Rung?.Invoke();
    }

    // Back at once: for whoever wants the street for himself.
    public static void Call() { if (Dry && !held) here.Comes(); }

    // A fight about the water: nobody else calls it back meanwhile.
    public static void Hold(bool on) => held = on;
    public static void Back() { if (Out) here.Comes(); }

    // In a fight the street stays dry for as long as the fight says. 0: as everywhere.
    public static void DryFor(float seconds) { if (here != null) here.dryFor = seconds > 0f ? seconds : here.stays; }

    private void Turn(Is to) { now = to; clock = 0f; }

    private void Comes() {
        Turn(Is.Comes);
        SoundManager.Play(SoundId.WaterComes);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(1.2f, 0.7f, 1.6f);
    }

    private void FixedUpdate() {
        // The low doors only open while the street is dry, so whoever comes in through one finds it dry.
        if (!begun && hero != null && hero.transform.position.y < high - 2f) { level = low; Turn(Is.Out); }
        begun = true;
        was = level;
        clock += Time.fixedDeltaTime;
        switch (now) {
            case Is.Sinks:
                level = Mathf.Lerp(from, low, Mathf.SmoothStep(0f, 1f, clock / sinkTime));
                if (clock >= sinkTime) Turn(Is.Out);
                break;
            case Is.Out:
                level = low;
                if (clock >= dryFor + extra) Comes();
                break;
            case Is.Comes:
                level = Mathf.Lerp(low, high, clock / riseTime);
                if (clock >= riseTime) Turn(Is.Full);
                break;
        }
        Lay();
        if (hero == null) return;
        float feet = hero.transform.position.y - 0.83f;
        bool wading = feet < level - 0.35f && feet > level - drowns;
        hero.Wade = wading ? 0.62f : 1f;
        bool wet = feet < level - 0.2f;
        // Down with it he only sinks; from a roof he splashes.
        if (wet && !wasIn && weight != null && weight.linearVelocity.y < -6f) {
            Splash.At(hero.transform.position.x, level, Mathf.Lerp(0.6f, 1f, -weight.linearVelocity.y / 20f));
            SoundManager.PlayFrom(SoundId.Splash, hero.transform.position);
        }
        wasIn = wet;
        // Dry is what the water never reaches: put back into the street he would drown again.
        if (hero.LastOnGroundTime > 0f && feet > high - 0.2f) dry.position = hero.transform.position;
    }

    private void Lay() {
        skin.offset = new Vector2(0f, level - wade - transform.position.y);
        // On the floor of the street it would only be in the way.
        skin.enabled = now != Is.Out;
        deep.position = new Vector3(deep.position.x, level - drowns, 0f);
    }

    private void LateUpdate() {
        const float dots = PixelWorld.DotsPerUnit;
        float y = Mathf.Round(level * dots) / dots;
        water.position = new Vector3(0f, y, 0f);
        // The light on it wanders, each line at its own pace.
        for (int i = 0; i < slowly.Length; i++) {
            Vector3 p = slowly[i].localPosition;
            p.x = Mathf.Round(Mathf.Repeat(Time.time * speeds[i], 8f) * dots) / dots - 8f;
            slowly[i].localPosition = p;
        }
    }
}

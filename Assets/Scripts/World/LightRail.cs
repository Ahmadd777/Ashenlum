using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A Light Rail: a streak of light on a wall or ceiling that only a player near death can ride.
// Dash into it at Ember light (below 33%) and RailRider carries you along it at speed.
//
// At higher light it is a faint shimmer, so players notice "something is there" long before
// they are brave enough to use it. Built from code (strip + a few glows), so placing one is:
// empty GameObject at the start, add LightRail, set End in the Inspector. The player's centre
// follows the line, so place it about half a body away from the wall or ceiling it lights.
public class LightRail : MonoBehaviour {
    // Every rail in the loaded scenes, so the rider can find one without physics layers.
    public static readonly List<LightRail> All = new();

    [Tooltip("Where the rail ends, relative to this object.")]
    [SerializeField] private Vector2 end = new Vector2(8f, 0f);
    [SerializeField] private float rideSpeed = 30f;
    // How close to the line the player must be when he dashes for the rail to catch him.
    [SerializeField] private float catchRadius = 1.4f;

    [Header("Look")]
    [SerializeField] private Color tint = new Color(1f, 0.75f, 0.35f);
    [SerializeField] private float thickness = 0.12f;
    // Seen at higher light: a hint, not an invitation.
    [SerializeField] private float dormantAlpha = 0.12f;
    [SerializeField] private float glowIntensity = 2f;
    // One glow per this many units of rail, so a long rail is not one huge light.
    [SerializeField] private float glowSpacing = 3f;
    // How fast the rail wakes and sleeps as the player's light changes.
    [SerializeField] private float fadeSpeed = 4f;

    private static Sprite strip;
    private SpriteRenderer sprite;
    private readonly List<Light2D> glows = new();
    private float awake;
    private float pulse;

    public float RideSpeed => rideSpeed;
    public Vector2 StartPoint => transform.position;
    public Vector2 EndPoint => (Vector2)transform.position + end;
    public Vector2 Direction => end.sqrMagnitude > 0f ? end.normalized : Vector2.right;
    public float Length => end.magnitude;

    // Set by RailRider each frame: is the player at Ember light right now.
    public static bool PlayerAtEmber { get; set; }

    private void OnEnable() => All.Add(this);
    private void OnDisable() => All.Remove(this);

    private void Start() => Build();

    private void Build() {
        var stripGo = new GameObject("Strip");
        stripGo.transform.SetParent(transform, false);
        stripGo.transform.localPosition = end * 0.5f;
        stripGo.transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(end.y, end.x) * Mathf.Rad2Deg);
        stripGo.transform.localScale = new Vector3(Length, thickness, 1f);

        sprite = stripGo.AddComponent<SpriteRenderer>();
        sprite.sprite = Strip();
        sprite.sortingOrder = 40;

        int count = Mathf.Max(1, Mathf.CeilToInt(Length / Mathf.Max(0.5f, glowSpacing)));
        for (int i = 0; i < count; i++) {
            var glowGo = new GameObject("Glow");
            glowGo.transform.SetParent(transform, false);
            glowGo.transform.localPosition = end * ((i + 0.5f) / count);

            Light2D glow = glowGo.AddComponent<Light2D>();
            glow.lightType = Light2D.LightType.Point;
            glow.color = tint;
            glow.pointLightInnerRadius = 0f;
            glow.pointLightOuterRadius = glowSpacing * 0.8f;
            glows.Add(glow);
        }

        Apply();
    }

    private static Sprite Strip() {
        if (strip != null) return strip;
        strip = Sprite.Create(Texture2D.whiteTexture, new Rect(0, 0, 4, 4), new Vector2(0.5f, 0.5f), 4f);
        strip.name = "LightRailStrip";
        return strip;
    }

    private void Update() {
        awake = Mathf.MoveTowards(awake, PlayerAtEmber ? 1f : 0f, fadeSpeed * Time.deltaTime);
        pulse += Time.deltaTime;
        Apply();
    }

    private void Apply() {
        if (sprite == null) return;

        float shimmer = 0.85f + 0.15f * Mathf.Sin(pulse * 6f);
        Color c = tint;
        c.a = Mathf.Lerp(dormantAlpha, 1f, awake) * shimmer;
        sprite.color = c;

        foreach (Light2D glow in glows)
            glow.intensity = glowIntensity * awake * shimmer;
    }

    // Distance along the rail (0..Length) of the point closest to p, and how far p is from it.
    public float Project(Vector2 p, out float distance) {
        float t = Mathf.Clamp(Vector2.Dot(p - StartPoint, Direction), 0f, Length);
        distance = Vector2.Distance(p, StartPoint + Direction * t);
        return t;
    }

    public bool Catches(Vector2 p) {
        Project(p, out float distance);
        return distance <= catchRadius;
    }

    public Vector2 PointAt(float t) => StartPoint + Direction * t;

    private void OnDrawGizmos() {
        Gizmos.color = tint;
        Gizmos.DrawLine(transform.position, EndPoint);
        Gizmos.DrawWireSphere(EndPoint, 0.2f);
    }

    private void OnDrawGizmosSelected() {
        // The catch zone, so level design can see how forgiving the entry is.
        Gizmos.color = new Color(tint.r, tint.g, tint.b, 0.3f);
        Gizmos.DrawWireSphere(transform.position, catchRadius);
        Gizmos.DrawWireSphere(EndPoint, catchRadius);
    }
}

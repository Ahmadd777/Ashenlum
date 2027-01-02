using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A short strip of fire left on the floor by an Ember-tier swing (EmberForm spawns it).
// Burns whatever stands in it every tick, then burns down. Small flames in the dots of the world, made from code.
public class BurningGround : MonoBehaviour {
    private const int Dots = 16, High = 7, Looks = 4, Sinks = 3;
    private const float Flicker = 0.09f;
    private static readonly Color32[] fire = { new(255, 226, 138, 255), new(255, 168, 44, 255), new(240, 92, 24, 255), new(176, 36, 22, 255) };
    // First how far it has burnt down, then the flicker.
    private static Sprite[,] flames;

    private ContactFilter2D filter;
    private Vector2 size;
    private int damage;
    private float tickInterval;
    private float lifetime;

    private float age;
    private float nextTick;

    private SpriteRenderer sprite;
    private Light2D glow;
    private Color tint;
    private float glowIntensity;

    private readonly List<Collider2D> hits = new();
    private readonly HashSet<IDamageable> burnedThisTick = new();

    public static BurningGround Spawn(Vector2 groundPoint, Vector2 size, int damage, float tickInterval,
                                      float lifetime, ContactFilter2D filter, Color tint, float glowIntensity) {
        var go = new GameObject("BurningGround");
        // The strip sits on the floor; its hit box rises from there.
        go.transform.position = groundPoint;

        BurningGround fire = go.AddComponent<BurningGround>();
        fire.size = size;
        fire.damage = damage;
        fire.tickInterval = tickInterval;
        fire.lifetime = lifetime;
        fire.filter = filter;
        fire.tint = tint;
        fire.glowIntensity = glowIntensity;
        fire.Build();
        return fire;
    }

    private void Build() {
        sprite = gameObject.AddComponent<SpriteRenderer>();
        sprite.sharedMaterial = PixelWorld.Plain;
        // Behind him and everybody, before the ground.
        sprite.sortingOrder = -1;
        sprite.flipX = Random.value < 0.5f;
        transform.position = new Vector3(Mathf.Round(transform.position.x * Dots) / Dots, Mathf.Round(transform.position.y * Dots) / Dots, 0f);
        sprite.sprite = Flames(size.x)[0, 0];

        glow = gameObject.AddComponent<Light2D>();
        glow.lightType = Light2D.LightType.Point;
        glow.color = tint;
        glow.intensity = glowIntensity;
        glow.pointLightOuterRadius = size.x * 0.75f;
        glow.pointLightInnerRadius = 0f;
    }

    private static Sprite[,] Flames(float wide) {
        if (flames != null && flames[0, 0] != null) return flames;
        int w = Mathf.RoundToInt(wide * Dots);
        flames = new Sprite[Sinks, Looks];
        var chance = new System.Random(7);
        // Tongues a few dots wide, lower towards both ends.
        var tall = new int[w];
        for (int x = 0; x < w;) {
            int broad = chance.Next(3, 6), top = chance.Next(3, High);
            for (int i = 0; i < broad && x < w; i++, x++) tall[x] = Mathf.Max(1, top - Mathf.Abs(i - broad / 2) * 2);
        }
        for (int s = 0; s < Sinks; s++)
            for (int l = 0; l < Looks; l++) {
                var t = new Texture2D(w, High, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, hideFlags = HideFlags.DontSave };
                var dots = new Color32[w * High];
                for (int x = 0; x < w; x++) {
                    int edge = Mathf.Min(x, w - 1 - x), h = Mathf.Min(tall[x] + chance.Next(-1, 2), 1 + edge) - s * 2;
                    if (s == Sinks - 1) h = chance.Next(3) == 0 ? 1 : 0;
                    for (int y = 0; y < h && y < High; y++) dots[y * w + x] = fire[Mathf.Clamp(y + fire.Length - h + s, 0, fire.Length - 1)];
                }
                t.SetPixels32(dots);
                t.Apply();
                flames[s, l] = Sprite.Create(t, new Rect(0, 0, w, High), new Vector2(0.5f, 0f), Dots, 0, SpriteMeshType.FullRect);
            }
        return flames;
    }

    private void Update() {
        age += Time.deltaTime;

        if (age >= lifetime) {
            Destroy(gameObject);
            return;
        }

        // Full strength for most of its life, then it burns down.
        float fade = 1f - Mathf.InverseLerp(lifetime * 0.7f, lifetime, age);
        sprite.sprite = Flames(size.x)[Mathf.Min(Sinks - 1, (int)((1f - fade) * Sinks)), (int)(age / Flicker) % Looks];
        glow.intensity = glowIntensity * fade * (0.85f + 0.15f * Mathf.Sin(age * 25f));

        if (age >= nextTick) {
            nextTick = age + tickInterval;
            Burn();
        }
    }

    private void Burn() {
        burnedThisTick.Clear();
        hits.Clear();

        Vector2 centre = (Vector2)transform.position + Vector2.up * (size.y * 0.5f);
        Physics2D.OverlapBox(centre, size, 0f, filter, hits);

        foreach (Collider2D c in hits) {
            // The player stands in his own fire without harm.
            if (c.CompareTag("Player") || c.transform.root.CompareTag("Player")) continue;

            IDamageable target = c.GetComponentInParent<IDamageable>();
            if (target == null || !burnedThisTick.Add(target)) continue;

            target.TakeBurn(damage, transform.position);
        }
    }

    private void OnDrawGizmos() {
        Gizmos.color = tint;
        Gizmos.DrawWireCube((Vector2)transform.position + Vector2.up * (size.y * 0.5f), size);
    }
}

using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A short strip of fire left on the floor by an Ember-tier swing (EmberForm spawns it).
// Burns whatever stands in it every tick, then fades out. Built from code with a plain
// strip and a glow, so it needs no prefab; real art replaces the strip later.
public class BurningGround : MonoBehaviour {
    private static Sprite strip;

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
        // A child, so stretching the strip does not stretch the light.
        var stripGo = new GameObject("Strip");
        stripGo.transform.SetParent(transform, false);
        stripGo.transform.localScale = new Vector3(size.x, 0.12f, 1f);

        sprite = stripGo.AddComponent<SpriteRenderer>();
        sprite.sprite = Strip();
        sprite.color = tint;
        // A little in front of most scenery.
        sprite.sortingOrder = 50;

        glow = gameObject.AddComponent<Light2D>();
        glow.lightType = Light2D.LightType.Point;
        glow.color = tint;
        glow.intensity = glowIntensity;
        glow.pointLightOuterRadius = size.x * 0.75f;
        glow.pointLightInnerRadius = 0f;
    }

    // One shared white pixel, stretched by the renderer.
    private static Sprite Strip() {
        if (strip != null) return strip;

        strip = Sprite.Create(Texture2D.whiteTexture, new Rect(0, 0, 4, 4), new Vector2(0.5f, 0.5f), 4f);
        strip.name = "BurningGroundStrip";
        return strip;
    }

    private void Update() {
        age += Time.deltaTime;

        if (age >= lifetime) {
            Destroy(gameObject);
            return;
        }

        // Full strength for most of its life, then a quick fade so it does not pop out.
        float fade = 1f - Mathf.InverseLerp(lifetime * 0.7f, lifetime, age);
        Color c = tint;
        c.a *= fade;
        sprite.color = c;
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

            target.TakeDamage(damage, transform.position);
        }
    }

    private void OnDrawGizmos() {
        Gizmos.color = tint;
        Gizmos.DrawWireCube((Vector2)transform.position + Vector2.up * (size.y * 0.5f), size);
    }
}

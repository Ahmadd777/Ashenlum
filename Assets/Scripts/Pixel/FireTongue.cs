using System;
using System.Collections.Generic;
using UnityEngine;

// Near death every blow throws a tongue of fire four units on. It is there to be seen and to reach, not to win: one point, and only whom the blade missed.
// It belongs to the world from its first picture on: no dash, wound or landing of his ends it. It stands still when the game does.
public class FireTongue : MonoBehaviour {
    public const float Length = 4f;
    private const float Dots = 16f, HurtTime = 0.085f, Thick = 0.7f;
    private const int Hurt = 1;

    // Dots from his foot point to the tip of the arc: ahead, up, down. Written down by the animators for every weapon.
    private static readonly Dictionary<string, Vector3Int> tips = new() {
        { "", new(47, 55, 15) }, { "cinder-fists", new(28, 40, 2) }, { "lumen-spear", new(77, 80, 34) }, { "moonless-katana", new(55, 62, 19) },
    };
    // His soles lie so many dots under his middle, and the arc of a blow ahead so many over it.
    private const int DrawnTip = 75, FootDots = 13, ArcDots = 6;

    // Along this line something burned. What is dry listens.
    public static event Action<Vector2, Vector2> Passed;
    // While this is true the blow comes from the fire and not from the blade.
    public static bool Touching { get; private set; }

    private PixelSheet.Move move;
    private SpriteRenderer picture;
    private Sprite cut;
    private Vector2 from, dir, hero;
    private float clock, age, reach;
    private int frame, room;
    private bool hurts;
    private ContactFilter2D filter;
    private HashSet<IDamageable> bladeHit;
    private readonly HashSet<IDamageable> burned = new();
    private static readonly Collider2D[] found = new Collider2D[24];

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void Forget() { Passed = null; Touching = false; }

    // Gives back how far it starts from the middle of him. bladeHit is the blade's own list and goes on growing while the fire stands.
    public static float Throw(Transform him, Vector2 dir, string clip, string weapon, bool drawn, bool met, bool hurts, LayerMask ground, ContactFilter2D filter, HashSet<IDamageable> bladeHit) {
        if (weapon == null || !tips.TryGetValue(weapon, out Vector3Int tip)) tip = tips[""];
        Vector2 middle = him.position;
        float start = (dir.y > 0f ? tip.y - FootDots : dir.y < 0f ? tip.z + FootDots : drawn ? DrawnTip : tip.x) / Dots;
        RaycastHit2D wall = Physics2D.Raycast(middle, dir, start + Length, ground);
        int room = wall.collider != null ? Mathf.FloorToInt((wall.distance - start) * Dots) : Mathf.RoundToInt(Length * Dots);

        SoundManager.Play(SoundId.FireTongue);
        var moves = PixelSheet.Load("FireTongue");
        if (wall.collider != null) Once(moves["splash"], wall.point, dir, 41);
        float end = wall.collider != null ? wall.distance : start + Length;
        Passed?.Invoke(middle, middle + dir * end);
        if (room <= 0) return start;

        FireTongue t = Once(moves[dir.y > 0f ? "up" : dir.y < 0f ? "down" : clip == null ? "side1" : clip.StartsWith("strike2") ? "side2" : clip.StartsWith("strike3") ? "side3" : "side1"], middle + dir * start + (dir.y == 0f ? Vector2.up * (ArcDots / Dots) : Vector2.zero), dir, 0);
        // Level with the creatures: in front of them, but behind the one the blade has just met.
        t.transform.position += Vector3.forward * (met ? 0.5f : -0.5f);
        t.picture.transform.rotation = Quaternion.identity;
        t.picture.flipX = dir.x < 0f;
        t.from = middle + dir * start;
        t.dir = dir;
        t.hero = middle;
        t.reach = end - start;
        t.room = room;
        t.hurts = hurts;
        t.filter = filter;
        t.bladeHit = bladeHit;
        t.Show();
        t.Touch();
        return start;
    }

    // Drawn for a wall on its right. Dots may only be turned by quarters.
    private static FireTongue Once(PixelSheet.Move move, Vector2 at, Vector2 dir, int order) {
        var t = new GameObject("Fire").AddComponent<FireTongue>();
        t.transform.position = new Vector3(Mathf.Round(at.x * Dots) / Dots, Mathf.Round(at.y * Dots) / Dots, 0f);
        t.move = move;
        t.room = 9999;
        t.picture = t.gameObject.AddComponent<SpriteRenderer>();
        t.picture.sharedMaterial = PixelWorld.Plain;
        t.picture.sortingOrder = order;
        t.picture.flipX = dir.x < 0f;
        if (dir.y != 0f) t.transform.rotation = Quaternion.Euler(0f, 0f, dir.y > 0f ? 90f : -90f);
        t.Show();
        return t;
    }

    private void Update() {
        clock += Time.deltaTime;
        int was = frame;
        while (clock >= move.times[frame]) {
            clock -= move.times[frame];
            if (++frame == move.frames.Length) { Destroy(gameObject); return; }
        }
        if (frame != was) Show();
    }

    // Looked at in every step of the physics, as the blade is.
    private void FixedUpdate() {
        age += Time.fixedDeltaTime;
        if (age < HurtTime) Touch();
    }

    private void OnDestroy() {
        if (cut != null) Destroy(cut);
    }

    private void Touch() {
        if (!hurts) return;
        // From a little inside the arc on, so that nobody stands between the two.
        const float inside = 0.6f;
        float length = reach + inside;
        // Ahead it covers the picture, which lies higher than his middle, and still whoever is low on the ground.
        float lift = dir.y == 0f ? ArcDots / Dots : 0f;
        Vector2 size = dir.y == 0f ? new Vector2(length, Thick + lift) : new Vector2(Thick, length);
        int count = Physics2D.OverlapBox(from + dir * (length * 0.5f - inside) + Vector2.up * (lift * 0.5f), size, 0f, filter, found);
        for (int i = 0; i < count; i++) {
            Collider2D c = found[i];
            if (c == null || c.CompareTag("Player") || !Flesh.Counts(c)) continue;
            IDamageable target = c.GetComponentInParent<IDamageable>();
            if (target == null || bladeHit.Contains(target) || !burned.Add(target)) continue;
            Vector2 at = c.ClosestPoint(from);
            Touching = Burning.Blow = true;
            bool dead;
            try { dead = target.TakeDamage(Hurt, hero); }
            finally { Touching = Burning.Blow = false; }
            Burning.Burst(at, dir, true);
            if (!dead) Burning.On(target as EnemyHealth, c, 1);
        }
    }

    // A wall cuts it off at the dot where it stands.
    private void Show() {
        Sprite whole = move.frames[frame];
        if (cut != null) { Destroy(cut); cut = null; }
        if (room >= Length * Dots) { picture.sprite = whole; return; }
        Rect r = whole.rect;
        Vector2 pivot = whole.pivot;
        if (dir.y > 0f) r.height = Mathf.Min(r.height, Mathf.Floor(pivot.y + room));
        else if (dir.y < 0f) {
            float low = Mathf.Max(0f, Mathf.Ceil(pivot.y - room));
            r.yMin += low;
            pivot.y -= low;
        } else r.width = Mathf.Min(r.width, Mathf.Floor(pivot.x + room));
        picture.enabled = r.width >= 1f && r.height >= 1f;
        if (!picture.enabled) return;
        picture.sprite = cut = Sprite.Create(whole.texture, r, new Vector2(pivot.x / r.width, pivot.y / r.height), whole.pixelsPerUnit, 0, SpriteMeshType.FullRect);
    }
}

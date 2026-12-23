using UnityEngine;

// What the small things of the world know about the player: where he is, how fast he passes, how
// close to death he is and where he last cut. Asked for once, shared by hundreds of plants.
public static class LifeSense {
    private const float CutRadius = 2.1f;

    private static Transform player;
    private static Rigidbody2D body;
    private static PlayerHealth health;
    private static float nextLook, cutAt = -10f;
    private static Vector2 cut;

    public static bool There {
        get {
            if (player != null) return true;
            // Real time, or a scene that starts frozen would never look again.
            if (Time.unscaledTime < nextLook && nextLook - Time.unscaledTime < 1f) return false;
            nextLook = Time.unscaledTime + 0.5f;
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return false;
            player = p.transform;
            body = p.GetComponent<Rigidbody2D>();
            health = p.GetComponent<PlayerHealth>();
            var combat = p.GetComponent<PlayerCombat>();
            if (combat != null) combat.Swung += at => { cut = at; cutAt = Time.time; };
            return true;
        }
    }

    public static Vector2 Position => There ? (Vector2)player.position : new Vector2(1e6f, 1e6f);
    public static Vector2 Velocity => There && body != null ? body.linearVelocity : Vector2.zero;

    // 0 when whole, 1 on the edge of death.
    public static float Danger => There && health != null && health.MaxHP > 0 ? 1f - Mathf.Clamp01((float)health.CurrentHP / health.MaxHP) : 0f;

    // True in the frames right after a swing that passed over this spot.
    public static bool CutHere(Vector2 at) => Time.time >= cutAt && Time.time - cutAt < 0.05f && (at - cut).sqrMagnitude < CutRadius * CutRadius;
}

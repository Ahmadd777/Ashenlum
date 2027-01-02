using UnityEngine;

public class EnemyHitbox : MonoBehaviour {
    [SerializeField] private int damage = 1;
    [SerializeField] private float hitCooldown = 0.5f;
    [SerializeField] private LayerMask playerLayer;
    [Tooltip("Only shoves him aside. Costs nothing and gives no safe moment, so the beak still counts")] [SerializeField] private bool push;

    private const float Far = 9f;

    private float lastHitTime = -999f;
    public float LastHitTime => lastHitTime;

    private Collider2D bodyCollider;
    private BoxCollider2D box;
    private SpriteRenderer picture, seen;

    private ContactFilter2D filter;
    private readonly Collider2D[] results = new Collider2D[5];

    private void Awake() {
        bodyCollider = GetComponent<Collider2D>();
        box = bodyCollider as BoxCollider2D;
        // The creature's own picture: beside it for a boss, above it for everybody else.
        for (Transform t = transform; t != null && picture == null; t = t.parent) {
            var clips = t.GetComponentInChildren<SpriteClips>(true);
            if (clips != null) picture = clips.Target;
        }

        // The birds that move by an Animator have no SpriteClips. Only for showing who struck: where they hurt is their box, as it was.
        seen = picture;
        for (Transform t = transform; t != null && seen == null; t = t.parent) {
            var moves = t.GetComponentInChildren<Animator>(true);
            if (moves != null) seen = moves.GetComponentInChildren<SpriteRenderer>(true);
        }

        filter = new ContactFilter2D();
        filter.SetLayerMask(playerLayer);
        filter.useTriggers = true;
    }

    private void Update() {
        if (!bodyCollider.enabled || Time.time < lastHitTime + hitCooldown)
            return;

        int count = Touching();

        for (int i = 0; i < count; i++) {
            PlayerHealth player =
                results[i].GetComponentInParent<PlayerHealth>();

            if (player != null && !Flesh.Reaches(this, picture, results[i].bounds)) continue;

            // Only a blow that landed starts the wait. One spent on a player who was still safe
            // used to come back half a second later, with no attack anywhere to be seen.
            if (player != null && (push ? player.Shove(From()) : player.TakeDamage(damage, From()))) {
                lastHitTime = Time.time;
                if (!push) BlowMark.On(seen);
                return;
            }
        }
    }

    // Away from whoever struck. Thorns that a creature laid far from itself throw him out of the thorns, not towards wherever it happens to be.
    private Vector2 From() {
        // The body that moves, not the prefab's root: many birds walk as a child while the root stays where they were born.
        Rigidbody2D body = bodyCollider.attachedRigidbody;
        Vector2 whose = body != null ? body.position : (Vector2)transform.root.position, here = bodyCollider.bounds.center;
        return (whose - here).sqrMagnitude > Far * Far ? here : whose;
    }

    // Asked where the picture is now. The collider itself is up to a physics step behind anything
    // moved by its transform, which at a boss's dash is most of a body length.
    private int Touching() {
        if (box == null) return bodyCollider.Overlap(filter, results);

        Vector3 scale = transform.lossyScale;
        var size = new Vector2(Mathf.Abs(box.size.x * scale.x), Mathf.Abs(box.size.y * scale.y));
        return Physics2D.OverlapBox(transform.TransformPoint(box.offset), size, transform.eulerAngles.z, filter, results);
    }
}

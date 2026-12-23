using System.Collections;
using UnityEngine;

// What the creatures of the later regions share: finding the player, facing him, walking without
// falling off, and starting again after a rest. Each of them is only its own Live().
public abstract class Foe : MonoBehaviour, IRespawnReset {
    [Header("References")]
    [SerializeField] protected SpriteClips clips;
    [SerializeField] protected SpriteRenderer sprite;
    [SerializeField] protected EnemyState state;
    [SerializeField] protected Rigidbody2D body;
    // Turned round with him: his weapons and whatever else has a side.
    [SerializeField] protected Transform sided;
    [SerializeField] protected LayerMask groundLayers;

    [Header("Senses")]
    [SerializeField] protected float sight = 14f;
    [SerializeField] protected float leash = 24f;

    protected Transform player;
    protected Vector2 home;
    protected int facing = -1;

    protected virtual void Awake() => home = transform.position;

    protected virtual void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        Quiet();
        StartCoroutine(Live());
    }

    protected abstract IEnumerator Live();

    // Whatever an interrupted attack left switched on.
    protected virtual void Quiet() { }

    protected float Gap => player == null ? 999f : Mathf.Abs(player.position.x - transform.position.x);

    protected bool Sees(float range) => player != null
        && Vector2.Distance(player.position, transform.position) < range
        && Vector2.Distance(player.position, home) < leash + range
        && !Physics2D.Linecast((Vector2)transform.position + Vector2.up * 1.2f, player.position, groundLayers);

    protected void Face() {
        if (player != null) Face(player.position.x < transform.position.x ? -1 : 1);
    }

    protected void Face(int way) {
        facing = way;
        sprite.flipX = way < 0;
        if (sided != null) sided.localScale = new Vector3(way, 1f, 1f);
    }

    protected bool Ahead(float reach) => Physics2D.Raycast((Vector2)transform.position + new Vector2(reach * facing, 0.8f), Vector2.down, 1.6f, groundLayers)
        && !Physics2D.Raycast((Vector2)transform.position + Vector2.up * 0.8f, Vector2.right * facing, reach, groundLayers);

    // Sideways only: gravity keeps the rest.
    protected void Slide(float speed) {
        if (!state.IsKnocked) body.linearVelocity = new Vector2(speed * facing, body.linearVelocity.y);
    }

    protected static void Shake(float time, float amount) {
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(time, amount, 2f);
    }
}

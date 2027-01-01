using UnityEngine;

// Where he wakes after a death if this region has not given him a fire yet. No picture, no word, no healing:
// without it a death in a new region puts him back a whole region. A real fire here is never replaced by it.
[RequireComponent(typeof(BoxCollider2D))]
public class ReturnPoint : MonoBehaviour {
    [SerializeField] private string pointId;

    public string PointId => pointId;

    private void OnTriggerStay2D(Collider2D other) {
        if (!other.CompareTag("Player")) return;
        GameManager game = GameManager.Instance;
        if (game == null || game.activeRun == null || game.IsLoading) return;
        if (game.activeRun.hasCheckpoint && game.activeRun.checkpointScene == gameObject.scene.name) return;
        // Only where he can stand: not in a fall past it, and not while he dies.
        PlayerState state = other.GetComponentInParent<PlayerState>();
        PlayerHealth health = other.GetComponentInParent<PlayerHealth>();
        if (state == null || !state.IsGrounded || health == null || health.CurrentHP <= 0) return;
        game.SetCheckpoint(pointId);
    }
}

using UnityEngine;

// A net that is drawn tight: whoever lands in it is thrown back up. Under the Weigher's scales, so that falling costs time and place
// and never the fight, and so that nobody can sit it out down there: it also breaks a heal he has begun, which used to hold him in it.
public class ThrowNet : MonoBehaviour {
    [SerializeField] private float speed = 40f;
    [Tooltip("It gives first, and he sees that it does")] [SerializeField] private float after = 0.14f;

    private float touched = -1f;

    private void OnCollisionStay2D(Collision2D hit) {
        var hero = hit.collider.GetComponentInParent<PlayerMovement>();
        if (hero == null || hero.LastOnGroundTime <= 0f) return;
        if (hero.TryGetComponent(out PlayerAbility heal)) heal.Break();
        if (touched < 0f) { touched = Time.time; return; }
        if (Time.time - touched < after) return;
        touched = -1f;
        var body = hero.GetComponent<Rigidbody2D>();
        body.linearVelocity = new Vector2(body.linearVelocity.x, speed);
        SoundManager.PlayFrom(SoundId.Jump, hero.transform.position);
        if (TryGetComponent(out SagBridge net)) net.Shake(3f);
    }

    private void OnCollisionExit2D(Collision2D hit) { if (hit.collider.GetComponentInParent<PlayerMovement>() != null) touched = -1f; }
}

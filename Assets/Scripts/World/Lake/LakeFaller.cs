using UnityEngine;

// Everybody who falls through the ice comes out on the other side, not only he. As high as he fell from.
[RequireComponent(typeof(Rigidbody2D))]
public class LakeFaller : MonoBehaviour {
    [SerializeField] private float least = 4f, most = 20f;

    private Rigidbody2D body;
    private float highest;

    public event System.Action Crossed;

    private void Awake() => body = GetComponent<Rigidbody2D>();
    private void OnEnable() => highest = transform.position.y;

    private void FixedUpdate() {
        Lake lake = Lake.Here;
        if (lake == null) return;
        Vector2 at = body.position;
        bool below = lake.IsBelow(at.y);
        highest = body.linearVelocity.y >= -0.5f ? at.y : Mathf.Max(highest, at.y);
        if (at.y > lake.Middle(below)) return;
        float high = Mathf.Clamp(highest - lake.Level(below), least, most);
        Vector2 to = lake.Over(at);
        body.position = to;
        transform.position = to;
        body.linearVelocity = new Vector2(body.linearVelocity.x, Mathf.Sqrt(2f * 9.81f * body.gravityScale * (high + lake.Level(!below) - to.y)));
        highest = to.y;
        if (Mathf.Abs(at.x - (Player != null ? Player.position.x : at.x)) < 26f) {
            SoundManager.PlayFrom(SoundId.Splash, to);
            LakeRing.At(new Vector2(to.x, lake.Middle(Lake.Below)), high);
        }
        Crossed?.Invoke();
    }

    private Transform player;
    private Transform Player => player != null ? player : player = GameObject.FindGameObjectWithTag("Player")?.transform;
}

using UnityEngine;

// A steel rod with a head to stand on. It comes out of the wall or up from the floor on the beat and goes home on the beat. One that comes from
// below throws: whoever jumps in the moment it stops goes nearly twice as high.
[RequireComponent(typeof(Rigidbody2D))]
public class Ram : MonoBehaviour, ICarries {
    [SerializeField] private Vector2 way = Vector2.right;
    [SerializeField] private float far = 5f;
    [Tooltip("One sign for every blow, 1 is out")] [SerializeField] private string pattern = "1100";
    [SerializeField] private float takes = 0.22f, warns = 0.28f;
    [SerializeField] private bool throws;
    [Tooltip("Head and rod. It shivers before it goes")] [SerializeField] private Transform picture;
    [SerializeField] private ParticleSystem steam;

    public Vector2 Velocity { get; private set; }
    public bool Throws => throws;

    private Rigidbody2D rb;
    private Vector2 home;
    private float shown;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        home = rb.position;
    }

    private void FixedUpdate() {
        float f = Beat.Out(pattern, takes, throws);
        Vector2 to = home + way * (far * f);
        Velocity = (to - rb.position) / Time.fixedDeltaTime;
        rb.MovePosition(to);
        if (steam != null && shown < 0.5f && f >= 0.5f) steam.Play();
        shown = f;
    }

    private void LateUpdate() {
        bool soon = Beat.Changes(pattern) && Beat.Until < warns;
        float dot = 1f / PixelWorld.DotsPerUnit;
        picture.localPosition = soon ? (Vector3)(way * (Mathf.Repeat(Time.time * 22f, 2f) < 1f ? dot : 0f)) : Vector3.zero;
    }
}

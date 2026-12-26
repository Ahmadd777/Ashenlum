using System;
using UnityEngine;

// A lake with two sides. Day lies on the ice, night hangs under it, and both are built upright: the night far below the day in the same scene.
// Whoever falls through a hole is put to the same place on the other side, and only the picture turns over (its matrix, not the world), so
// nothing in the game has to know about walking upside down. He comes out as high as he fell from: that is the whole toy of this region.
[DefaultExecutionOrder(60)]
public class Lake : MonoBehaviour {
    [SerializeField] private float day = 100f, night, thick = 1.5f;
    [Tooltip("Left and right rim of every hole")] [SerializeField] private Vector2[] holes;

    [Header("The turning")]
    [SerializeField] private float turnTime = 0.55f;
    [Tooltip("How much nearer the near half of the picture comes while it swings by")] [SerializeField] private float depth = 0.02f;
    [Tooltip("Shows him upright while everything around him turns")] [SerializeField] private Material upright;

    [Header("How high he comes out")]
    [SerializeField] private float least = 4f, most = 34f;
    [Tooltip("His own weight on the way up, so that he slows down like in any jump")] [SerializeField] private float weight = 58f;

    private const float Feet = 0.83f, Struck = 5f;
    private static readonly int Eye = Shader.PropertyToID("_LakeEye"), Roll = Shader.PropertyToID("_LakeRoll");

    public static Lake Here { get; private set; }
    // On which side he is.
    public static bool Below { get; private set; }
    public static event Action<bool> Turned;

    private Rigidbody2D hero;
    private PlayerMovement movement;
    private SpriteRenderer body;
    private Material before;
    private CameraManager eye;
    private Camera view;
    private LakeAir air;
    private Color clear;
    private CameraClearFlags clears;
    private float highest, target, wanted, turning, line, sunk;
    private bool rising;

    public float Level(bool below) => below ? night : day;
    // The line everything is mirrored on: the middle of the ice.
    public float Middle(bool below) => Level(below) - thick / 2f;
    public bool IsBelow(float y) => y < (day + night) / 2f;
    public Vector2 Over(Vector2 at) {
        bool below = IsBelow(at.y);
        return new Vector2(at.x, Middle(!below) - (at.y - Middle(below)));
    }
    public bool Turning => turning > 0f;

    public bool InHole(float x, float spare = 0f) {
        foreach (Vector2 h in holes) if (x > h.x + spare && x < h.y - spare) return true;
        return ThinIce.Here != null && ThinIce.Here.Open(x);
    }

    private void Awake() => Here = this;

    private void OnDestroy() {
        if (Here == this) Here = null;
        if (view != null) { view.ResetProjectionMatrix(); view.ResetCullingMatrix(); }
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        hero = p.GetComponent<Rigidbody2D>();
        movement = p.GetComponent<PlayerMovement>();
        body = movement.Body;
        eye = FindFirstObjectByType<CameraManager>();
        view = FindFirstObjectByType<Camera>();
        air = FindFirstObjectByType<LakeAir>();
        clear = view.backgroundColor;
        clears = view.clearFlags;
        Below = IsBelow(hero.position.y);
        highest = hero.position.y;
    }

    private void Update() {
        if (hero == null) return;
        Vector2 at = hero.transform.position;
        // Another way in, a hearth, a death: he can be on the other side without a hole.
        bool side = IsBelow(at.y);
        if (side != Below) { Below = side; highest = at.y; rising = false; Turned?.Invoke(Below); }
        if (movement.LastOnGroundTime > 0f || hero.linearVelocity.y > 0f && !rising) highest = at.y;
        else highest = Mathf.Max(highest, at.y);
        if (at.y < Middle(Below)) Cross(at);
    }

    private void Cross(Vector2 at) {
        float high = Mathf.Clamp(highest - Feet - Level(Below), least, most);
        line = Middle(Below) - view.transform.position.y;
        Vector2 to = Over(at);
        // Only a fault could bring him through the ice itself. Then the next hole takes him.
        if (!InHole(at.x, 0.4f)) to.x = Nearest(at.x);
        sunk = to.y - Middle(!Below);
        float fast = Mathf.Abs(hero.linearVelocity.y);
        hero.transform.position = to;
        hero.position = to;
        // Exactly from one side to the other, so the picture before and after is the same one.
        eye.Shift(new Vector2(to.x - at.x, Level(!Below) - Level(Below)));
        PixelFrame.Warp(Level(!Below) - Level(Below));
        Below = !Below;
        target = Level(Below) + Feet + high;
        rising = true;
        wanted = Up(to.y);
        hero.linearVelocity = new Vector2(hero.linearVelocity.x, wanted);
        movement.Launch();
        highest = to.y;
        if (turning <= 0f) { before = body.sharedMaterial; if (upright != null) body.sharedMaterial = upright; }
        turning = 1f;
        // Behind the horizon of the half that swings away there is nothing. It gets the colour of its own sky.
        view.clearFlags = CameraClearFlags.SolidColor;
        if (air != null) view.backgroundColor = air.End(!Below);
        SoundManager.PlayFrom(SoundId.Splash, to);
        SoundManager.Play(SoundId.MirrorDash);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.18f, Mathf.Lerp(0.6f, 1.6f, fast / 20f), 2f);
        LakeRing.At(new Vector2(to.x, Middle(Below)), high);
        Turned?.Invoke(Below);
    }

    private float Nearest(float x) {
        float best = float.MaxValue, at = x;
        foreach (Vector2 h in holes) {
            float inside = Mathf.Clamp(x, h.x + 0.8f, h.y - 0.8f);
            if (Mathf.Abs(inside - x) < best) { best = Mathf.Abs(inside - x); at = inside; }
        }
        return at;
    }

    private float Up(float y) => Mathf.Sqrt(2f * weight * Mathf.Max(target - y, 0f));

    // He is carried up exactly as high as he came from. A dash, a second jump, a blow or a roof ends it.
    private void FixedUpdate() {
        if (!rising || hero == null) return;
        float v = hero.linearVelocity.y;
        if (Mathf.Abs(v - wanted) > Struck || target - hero.position.y < 0.05f) { rising = false; return; }
        wanted = Up(hero.position.y);
        hero.linearVelocity = new Vector2(hero.linearVelocity.x, wanted);
    }

    private void LateUpdate() {
        if (turning <= 0f || view == null) return;
        turning -= Time.deltaTime / turnTime;
        if (turning <= 0f) {
            view.ResetProjectionMatrix();
            view.ResetCullingMatrix();
            view.clearFlags = clears;
            view.backgroundColor = clear;
            body.sharedMaterial = before;
            return;
        }
        float k = 1f - turning;
        // Fastest where the picture is seen from the side and there is nothing to see.
        k = k * k * (3f - 2f * k);
        float angle = (1f - k) * Mathf.PI, c = Mathf.Cos(angle), p = depth * Mathf.Sin(angle);
        Vector3 at = view.transform.position, him = hero.transform.position;
        float high = view.orthographicSize, wide = high * view.aspect;
        // The ice as it lies now, and where it is seen: it slides from its old place on the screen to the new one.
        float a = Middle(Below) - at.y, seen = Mathf.Lerp(line, a, k), x = him.x - at.x;
        var m = Matrix4x4.zero;
        m.SetRow(0, new Vector4(1f, -x * p, 0f, x * p * a) / wide);
        m.SetRow(1, new Vector4(0f, c - seen * p, 0f, seen - c * a + seen * p * a) / high);
        m.SetRow(2, new Vector4(0f, 0f, -0.001f, 0f));
        m.SetRow(3, new Vector4(0f, -p, 0f, 1f + p * a));
        view.projectionMatrix = m;
        view.cullingMatrix = Matrix4x4.Ortho(-60f, 60f, -60f, 60f, 0.1f, 1000f) * view.worldToCameraMatrix;
        // He himself does not turn with the world. He does a somersault in the middle of it.
        Shader.SetGlobalVector(Eye, new Vector4(at.x, at.y + 2f * sunk * (1f - k), wide, high));
        Shader.SetGlobalVector(Roll, new Vector4(him.x, him.y, (body.flipX ? 1f : -1f) * k * Mathf.PI * 2f, 0f));
    }
}

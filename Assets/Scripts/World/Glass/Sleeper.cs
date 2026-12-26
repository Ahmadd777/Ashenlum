using System.Collections.Generic;
using UnityEngine;

// The ground of the glass house is one huge bird asleep (Docs/study/WORLDS.md). Her back is one curve and one picture, and it swells when she
// breathes in: most over the chest, not at all at the ends. The picture moves in columns of whole dots, the floor under his feet without steps.
[RequireComponent(typeof(MeshFilter), typeof(MeshRenderer), typeof(EdgeCollider2D))]
[DefaultExecutionOrder(-20)]
public class Sleeper : MonoBehaviour, ICarries {
    [Header("Shape, one value for every unit from the left end")]
    [SerializeField] private float left;
    [SerializeField] private float[] top;
    [Tooltip("How far she rises there when she has breathed in")] [SerializeField] private float[] swell;

    [Header("Breath, in seconds")]
    [SerializeField] private float inTime = 2f;
    [SerializeField] private float full = 0.7f;
    [SerializeField] private float outTime = 2.2f;
    [SerializeField] private float empty = 0.6f;
    [Tooltip("The breath starts in the chest and runs outwards")] [SerializeField] private float chest = 146f;
    [SerializeField] private float lag = 0.008f;

    [Header("Picture")]
    [SerializeField] private Texture2D picture;
    [SerializeField] private float bottom;
    [SerializeField] private int order = -6;

    private const float Dot = 1f / PixelWorld.DotsPerUnit;
    private const int Column = 4;

    private static Sleeper here;

    private EdgeCollider2D edge;
    private Mesh mesh;
    private Vector3[] corners;
    private int[] raised;
    private readonly List<Vector2> line = new();
    private Transform hero;
    private float clock, hurtAt = -10f;

    // 0: all out, 1: all in. For her heart, her sound and whatever else goes with it.
    public static float Breath => here != null ? here.At(here.clock) : 0f;
    // The ground is coming up, or is up. Whatever is put into her now sticks.
    public static bool Swells {
        get {
            if (here == null) return false;
            float t = Mathf.Repeat(here.clock, here.inTime + here.full + here.outTime + here.empty);
            return t > 0.25f && t < here.inTime + here.full;
        }
    }
    // Something hurt her. She does not wake.
    public static void Flinch() { if (here != null) here.hurtAt = here.clock; }
    public static float RiseAt(float x) => here != null ? here.Rise(x, here.clock) : 0f;
    public static float GroundAt(float x) => here != null ? here.Read(here.top, x) + here.Rise(x, here.clock) : 0f;

    // Under him, not somewhere: she does not rise everywhere alike.
    public Vector2 Velocity {
        get {
            if (hero == null) return Vector2.zero;
            float x = hero.position.x, step = Time.fixedDeltaTime;
            return new Vector2(0f, (Rise(x, clock) - Rise(x, clock - step)) / step);
        }
    }

    private void Awake() {
        here = this;
        edge = GetComponent<EdgeCollider2D>();
        Weave();
        Floor();
        Draw();
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) hero = p.transform;
    }

    private void OnDestroy() {
        if (here == this) here = null;
        if (mesh != null) Destroy(mesh);
    }

    private void FixedUpdate() {
        clock += Time.fixedDeltaTime;
        Floor();
    }

    private void LateUpdate() => Draw();

    private float At(float time) {
        float t = Mathf.Repeat(time, inTime + full + outTime + empty);
        if (t < inTime) return Mathf.SmoothStep(0f, 1f, t / inTime);
        t -= inTime;
        if (t < full) return 1f;
        t -= full;
        return t < outTime ? 1f - Mathf.SmoothStep(0f, 1f, t / outTime) : 0f;
    }

    private float Rise(float x, float time) => Read(swell, x) * (At(time - Mathf.Abs(x - chest) * lag) + Twitch(time - hurtAt));

    private static float Twitch(float t) => t < 0f || t > 0.9f ? 0f : 0.16f * Mathf.Sin(t * 14f) * Mathf.Exp(-t * 5f);

    private float Read(float[] of, float x) {
        float at = Mathf.Clamp(x - left, 0f, of.Length - 1.001f);
        int i = (int)at;
        return Mathf.Lerp(of[i], of[i + 1], at - i);
    }

    private void Floor() {
        line.Clear();
        for (int i = 0; i < top.Length; i++) line.Add(new Vector2(left + i, top[i] + Rise(left + i, clock)) - (Vector2)transform.position);
        edge.SetPoints(line);
    }

    // PICTURE

    private void Weave() {
        int columns = picture.width / Column;
        float high = picture.height * Dot, wide = Column * Dot;
        corners = new Vector3[columns * 4];
        raised = new int[columns];
        var uv = new Vector2[columns * 4];
        var white = new Color32[columns * 4];
        var faces = new int[columns * 6];
        Vector3 origin = new Vector3(left, bottom, 0f) - transform.position;
        for (int i = 0; i < columns; i++) {
            int c = i * 4, f = i * 6;
            corners[c] = origin + new Vector3(i * wide, 0f, 0f);
            corners[c + 1] = corners[c] + new Vector3(wide, 0f, 0f);
            corners[c + 2] = corners[c] + new Vector3(0f, high, 0f);
            corners[c + 3] = corners[c] + new Vector3(wide, high, 0f);
            float a = (float)i * Column / picture.width, b = (float)(i + 1) * Column / picture.width;
            uv[c] = new Vector2(a, 0f);
            uv[c + 1] = new Vector2(b, 0f);
            uv[c + 2] = new Vector2(a, 1f);
            uv[c + 3] = new Vector2(b, 1f);
            for (int k = 0; k < 4; k++) white[c + k] = new Color32(255, 255, 255, 255);
            faces[f] = c; faces[f + 1] = c + 2; faces[f + 2] = c + 1;
            faces[f + 3] = c + 1; faces[f + 4] = c + 2; faces[f + 5] = c + 3;
        }
        mesh = new Mesh { name = "Sleeper" };
        mesh.MarkDynamic();
        mesh.vertices = corners;
        mesh.uv = uv;
        mesh.colors32 = white;
        mesh.triangles = faces;
        mesh.bounds = new Bounds(origin + new Vector3(picture.width * Dot * 0.5f, high * 0.5f, 0f), new Vector3(picture.width * Dot, high + 20f, 1f));
        GetComponent<MeshFilter>().sharedMesh = mesh;
        var r = GetComponent<MeshRenderer>();
        r.sortingOrder = order;
        var block = new MaterialPropertyBlock();
        block.SetTexture("_MainTex", picture);
        r.SetPropertyBlock(block);
    }

    private void Draw() {
        bool moved = false;
        for (int i = 0; i < raised.Length; i++) {
            int to = Mathf.RoundToInt(Rise(left + (i + 0.5f) * Column * Dot, clock) / Dot);
            if (to == raised[i]) continue;
            float up = (to - raised[i]) * Dot;
            for (int k = 0; k < 4; k++) corners[i * 4 + k].y += up;
            raised[i] = to;
            moved = true;
        }
        if (moved) mesh.vertices = corners;
    }
}

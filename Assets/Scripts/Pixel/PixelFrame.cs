using Cinemachine;
using UnityEngine;
using UnityEngine.Tilemaps;

// Keeps the picture on the room. It measures how far the air goes around the hero and holds the camera so that only a strip of
// rock is seen at the rims; a room smaller than the screen sits in its middle. Works from the tiles, so no room has to be told anything.
[ExecuteAlways]
public class PixelFrame : CinemachineExtension {
    [SerializeField] private float underFloor = 3.5f, overRoof = 2.5f, besideWall = 3.5f;
    [SerializeField] private float settle = 0.28f;
    [Header("A long fall")]
    [Tooltip("He falls faster than the camera and would hang at the lower rim. After this long it goes ahead of him, so he sees where he lands")]
    [SerializeField] private float fallTime = 0.3f;
    [SerializeField] private float fallSpeed = 15f, fallAhead = 11.5f, aheadIn = 0.4f, aheadOut = 0.3f;

    // A fight whose place is just one picture wide: the camera stands still in its middle, so nothing that matters is ever outside.
    public static void HoldStill(Vector2 middle) { still = middle; holds = true; }
    public static void LetGo() => holds = false;
    private static Vector2 still;
    private static bool holds;
    private float stillness, stillSpeed;
    private const float StillIn = 0.35f, StillOut = 0.6f;

    // He was put somewhere else in the same scene, as far up or down as this. What the camera believes goes with him.
    public static void Warp(float up) {
        warped += up;
        if (holds) still.y += up;
    }
    private static float warped;

    private const float HalfWide = 20f, HalfHigh = 11.25f;
    private const int Far = 44;

    private Tilemap map;
    private CameraManager manager;
    private Vector3Int cell = new(int.MinValue, 0, 0);
    // Left, bottom, right, top of the air around him: as measured, and as the camera already believes it.
    private Vector4 air, held, speed;
    private bool started;
    private Rigidbody2D body;
    private float falling, ahead, aheadSpeed;

    protected override void PostPipelineStageCallback(CinemachineVirtualCameraBase eye, CinemachineCore.Stage stage, ref CameraState state, float deltaTime) {
        if (stage != CinemachineCore.Stage.Body || !Application.isPlaying || eye.Follow == null) return;
        if (map == null) {
            map = FindFirstObjectByType<TilemapCollider2D>()?.GetComponent<Tilemap>();
            manager = FindFirstObjectByType<CameraManager>();
            if (map == null) return;
        }
        if (warped != 0f) { held.y += warped; held.w += warped; warped = 0f; }
        Vector3Int now = map.WorldToCell(eye.Follow.position);
        if (now != cell) { cell = now; Measure(); }
        // The first picture of a room is already right; after that the limits glide.
        if (!started || deltaTime < 0f) { held = air; speed = Vector4.zero; started = true; }
        else for (int i = 0; i < 4; i++) {
            float v = speed[i];
            held[i] = Mathf.SmoothDamp(held[i], air[i], ref v, settle, Mathf.Infinity, deltaTime);
            speed[i] = v;
        }

        Vector3 at = state.CorrectedPosition;
        at.y -= Ahead(eye.Follow, deltaTime);
        state.PositionCorrection -= new Vector3(0f, ahead, 0f);
        float look = manager != null ? manager.LookOffset : 0f;
        float x = Hold(at.x, held.x - besideWall + HalfWide, held.z + besideWall - HalfWide);
        float y = Hold(at.y, held.y - underFloor + HalfHigh + Mathf.Min(0f, look), held.w + overRoof - HalfHigh + Mathf.Max(0f, look));
        Throat.Frame(eye.Follow.position, at, ref x, ref y);
        if (deltaTime > 0f) stillness = Mathf.SmoothDamp(stillness, holds ? 1f : 0f, ref stillSpeed, holds ? StillIn : StillOut, Mathf.Infinity, deltaTime);
        else stillness = holds ? 1f : 0f;
        if (stillness > 0.001f) { x = Mathf.Lerp(x, still.x, stillness); y = Mathf.Lerp(y, still.y, stillness); }
        state.PositionCorrection += new Vector3(x - at.x, y - at.y, 0f);
    }

    private float Ahead(Transform hero, float deltaTime) {
        if (body == null) body = hero.GetComponentInParent<Rigidbody2D>();
        if (body == null || deltaTime <= 0f) return ahead;
        falling = body.linearVelocity.y < -fallSpeed ? falling + deltaTime : 0f;
        bool goes = falling > fallTime;
        ahead = Mathf.SmoothDamp(ahead, goes ? fallAhead : 0f, ref aheadSpeed, goes ? aheadIn : aheadOut, Mathf.Infinity, deltaTime);
        return ahead;
    }

    private static float Hold(float v, float low, float high) => low > high ? (low + high) / 2f : Mathf.Clamp(v, low, high);

    private bool Solid(int x, int y) => map.HasTile(new Vector3Int(x, y, 0));

    // Straight rays through the tiles from where he is: down and up in the columns beside him, left and right in the rows over him.
    // Only those count that start in the air, so the next room behind the wall stays out of it.
    private void Measure() {
        // A place that is drawn says itself what may be seen of it.
        if (PixelRooms.At(map.GetCellCenterWorld(cell), out Rect v)) {
            air = new Vector4(v.xMin + besideWall, v.yMin + underFloor, v.xMax - besideWall, v.yMax - overRoof);
            return;
        }
        int low = cell.y, high = cell.y, left = cell.x, right = cell.x;
        for (int side = -1; side <= 1; side += 2)
            for (int i = 0; i <= 13; i++) {
                int x = cell.x + side * i;
                // A step he could walk up does not end the room.
                int y = cell.y;
                while (y < cell.y + 7 && Solid(x, y)) y++;
                if (Solid(x, y)) break;
                int d = 0, u = 0;
                while (d < Far && !Solid(x, y - d - 1)) d++;
                while (u < Far && !Solid(x, y + u + 1)) u++;
                low = Mathf.Min(low, y - d);
                high = Mathf.Max(high, y + u);
            }
        for (int i = 0; i <= 8; i++) {
            int y = cell.y + i;
            if (Solid(cell.x, y)) break;
            int l = 0, r = 0;
            while (l < Far && !Solid(cell.x - l - 1, y)) l++;
            while (r < Far && !Solid(cell.x + r + 1, y)) r++;
            left = Mathf.Min(left, cell.x - l);
            right = Mathf.Max(right, cell.x + r);
        }
        Vector3 a = map.CellToWorld(new Vector3Int(left, low, 0)), b = map.CellToWorld(new Vector3Int(right + 1, high + 1, 0));
        air = new Vector4(a.x, a.y, b.x, b.y);
    }
}

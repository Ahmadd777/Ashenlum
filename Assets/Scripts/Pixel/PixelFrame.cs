using Cinemachine;
using UnityEngine;
using UnityEngine.Tilemaps;

// Keeps the picture on the room. It measures how far the air goes around the hero and holds the camera so that only a strip of
// rock is seen at the rims; a room smaller than the screen sits in its middle. Works from the tiles, so no room has to be told anything.
[ExecuteAlways]
public class PixelFrame : CinemachineExtension {
    [SerializeField] private float underFloor = 3.5f, overRoof = 2.5f, besideWall = 3.5f;
    [SerializeField] private float settle = 0.28f;

    private const float HalfWide = 20f, HalfHigh = 11.25f;
    private const int Far = 44;

    private Tilemap map;
    private CameraManager manager;
    private Vector3Int cell = new(int.MinValue, 0, 0);
    // Left, bottom, right, top of the air around him: as measured, and as the camera already believes it.
    private Vector4 air, held, speed;
    private bool started;

    protected override void PostPipelineStageCallback(CinemachineVirtualCameraBase eye, CinemachineCore.Stage stage, ref CameraState state, float deltaTime) {
        if (stage != CinemachineCore.Stage.Body || !Application.isPlaying || eye.Follow == null) return;
        if (map == null) {
            map = FindFirstObjectByType<TilemapCollider2D>()?.GetComponent<Tilemap>();
            manager = FindFirstObjectByType<CameraManager>();
            if (map == null) return;
        }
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
        float look = manager != null ? manager.LookOffset : 0f;
        float x = Hold(at.x, held.x - besideWall + HalfWide, held.z + besideWall - HalfWide);
        float y = Hold(at.y, held.y - underFloor + HalfHigh + Mathf.Min(0f, look), held.w + overRoof - HalfHigh + Mathf.Max(0f, look));
        state.PositionCorrection += new Vector3(x - at.x, y - at.y, 0f);
    }

    private static float Hold(float v, float low, float high) => low > high ? (low + high) / 2f : Mathf.Clamp(v, low, high);

    private bool Solid(int x, int y) => map.HasTile(new Vector3Int(x, y, 0));

    // Straight rays through the tiles from where he is: down and up in the columns beside him, left and right in the rows over him.
    // Only those count that start in the air, so the next room behind the wall stays out of it.
    private void Measure() {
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

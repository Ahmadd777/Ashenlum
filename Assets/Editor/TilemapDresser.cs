using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Tilemaps;

// Lays the grass art along every exposed edge of a collision tilemap: strips on straight runs,
// the two corner pieces where runs meet. New regions are carved as plain blocks first, and
// this gives them the hand-placed look of Verdant Hollow in one pass.
//
// Menu: Ashenlum > Dress Selected Tilemap. Running it again replaces its own art only.
public static class TilemapDresser {
    private const string ArtFolder = "Assets/Sprites/World/Ground_Walls/";

    // Measured on the sprites, in units: where the walkable surface or corner sits from the centre.
    private const float StripSurface = 2.18f;
    private const float StripLength = 11.1f;
    private static readonly Vector2 OuterCorner = new Vector2(4.06f, 4.16f);
    private const float OuterArm = 8.4f;
    private static readonly Vector2 InnerCorner = new Vector2(0.43f, -0.29f);
    private const float InnerArm = 5f;

    private const float Scale = 0.8f;
    // Ledges thinner than the art get a squashed strip, or its roots hang far below them.
    private const float ThinScale = 0.35f;
    private const int ThinCells = 3;
    private const int SlimCells = 7;
    private const float SlimScale = 0.42f;

    private struct Run {
        public Vector2 a, b;
        public Vector2Int normal;
        public bool thin;
        // Rock not deep enough to hold two full edges back to back.
        public bool slim;
    }

    [MenuItem("Ashenlum/Dress Selected Tilemap")]
    private static void DressSelected() {
        Tilemap map = Selection.activeGameObject != null ? Selection.activeGameObject.GetComponent<Tilemap>() : null;
        if (map == null) {
            Debug.LogWarning("[TilemapDresser] Select a Tilemap first.");
            return;
        }
        Dress(map, map.cellBounds, Color.white, "WorldArt (auto)");
    }

    public static int Dress(Tilemap map, BoundsInt area, Color tint, string rootName) {
        Transform old = map.transform.parent.Find(rootName);
        if (old != null) Object.DestroyImmediate(old.gameObject);

        Transform root = new GameObject(rootName).transform;
        root.SetParent(map.transform.parent, false);
        Undo.RegisterCreatedObjectUndo(root.gameObject, "Dress tilemap");

        Sprite strip = Load("GroundGrass1"), outer = Load("GroundGrass2"), inner = Load("GroundGrass3");
        List<Run> runs = FindRuns(map, area);

        foreach (Run r in runs) PlaceStrips(root, strip, r, tint);

        // A corner is where the end of a floor or ceiling touches the end of a wall.
        foreach (Run h in runs) {
            if (h.normal.y == 0) continue;
            foreach (Run v in runs) {
                if (v.normal.x == 0 || h.thin || v.thin || h.slim || v.slim) continue;
                foreach (Vector2 p in new[] { h.a, h.b }) {
                    if (p != v.a && p != v.b) continue;

                    // Outer: the wall faces away from the floor. Inner: it rises over the floor.
                    float along = p == h.a ? -1f : 1f;
                    bool isOuter = Mathf.Approximately(along, v.normal.x);
                    float room = Mathf.Min((h.b - h.a).magnitude, (v.b - v.a).magnitude) * 0.5f;

                    if (isOuter) Corner(root, outer, p, OuterCorner, Mathf.Min(Scale, room / OuterArm), v.normal.x > 0, h.normal.y > 0, 5, tint);
                    else Corner(root, inner, p, InnerCorner, Mathf.Min(Scale, room / InnerArm), v.normal.x < 0, h.normal.y > 0, 6, tint);
                }
            }
        }
        return root.childCount;
    }

    // Painting tiles from code leaves the composite's saved outline as it was, and the player
    // falls through the new floor. Off and on again is the only thing that rebuilds it.
    public static void RebuildCollision(Tilemap map) {
        var tiles = map.GetComponent<TilemapCollider2D>();
        var composite = map.GetComponent<CompositeCollider2D>();
        if (tiles == null) return;

        tiles.enabled = false;
        if (composite != null) composite.GenerateGeometry();
        tiles.enabled = true;
        map.RefreshAllTiles();
        tiles.ProcessTilemapChanges();
        if (composite != null) composite.GenerateGeometry();
        EditorUtility.SetDirty(map.gameObject);
    }

    private static Sprite Load(string name) {
        foreach (Object o in AssetDatabase.LoadAllAssetsAtPath(ArtFolder + name + ".png"))
            if (o is Sprite s) return s;
        Debug.LogError("[TilemapDresser] Missing sprite " + name);
        return null;
    }

    private static List<Run> FindRuns(Tilemap map, BoundsInt area) {
        var runs = new List<Run>();
        foreach (Vector2Int n in new[] { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right }) {
            bool horizontal = n.y != 0;
            int outerMin = horizontal ? area.yMin : area.xMin, outerMax = horizontal ? area.yMax : area.xMax;
            int innerMin = horizontal ? area.xMin : area.yMin, innerMax = horizontal ? area.xMax : area.yMax;

            for (int o = outerMin; o < outerMax; o++) {
                int start = int.MinValue;
                for (int i = innerMin; i <= innerMax; i++) {
                    Vector3Int cell = horizontal ? new Vector3Int(i, o, 0) : new Vector3Int(o, i, 0);
                    Vector3Int next = cell + new Vector3Int(n.x, n.y, 0);
                    // The outside of the map is not an edge, only a hole inside it is.
                    bool edge = i < innerMax && map.HasTile(cell) && !map.HasTile(next) && map.cellBounds.Contains(next);

                    if (edge && start == int.MinValue) start = i;
                    // A one-cell ledge joining a wall does not break the wall's grass in two.
                    if (!edge && !horizontal && start != int.MinValue && i + 1 < innerMax && IsLedge(map, next) &&
                        !map.HasTile(next + Vector3Int.up)) continue;
                    if (edge || start == int.MinValue) continue;

                    Vector3Int first = horizontal ? new Vector3Int(start, o, 0) : new Vector3Int(o, start, 0);
                    float face = o + (n.x + n.y > 0 ? 1f : 0f);
                    Vector3 offset = map.CellToWorld(Vector3Int.zero);
                    Vector2 a = horizontal ? new Vector2(start, face) : new Vector2(face, start);
                    Vector2 b = horizontal ? new Vector2(i, face) : new Vector2(face, i);
                    runs.Add(new Run { a = a + (Vector2)offset, b = b + (Vector2)offset, normal = n, thin = Thickness(map, first, n) <= ThinCells || i - start <= 2, slim = Thickness(map, first, n) <= SlimCells || i - start < 7 });
                    start = int.MinValue;
                }
            }
        }
        return runs;
    }

    private static bool IsLedge(Tilemap map, Vector3Int cell) =>
        map.HasTile(cell) && !map.HasTile(cell + Vector3Int.up) && !map.HasTile(cell + Vector3Int.down);

    private static int Thickness(Tilemap map, Vector3Int cell, Vector2Int n) {
        int depth = 0;
        while (depth <= SlimCells && map.HasTile(cell - new Vector3Int(n.x, n.y, 0) * depth)) depth++;
        return depth;
    }

    private static void PlaceStrips(Transform root, Sprite sprite, Run r, Color tint) {
        // A thin ledge is dressed from its top only; its short ends and underside stay dark.
        if (r.thin && r.normal != Vector2Int.up) return;

        float length = (r.b - r.a).magnitude;
        int count = Mathf.Max(1, Mathf.CeilToInt(length / (StripLength * Scale)));
        float step = length / count;
        // On slim rock the top keeps its depth and the other sides become a lip laid over it.
        bool lip = r.slim && r.normal != Vector2Int.up;
        float depth = r.thin ? ThinScale : lip ? SlimScale : Scale;
        Vector2 dir = (r.b - r.a) / length;

        for (int i = 0; i < count; i++) {
            Vector2 surface = r.a + dir * (step * (i + 0.5f));
            SpriteRenderer sr = Piece(root, sprite, surface - (Vector2)r.normal * (StripSurface * depth), r.thin || lip ? 4 : 3, tint);
            sr.transform.rotation = Quaternion.FromToRotation(Vector3.up, new Vector3(r.normal.x, r.normal.y));
            if (r.normal == Vector2Int.down) sr.transform.rotation = Quaternion.Euler(0f, 0f, 180f);
            // A little overlap hides the seams; every other piece mirrored hides the repeat.
            sr.transform.localScale = new Vector3((step + (count > 1 ? 0.5f : 0f)) / StripLength, depth, 1f);
            sr.flipX = i % 2 == 1;
        }
    }

    // The sprites face right and up; mirror them for the other corners.
    private static void Corner(Transform root, Sprite sprite, Vector2 p, Vector2 corner, float scale, bool right, bool up, int order, Color tint) {
        Vector2 offset = new Vector2(right ? corner.x : -corner.x, up ? corner.y : -corner.y) * scale;
        SpriteRenderer sr = Piece(root, sprite, p - offset, order, tint);
        sr.transform.localScale = new Vector3(right ? scale : -scale, up ? scale : -scale, 1f);
    }

    private static SpriteRenderer Piece(Transform root, Sprite sprite, Vector2 position, int order, Color tint) {
        var sr = new GameObject(sprite.name).AddComponent<SpriteRenderer>();
        sr.transform.SetParent(root, false);
        sr.transform.position = position;
        sr.sprite = sprite;
        sr.sortingOrder = order;
        sr.color = tint;
        return sr;
    }
}
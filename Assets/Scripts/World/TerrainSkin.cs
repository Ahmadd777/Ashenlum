using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Tilemaps;

// Dresses a tilemap as natural rock. The tiles stay what he stands on; this draws over them: a stone
// face that darkens with depth, and different edges for floors, walls and roofs, so he can always
// tell them apart. Built from the tiles when the scene opens, so it can never disagree with them.
[ExecuteAlways]
[RequireComponent(typeof(Tilemap))]
public class TerrainSkin : MonoBehaviour {
    [Serializable]
    public struct Mood {
        public Rect area;
        public Color tint;
    }

    [SerializeField] private Material rock;
    [SerializeField] private Material edges;
    [SerializeField] private Color surface = new Color(0.42f, 0.52f, 0.72f);
    [SerializeField] private Color deep = new Color(0.05f, 0.065f, 0.12f);
    // How fast the stone goes dark behind its edge. 1 shows the stones, 3 leaves only a lit rim.
    [SerializeField] private float falloff = 1f;
    [SerializeField] private int rockOrder = 0;
    [SerializeField] private int edgeOrder = 1;
    [SerializeField] private int floorOrder = 3;
    // Rooms with their own colour. The change is spread over a few units.
    [SerializeField] private Mood[] moods = new Mood[0];
    // The wall behind a closed room, one colour running into the next. No wall means open sky.
    [SerializeField] private Mood[] backs = new Mood[0];
    [SerializeField] private int backOrder = -19;

    private const int Chunk = 48, MaxDepth = 6;
    private const float Texture = 16f; // Units before the pictures repeat.
    private const float Above = 1.5f, Below = 2.5f; // An edge picture, measured from its surface line.

    private enum Edge { Floor, Wall, Roof }

    private int w, h;
    private Vector2 origin;
    private bool[] solid;
    private int[] depth, cover;
    private readonly List<Mesh> meshes = new();
    private readonly List<GameObject> parts = new();

    private void OnEnable() => Build();
    private void OnDisable() => Clear();

    [ContextMenu("Rebuild")]
    public void Build() {
        Clear();
        if (rock == null || edges == null) return;
        Read();
        for (int cy = 0; cy < h; cy += Chunk) for (int cx = 0; cx < w; cx += Chunk) Face(cx, cy);
        Edges();
        Backs();
        solid = null; depth = null; cover = null;
    }

    private void Clear() {
        foreach (GameObject go in parts) if (go != null) { if (Application.isPlaying) Destroy(go); else DestroyImmediate(go); }
        foreach (Mesh m in meshes) if (m != null) { if (Application.isPlaying) Destroy(m); else DestroyImmediate(m); }
        parts.Clear();
        meshes.Clear();
    }

    private void Read() {
        var map = GetComponent<Tilemap>();
        BoundsInt b = map.cellBounds;
        w = b.size.x; h = b.size.y;
        origin = map.CellToWorld(b.min);
        TileBase[] tiles = map.GetTilesBlock(b);
        solid = new bool[w * h];
        depth = new int[w * h];
        cover = new int[w * h];
        var queue = new Queue<int>();
        for (int i = 0; i < solid.Length; i++) {
            solid[i] = tiles[i] != null;
            depth[i] = solid[i] ? MaxDepth : 0;
            if (!solid[i]) queue.Enqueue(i);
        }
        while (queue.Count > 0) {
            int i = queue.Dequeue(), x = i % w, y = i / w, next = depth[i] + 1;
            if (next >= MaxDepth) continue;
            for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) {
                int nx = x + dx, ny = y + dy;
                if (nx < 0 || ny < 0 || nx >= w || ny >= h || depth[ny * w + nx] <= next) continue;
                depth[ny * w + nx] = next;
                queue.Enqueue(ny * w + nx);
            }
        }
        // How much rock lies on top: light comes from above.
        for (int x = 0; x < w; x++) for (int y = h - 1, n = 4; y >= 0; y--) cover[y * w + x] = n = solid[y * w + x] ? Mathf.Min(n + 1, 4) : 0;
    }

    private bool Solid(int x, int y) => x < 0 || y < 0 || x >= w || y >= h || solid[y * w + x];
    private int Depth(int x, int y) => x < 0 || y < 0 || x >= w || y >= h ? MaxDepth : depth[y * w + x];
    private int Cover(int x, int y) => x < 0 || y < 0 || x >= w || y >= h ? 4 : cover[y * w + x];
    // Halves of cells: i and j count half units.
    private bool Half(int i, int j) => Solid(i >> 1, j >> 1);

    private static float Noise(float a, float b) => Mathf.PerlinNoise(a + 731.3f, b + 217.9f);

    // Where a corner of the grid is really drawn. A floor stays true to its collider, or he would
    // float; walls and roofs may wander.
    private Vector2 Point(int i, int j) {
        Vector2 p = origin + new Vector2(i, j) * 0.5f;
        bool bl = Half(i - 1, j - 1), br = Half(i, j - 1), tl = Half(i - 1, j), tr = Half(i, j);
        int n = (bl ? 1 : 0) + (br ? 1 : 0) + (tl ? 1 : 0) + (tr ? 1 : 0);
        if (n == 0 || n == 4) return p;
        if (n == 2) {
            float rough = Noise(p.x * 0.31f, p.y * 0.31f) * 0.6f + Noise(p.x * 1.1f, p.y * 1.1f) * 0.4f;
            if (bl && br) p.y += (rough - 0.6f) * 0.12f;
            else if (tl && tr) p.y -= Mathf.LerpUnclamped(-0.25f, 0.75f, rough);
            else if (br && tr) p.x -= Mathf.LerpUnclamped(-0.3f, 0.6f, rough);
            else if (bl && tl) p.x += Mathf.LerpUnclamped(-0.3f, 0.6f, rough);
        }
        else if (n == 1) {
            bool below = bl || br;
            p.x += (bl || tl ? -1f : 1f) * (below ? 0.18f : 0.3f);
            p.y += below ? -0.08f : 0.28f;
        }
        return p;
    }

    private Color Tint(Vector2 p) {
        Color c = Color.white;
        foreach (Mood m in moods) {
            float dx = Mathf.Max(m.area.xMin - p.x, p.x - m.area.xMax), dy = Mathf.Max(m.area.yMin - p.y, p.y - m.area.yMax);
            float t = 1f - Mathf.Clamp01(Mathf.Max(dx, dy) / 5f);
            if (t > 0f) c = Color.Lerp(c, m.tint, t);
        }
        return c;
    }

    private Color Shade(int i, int j) {
        float d = 0f, top = 0f;
        for (int dy = -1; dy <= 0; dy++) for (int dx = -1; dx <= 0; dx++) {
            d += Depth((i + dx) >> 1, (j + dy) >> 1);
            top += Cover((i + dx) >> 1, (j + dy) >> 1);
        }
        Vector2 p = origin + new Vector2(i, j) * 0.5f;
        // Uneven, so the light does not end along a ruler.
        float t = Mathf.Clamp01((d * 0.25f - 0.4f + (Noise(p.x * 0.17f, p.y * 0.17f) - 0.5f) * 1.8f) / (MaxDepth - 1.6f));
        if (d >= MaxDepth * 4) t = 1f;
        Color c = Color.Lerp(surface * Mathf.Lerp(1.15f, 0.72f, top / 16f), deep, 1f - Mathf.Pow(1f - t, 2f * falloff)) * Tint(p);
        c.a = 1f;
        return c;
    }

    // THE STONE FACE

    private void Face(int cx, int cy) {
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var col = new List<Color>(); var tri = new List<int>();
        int span = Chunk * 2 + 1;
        var known = new int[span * span];
        int Vertex(int i, int j) {
            int key = (j - cy * 2) * span + i - cx * 2;
            if (known[key] > 0) return known[key] - 1;
            Vector2 p = Point(i, j);
            v.Add(new Vector3(p.x, p.y, 0.06f));
            uv.Add(p / Texture);
            col.Add(Shade(i, j));
            known[key] = v.Count;
            return v.Count - 1;
        }
        void Quad(int i, int j, int wide, int high) {
            int a = Vertex(i, j), b = Vertex(i, j + high), c = Vertex(i + wide, j + high), d = Vertex(i + wide, j);
            tri.Add(a); tri.Add(b); tri.Add(c); tri.Add(a); tri.Add(c); tri.Add(d);
        }
        for (int y = cy; y < Mathf.Min(cy + Chunk, h); y++)
            for (int x = cx, end = Mathf.Min(cx + Chunk, w); x < end; x++) {
                int d = Depth(x, y);
                if (d == 0) continue;
                if (d == MaxDepth) {
                    int from = x;
                    while (x + 1 < end && Depth(x + 1, y) == MaxDepth) x++;
                    Quad(from * 2, y * 2, (x - from + 1) * 2, 2);
                }
                else if (d > 2) Quad(x * 2, y * 2, 2, 2);
                else for (int k = 0; k < 4; k++) Quad(x * 2 + k % 2, y * 2 + k / 2, 1, 1);
            }
        Part("Rock", v, uv, col, tri, rock, rockOrder);
    }

    private void Backs() {
        if (backs.Length == 0) return;
        const float cell = 2f, fade = 5f;
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var col = new List<Color>(); var tri = new List<int>();
        int across = Mathf.CeilToInt(w / cell) + 1, up = Mathf.CeilToInt(h / cell) + 1;
        for (int j = 0; j < up; j++) for (int i = 0; i < across; i++) {
            Vector2 p = origin + new Vector2(i, j) * cell;
            float sum = 0f, most = 0f;
            Color c = Color.clear;
            foreach (Mood m in backs) {
                float dx = Mathf.Max(m.area.xMin - p.x, p.x - m.area.xMax), dy = Mathf.Max(m.area.yMin - p.y, p.y - m.area.yMax);
                float t = 1f - Mathf.Clamp01((Mathf.Max(dx, dy) + 1f) / fade);
                sum += t;
                most = Mathf.Max(most, t);
                c += m.tint * t;
            }
            if (sum > 0f) c /= sum;
            c *= 0.85f + Noise(p.x * 0.07f, p.y * 0.07f) * 0.5f;
            c.a = Mathf.Clamp01(most * 1.5f);
            v.Add(new Vector3(p.x, p.y, 0.07f));
            uv.Add(p / (Texture * 1.7f));
            col.Add(c);
        }
        for (int j = 0; j + 1 < up; j++) for (int i = 0; i + 1 < across; i++) {
            int a = j * across + i, b = a + across;
            if (col[a].a + col[a + 1].a + col[b].a + col[b + 1].a <= 0f) continue;
            tri.AddRange(new[] { a, b, b + 1, a, b + 1, a + 1 });
        }
        Part("Back wall", v, uv, col, tri, rock, backOrder);
    }

    // THE EDGES

    private class Strip {
        public readonly List<Vector3> v = new();
        public readonly List<Vector2> uv = new();
        public readonly List<Color> col = new();
        public readonly List<int> tri = new();
    }

    private void Edges() {
        var strips = new Dictionary<(int, bool), Strip>();
        Strip For(int x, bool floor) {
            var key = (x / Chunk, floor);
            if (!strips.TryGetValue(key, out Strip s)) strips[key] = s = new Strip();
            return s;
        }
        for (int y = 0; y < h; y++)
            foreach (int up in new[] { 1, -1 })
                for (int x = 0; x < w; x++) {
                    bool Is(int c) => c < w && Solid(c, y) && !Solid(c, y + up);
                    if (!Is(x)) continue;
                    int from = x;
                    while (Is(x + 1)) x++;
                    Run(For(from, up > 0), up > 0 ? Edge.Floor : Edge.Roof, from * 2, (x + 1) * 2, y * 2 + (up > 0 ? 2 : 0), new Vector2(0f, up), !Solid(from - 1, y), !Solid(x + 1, y));
                }
        for (int x = 0; x < w; x++)
            foreach (int side in new[] { 1, -1 })
                for (int y = 0; y < h; y++) {
                    bool Is(int c) => c < h && Solid(x, c) && !Solid(x + side, c);
                    if (!Is(y)) continue;
                    int from = y;
                    while (Is(y + 1)) y++;
                    Run(For(x, false), Edge.Wall, from * 2, (y + 1) * 2, x * 2 + (side > 0 ? 2 : 0), new Vector2(side, 0f), false, false);
                }
        foreach (var s in strips) Part(s.Key.Item2 ? "Floor edge" : "Edge", s.Value.v, s.Value.uv, s.Value.col, s.Value.tri, edges, s.Key.Item2 ? floorOrder : edgeOrder);
    }

    private void Run(Strip s, Edge kind, int a, int b, int line, Vector2 n, bool openStart, bool openEnd) {
        bool wall = kind == Edge.Wall;
        // Each stretch starts somewhere else in the picture, or a staircase shows the same tuft on every step.
        float u = Noise(a * 7.7f, line * 3.1f) * 4f;
        Vector2 last = default;
        bool first = true;

        void Add(Vector2 p, Vector2 normal, float size, float below, int i) {
            if (!first) u += Vector2.Distance(p, last) / Texture;
            last = p;
            float middle = 1f - ((int)kind * 256f + 96f) / 768f, unit = 64f / 768f, inset = 1f / 768f;
            int at = s.v.Count;
            Vector2 o = p + normal * (Above * size), q = p - normal * (below * size);
            s.v.Add(new Vector3(o.x, o.y, 0.05f)); s.v.Add(new Vector3(q.x, q.y, 0.05f));
            s.uv.Add(new Vector2(u, middle + Above * unit - inset)); s.uv.Add(new Vector2(u, middle - below * unit + inset));
            Color c = Tint(p); c.a = 1f;
            s.col.Add(c); s.col.Add(c);
            if (!first) {
                // The face must look at the camera whichever way the edge runs.
                Vector3 A = s.v[at - 2], B = s.v[at - 1], C = s.v[at];
                bool clockwise = (B.x - A.x) * (C.y - A.y) - (B.y - A.y) * (C.x - A.x) < 0f;
                if (clockwise) s.tri.AddRange(new[] { at - 2, at - 1, at, at, at - 1, at + 1 });
                else s.tri.AddRange(new[] { at - 2, at, at - 1, at, at + 1, at - 1 });
            }
            first = false;
        }
        // The grass spills round an open corner and thins out down the wall.
        void Spill(Vector2 p, float side, bool outward) {
            var way = new (Vector2 at, float turn, float size)[] {
                (new Vector2(0.1f, -0.06f), 45f, 0.95f), (new Vector2(0.15f, -0.4f), 85f, 0.8f), (new Vector2(0.12f, -1f), 90f, 0.5f), (new Vector2(0f, -1.7f), 90f, 0.04f) };
            for (int k = 0; k < way.Length; k++) {
                var (at, turn, size) = way[outward ? k : way.Length - 1 - k];
                float r = turn * Mathf.Deg2Rad;
                Add(p + new Vector2(at.x * side, at.y), new Vector2(Mathf.Sin(r) * side, Mathf.Cos(r)), size, 0.9f, 0);
            }
        }

        if (kind == Edge.Floor && openStart) Spill(Point(a, line), -1f, false);
        for (int i = a; i <= b; i++) {
            Vector2 p = wall ? Point(line, i) : Point(i, line);
            // Never draw past the far side of a thin wall.
            int thick = 0, c = Mathf.Clamp(i, a, b - 1) >> 1, l = (wall ? n.x > 0f : n.y > 0f) ? (line >> 1) - 1 : line >> 1, step = (wall ? n.x : n.y) > 0f ? -1 : 1;
            while (thick < 3 && (wall ? Solid(l + step * thick, c) : Solid(c, l + step * thick))) thick++;
            Add(p, n, 1f, Mathf.Min(Below, thick - 0.15f), i);
        }
        if (kind == Edge.Floor && openEnd) Spill(Point(b, line), 1f, true);
    }

    private void Part(string title, List<Vector3> v, List<Vector2> uv, List<Color> col, List<int> tri, Material material, int order) {
        if (tri.Count == 0) return;
        var mesh = new Mesh { name = title, indexFormat = IndexFormat.UInt32, hideFlags = HideFlags.HideAndDontSave };
        mesh.SetVertices(v);
        mesh.SetUVs(0, uv);
        // Sprites convert their colour themselves. A mesh has to be told.
        if (QualitySettings.activeColorSpace == ColorSpace.Linear) for (int i = 0; i < col.Count; i++) col[i] = col[i].linear;
        mesh.SetColors(col);
        mesh.SetTriangles(tri, 0);
        mesh.RecalculateBounds();
        meshes.Add(mesh);

        // Never saved: the scene holds the tiles, and the tiles say it all.
        var go = new GameObject(title) { hideFlags = HideFlags.HideAndDontSave };
        go.transform.SetParent(transform, false);
        go.transform.position = Vector3.zero;
        go.AddComponent<MeshFilter>().sharedMesh = mesh;
        var r = go.AddComponent<MeshRenderer>();
        r.sharedMaterial = material;
        r.shadowCastingMode = ShadowCastingMode.Off;
        r.sortingOrder = order;
        parts.Add(go);
    }
}

using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// The ice where it can be broken. Whoever strikes it hard asks for a crack; a moment later the ground is gone there, on both sides, and
// what stood on it goes down with it. After a while it freezes over again.
public class ThinIce : MonoBehaviour {
    [Tooltip("The ice as it is drawn, from above and from below")] [SerializeField] private SpriteRenderer[] ices;
    [Tooltip("What he stands on: the same pieces on both sides")] [SerializeField] private PolygonCollider2D[] slabs;
    [Tooltip("Left and right end of every stretch with nothing on either side")] [SerializeField] private Vector2[] free;
    [SerializeField] private Sprite[] cracks, gaps, film;
    [SerializeField] private Sprite rim;
    [Tooltip("Things on the ice that go down with it")] [SerializeField] private SpriteRenderer[] loose;
    [SerializeField] private float half = 2.3f;

    private class Gap { public float at; public bool open; }

    public static ThinIce Here { get; private set; }

    private readonly List<Gap> gapsNow = new();
    private readonly List<Vector2[]> whole = new();
    private readonly HashSet<SpriteRenderer> gone = new();
    private LakeTwins twins;

    private void Awake() {
        Here = this;
        foreach (PolygonCollider2D s in slabs) whole.Add(s.GetPath(0));
        foreach (SpriteRenderer r in ices) r.maskInteraction = SpriteMaskInteraction.VisibleOutsideMask;
    }

    private void Start() => twins = FindFirstObjectByType<LakeTwins>();

    private void OnDestroy() { if (Here == this) Here = null; }

    public bool Breaks(float x) {
        foreach (Vector2 f in free) if (x > f.x + half && x < f.y - half) return true;
        return false;
    }

    public bool Open(float x) {
        foreach (Gap g in gapsNow) if (g.open && Mathf.Abs(x - g.at) < half) return true;
        return false;
    }

    // The nearest hole that is open now, for whoever plays it for a test.
    public float Nearest(float x) {
        float best = float.NaN;
        foreach (Gap g in gapsNow) if (g.open && (float.IsNaN(best) || Mathf.Abs(g.at - x) < Mathf.Abs(best - x))) best = g.at;
        return best;
    }

    // Cracks for as long as he is warned, then it is open for as long as it stays. False where the ice is too thick for that.
    public bool Break(float x, float warning, float stays) {
        if (!Breaks(x)) return false;
        x = Mathf.Round(x * 16f) / 16f;
        foreach (Gap g in gapsNow) if (Mathf.Abs(g.at - x) < half) return false;
        StartCoroutine(Go(x, warning, stays));
        return true;
    }

    // Everything that is open now freezes over at once.
    public void Heal() => healed = Time.time;
    private float healed = -1f;

    private IEnumerator Go(float x, float warning, float stays) {
        Lake lake = Lake.Here;
        var g = new Gap { at = x };
        gapsNow.Add(g);
        var root = new GameObject("Broken ice").transform;
        root.SetParent(transform, false);
        var looks = new List<SpriteRenderer>();
        var skins = new List<SpriteRenderer>();
        var masks = new List<SpriteMask>();
        foreach (bool below in new[] { false, true }) {
            looks.Add(Look(root, new Vector2(x, lake.Middle(below)), 1, below));
            SpriteRenderer skin = Look(root, new Vector2(x - 2.5f, lake.Middle(below)), -1, below);
            skin.enabled = false;
            skins.Add(skin);
            var m = new GameObject("Gap").AddComponent<SpriteMask>();
            m.transform.SetParent(root, false);
            m.transform.position = new Vector3(x, lake.Middle(below), 0f);
            if (below) m.transform.localScale = new Vector3(1f, -1f, 1f);
            masks.Add(m);
        }

        SoundManager.PlayFrom(SoundId.GlassBreak, new Vector2(x, lake.Level(Lake.Below)));
        for (float t = 0f; t < warning; t += Time.deltaTime) {
            Sprite s = cracks[Mathf.Min((int)(t / warning * cracks.Length), cracks.Length - 1)];
            foreach (SpriteRenderer r in looks) r.sprite = s;
            yield return null;
        }

        // GONE
        g.open = true;
        float born = Time.time;
        foreach (SpriteRenderer r in looks) r.sprite = rim;
        foreach (SpriteRenderer r in skins) r.enabled = true;
        foreach (SpriteMask m in masks) m.sprite = gaps[^1];
        Cut();
        Sink(x);
        SoundManager.PlayFrom(SoundId.Break, new Vector2(x, lake.Level(Lake.Below)));
        SoundManager.PlayFrom(SoundId.Splash, new Vector2(x, lake.Level(Lake.Below)));
        IceBits.At(new Vector2(x, lake.Level(Lake.Below)), 22, 2.2f, 13f);
        while (Time.time - born < stays && healed < born) { Skin(skins); yield return null; }

        // It grows together from both rims. Nobody is shut in: the ground is there only when the last of it is closed.
        SoundManager.PlayFrom(SoundId.GlassBreak, new Vector2(x, lake.Level(Lake.Below)));
        for (int i = gaps.Length - 2; i >= 0; i--) {
            foreach (SpriteMask m in masks) m.sprite = gaps[i];
            foreach (SpriteRenderer r in looks) r.sprite = cracks[Mathf.Min(i, cracks.Length - 1)];
            for (float t = 0f; t < 0.28f; t += Time.deltaTime) { Skin(skins); yield return null; }
        }
        g.open = false;
        gapsNow.Remove(g);
        Cut();
        foreach (SpriteMask m in masks) m.enabled = false;
        foreach (SpriteRenderer r in skins) r.enabled = false;
        for (float t = 0f; t < 0.8f; t += Time.deltaTime) {
            foreach (SpriteRenderer r in looks) r.color = new Color(1f, 1f, 1f, 1f - t / 0.8f);
            yield return null;
        }
        Destroy(root.gameObject);
    }

    private void Skin(List<SpriteRenderer> skins) {
        foreach (SpriteRenderer r in skins) r.sprite = film[(int)(Time.time * 8f) % film.Length];
    }

    private static SpriteRenderer Look(Transform root, Vector2 at, int order, bool below) {
        var r = new GameObject("Look").AddComponent<SpriteRenderer>();
        r.transform.SetParent(root, false);
        r.transform.position = at;
        r.sharedMaterial = PixelWorld.Plain;
        r.sortingOrder = order;
        r.flipY = below;
        return r;
    }

    // Every slab without the stretches that are open now.
    private void Cut() {
        float[] at = gapsNow.Where(g => g.open).Select(g => g.at).OrderBy(v => v).ToArray();
        for (int i = 0; i < slabs.Length; i++) {
            Vector2[] w = whole[i];
            float left = w.Min(p => p.x), right = w.Max(p => p.x), top = w.Max(p => p.y), under = w.Min(p => p.y), from = left;
            var paths = new List<Vector2[]>();
            foreach (float x in at) {
                if (x + half < from || x - half > right) continue;
                if (x - half > from + 0.3f) paths.Add(Piece(from, x - half, top, under));
                from = x + half;
            }
            if (paths.Count == 0 && from == left) { slabs[i].pathCount = 1; slabs[i].SetPath(0, w); continue; }
            if (right > from + 0.3f) paths.Add(Piece(from, right, top, under));
            slabs[i].pathCount = paths.Count;
            for (int k = 0; k < paths.Count; k++) slabs[i].SetPath(k, paths[k]);
        }
    }

    private static Vector2[] Piece(float a, float b, float top, float under) => new[] { new Vector2(a, top), new Vector2(b, top), new Vector2(b - 0.1f, under), new Vector2(a + 0.1f, under) };

    private void Sink(float x) {
        foreach (SpriteRenderer r in loose) {
            if (r == null || gone.Contains(r)) continue;
            Bounds b = r.bounds;
            if (Mathf.Abs(b.center.x - x) > half + b.extents.x * 0.6f) continue;
            gone.Add(r);
            if (twins != null) twins.Loosen(r);
            StartCoroutine(Down(r));
        }
    }

    private IEnumerator Down(SpriteRenderer r) {
        Vector3 at = r.transform.position;
        float tall = r.bounds.size.y + 1.5f;
        // Whoever only watched wakes no more.
        if (r.TryGetComponent(out LakeWatcher w)) w.enabled = false;
        for (float t = 0f; t < 0.9f; t += Time.deltaTime) {
            float k = t / 0.9f;
            r.transform.position = at + Vector3.down * (Mathf.Round(tall * k * k * 16f) / 16f);
            r.color = new Color(1f, 1f, 1f, 1f - Mathf.Clamp01((k - 0.35f) / 0.5f));
            yield return null;
        }
        r.enabled = false;
    }
}

using System.Collections.Generic;
using UnityEngine;

// Everything on one side hangs under the ice of the other. He himself has somebody down there who walks with him, foot against foot,
// with a cold flame. When he falls through a hole the two of them meet in the skin of the water.
// Who comes later (a spark, a foe that wakes) is found within half a second.
[DefaultExecutionOrder(1100)]
public class LakeTwins : MonoBehaviour {
    [SerializeField] private Material pale;
    [Tooltip("What never moves or changes: copied once")] [SerializeField] private Transform[] still;
    [Tooltip("Has no twin")] [SerializeField] private Transform[] without;
    [SerializeField] private Color day = Color.white, night = Color.white;

    private class Pair { public SpriteRenderer of, twin; public bool fixedOne, hero; }

    private const float Look = 0.5f, Near = 30f;
    private readonly List<Pair> pairs = new();
    private readonly HashSet<SpriteRenderer> known = new();
    private Transform view, hero;
    private float next;

    // Something that never moved begins to.
    public void Loosen(SpriteRenderer r) {
        foreach (Pair p in pairs) if (p.of == r) p.fixedOne = false;
    }

    // It has gone its own way: nobody walks under him now.
    public bool Alone { get; set; }
    // He gave it some of his light. Since then its fire is as warm as his.
    public bool Warm { get; set; }

    // Where his other self hangs, for whoever wants to look at it.
    public SpriteRenderer Other { get; private set; }

    private void LateUpdate() {
        Lake lake = Lake.Here;
        if (lake == null) return;
        if (view == null) {
            Camera cam = FindFirstObjectByType<Camera>();
            if (cam == null) return;
            view = cam.transform;
            hero = GameObject.FindGameObjectWithTag("Player")?.transform;
        }
        if (Time.time >= next) { next = Time.time + Look; Gather(lake); }
        for (int i = pairs.Count - 1; i >= 0; i--) {
            Pair p = pairs[i];
            if (p.of == null) {
                known.Remove(p.of);
                if (p.twin != null) Destroy(p.twin.gameObject);
                pairs.RemoveAt(i);
                continue;
            }
            if (!p.fixedOne) Copy(p, lake);
        }
    }

    private void Gather(Lake lake) {
        foreach (SpriteRenderer r in FindObjectsByType<SpriteRenderer>(FindObjectsSortMode.None)) {
            if (known.Contains(r)) continue;
            known.Add(r);
            bool his = hero != null && Under(r.transform, hero);
            if (Under(r.transform, transform) || Any(without, r.transform) || his && r.name == "Shadow") continue;
            var t = new GameObject("Twin of " + r.name).AddComponent<SpriteRenderer>();
            t.transform.SetParent(transform, false);
            var p = new Pair { of = r, twin = t, fixedOne = Any(still, r.transform), hero = his };
            if (p.hero && Other == null) Other = t;
            Copy(p, lake);
            pairs.Add(p);
        }
    }

    private void Copy(Pair p, Lake lake) {
        SpriteRenderer r = p.of, t = p.twin;
        Vector3 at = r.transform.position;
        // Shown is only what is really drawn: his own picture can be replaced by a lower one.
        t.enabled = !(p.hero && Alone) && r.enabled && r.gameObject.activeInHierarchy && !r.forceRenderingOff && (p.fixedOne || view == null || Mathf.Abs(at.x - view.position.x) < Near);
        if (!t.enabled) return;
        bool below = lake.IsBelow(at.y);
        t.sprite = r.sprite;
        t.flipX = r.flipX;
        t.flipY = !r.flipY;
        t.color = p.hero ? r.color : r.color * (below ? night : day);
        t.sharedMaterial = p.hero && pale != null && !Warm ? pale : r.sharedMaterial;
        t.sortingLayerID = r.sortingLayerID;
        t.sortingOrder = r.sortingOrder;
        t.maskInteraction = r.maskInteraction;
        if (r.drawMode != SpriteDrawMode.Simple) { t.drawMode = r.drawMode; t.size = r.size; }
        // What stands on the other side is seen under the ice of this one. Only he has somebody who walks along with him on it.
        Vector2 over = p.hero ? new Vector2(at.x, 2f * lake.Middle(below) - at.y) : lake.Over(at);
        t.transform.position = new Vector3(over.x, over.y, at.z);
        t.transform.rotation = Quaternion.Euler(0f, 0f, -r.transform.eulerAngles.z);
        t.transform.localScale = r.transform.lossyScale;
    }

    private static bool Any(Transform[] roots, Transform t) {
        foreach (Transform r in roots) if (r != null && Under(t, r)) return true;
        return false;
    }

    private static bool Under(Transform t, Transform root) => t == root || t.IsChildOf(root);
}

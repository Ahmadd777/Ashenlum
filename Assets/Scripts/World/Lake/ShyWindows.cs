using UnityEngine;

// The town under the ice is lived in. Where he comes by, the lights go out, one after the other, and come back when he is gone.
public class ShyWindows : MonoBehaviour {
    [SerializeField] private Vector2[] at;
    [SerializeField] private Sprite lit, someone;
    [SerializeField] private Material material;
    [SerializeField] private float near = 5.5f, back = 2.4f;
    [SerializeField] private int order = 3;

    private SpriteRenderer[] panes, twins;
    private float[] dark;
    private Transform hero;

    private void Start() {
        hero = GameObject.FindGameObjectWithTag("Player")?.transform;
        panes = new SpriteRenderer[at.Length];
        twins = new SpriteRenderer[at.Length];
        dark = new float[at.Length];
        for (int i = 0; i < at.Length; i++) {
            panes[i] = Make(at[i], false, i);
            if (Lake.Here != null) twins[i] = Make(Lake.Here.Over(at[i]), true, i);
        }
    }

    private SpriteRenderer Make(Vector2 where, bool hangs, int i) {
        var r = new GameObject("Window").AddComponent<SpriteRenderer>();
        r.transform.SetParent(transform, false);
        r.transform.position = where;
        // In every fifth somebody stands and looks out.
        r.sprite = i % 5 == 2 ? someone : lit;
        r.flipY = hangs;
        r.sharedMaterial = material;
        r.sortingOrder = order;
        return r;
    }

    private void Update() {
        if (hero == null || !Lake.Below) return;
        Vector2 him = hero.position;
        for (int i = 0; i < at.Length; i++) {
            float far = (at[i] - him).magnitude;
            // Never all at once: every house has its own nerves.
            float nerve = near * (0.7f + 0.3f * ((i * 37) % 10) / 9f);
            dark[i] = far < nerve ? back * (0.7f + 0.6f * ((i * 53) % 10) / 9f) : dark[i] - Time.deltaTime;
            bool on = dark[i] <= 0f;
            if (panes[i].enabled == on) continue;
            panes[i].enabled = on;
            if (twins[i] != null) twins[i].enabled = on;
        }
    }
}

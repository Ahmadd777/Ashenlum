using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// What he grows and the first gardener wants to cut. It grows with the sleeper's breath: every time she breathes in it is a piece taller, and after two breaths it blooms.
// A bloom is safe. It tears at the gardener, and then it stands there and carries him for the rest of the fight. Bindweed next to it takes its light, and it waits.
public class Sprout : Sown {
    [SerializeField] private LiftBasket step;
    [SerializeField] private Collider2D top;
    [SerializeField] private Sprite[] grows, opens, blooms, cuts;
    [SerializeField] private float height = 4.65f;
    [Tooltip("So many breaths until it blooms")] [SerializeField] private float breaths = 1.8f;
    [Tooltip("Bindweed nearer than this holds it back")] [SerializeField] private float choke = 2.6f;
    [Tooltip("The hotter he burns, the faster it grows: whole, cracked, nearly out")] [SerializeField] private float[] warmth = { 1f, 1.2f, 1.6f };

    public static readonly Color[] Leaf = { new(0.65f, 0.82f, 0.35f), new(0.37f, 0.6f, 0.24f), new(0.21f, 0.39f, 0.18f) };
    public static readonly Color[] Petal = { new(1f, 0.78f, 0.6f), new(1f, 0.54f, 0.35f), new(0.85f, 0.25f, 0.18f) };

    private static readonly List<Sprout> all = new();
    private static int kinds;

    private PlayerHealth him;
    private float grown, breath, hurry;
    private int shown = -1;
    private bool done;

    public System.Action<Sprout> Opened;
    // It has taken root and can still be cut.
    public bool Grows => Down && !done;
    public bool Bloomed { get; private set; }
    public float Grown => grown;
    public bool Choked => Grows && Bindweed.Near(X, choke);

    private void OnEnable() => all.Add(this);
    private void OnDisable() => all.Remove(this);

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) him = p.GetComponentInParent<PlayerHealth>();
        top.enabled = false;
    }

    public static Sprout Nearest(float x) {
        Sprout best = null;
        foreach (Sprout s in all) if (s.Grows && (best == null || Mathf.Abs(s.X - x) < Mathf.Abs(best.X - x))) best = s;
        return best;
    }

    // How many are on their way, the ones in the air too.
    public static int Coming() {
        int n = 0;
        foreach (Sprout s in all) if (!s.done) n++;
        return n;
    }

    public static bool Taken(float x, float room) {
        foreach (Sprout s in all) if (Mathf.Abs(s.X - x) < room) return true;
        return false;
    }

    public static void Mow(float a, float b) {
        foreach (Sprout s in all.ToArray()) if (s.Grows && s.X > Mathf.Min(a, b) && s.X < Mathf.Max(a, b)) s.Cut();
    }

    // It does not wait for a breath: at the beginning, where the spear was, and at the end, when nobody is left to hold it back.
    public void Hurry(float share) => hurry = share;
    public static void HurryAll() { foreach (Sprout s in all) s.Hurry(2f); }

    protected override void Landed() {
        breath = Sleeper.Breath;
        IceBits.At(new Vector2(X, Ground), 6, 0.5f, 5f, Leaf);
        SoundManager.PlayFrom(SoundId.MotherReed, transform.position);
        Show();
    }

    protected override void Update() {
        base.Update();
        if (!Grows) return;
        float b = Sleeper.Breath, up = Mathf.Max(0f, b - breath) / breaths;
        breath = b;
        bool held = Choked;
        if (him != null) up *= warmth[(int)him.CurrentStabilityState];
        if (hurry > grown) up = Mathf.Max(up, 0.75f * Time.deltaTime);
        if (!held) grown = hurry > 0f && hurry < 1f ? Mathf.Min(hurry, grown + up) : grown + up;
        look.color = held ? new Color(0.62f, 0.58f, 0.7f) : Color.white;
        Show();
        if (grown >= 1f) StartCoroutine(Open());
    }

    private void Show() {
        int now = Mathf.Clamp((int)(grown * grows.Length), 0, grows.Length - 1);
        if (now == shown) return;
        shown = now;
        look.sprite = grows[now];
        if (now > 0) IceBits.At(new Vector2(X, Ground + 0.6f * now), 3, 0.4f, 4f, Leaf);
    }

    private void FixedUpdate() {
        if (Down) step.Go(Sleeper.GroundAt(X) + (Bloomed ? height : 0f));
    }

    private IEnumerator Open() {
        done = true;
        look.color = Color.white;
        look.sprite = opens[0];
        SoundManager.PlayFrom(SoundId.Reveal, transform.position);
        yield return new WaitForSeconds(0.16f);
        look.sprite = opens[1];
        IceBits.At(new Vector2(X, Ground + 4.6f), 18, 1.6f, 11f, Petal);
        Bloomed = true;
        Opened?.Invoke(this);
        yield return new WaitForSeconds(0.2f);
        // One step after another, so that it is under him before it carries.
        top.enabled = true;
        int kind = kinds++ % (blooms.Length / 2) * 2;
        for (int i = 0; ; i++) {
            look.sprite = blooms[kind + i % 2];
            yield return new WaitForSeconds(0.55f);
        }
    }

    public void Cut() {
        if (!Grows) return;
        done = true;
        look.color = Color.white;
        SoundManager.PlayFrom(SoundId.HitDealt, transform.position);
        IceBits.At(new Vector2(X, Ground + 0.6f), 10, 0.6f, 8f, Leaf);
        StartCoroutine(Fall());
    }

    private IEnumerator Fall() {
        for (int i = 0; i < cuts.Length; i++) {
            look.sprite = cuts[i];
            yield return new WaitForSeconds(i == 0 ? 0.16f : i == 1 ? 0.9f : 0.6f);
        }
        Destroy(gameObject);
    }
}

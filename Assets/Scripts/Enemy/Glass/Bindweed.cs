using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// What SHE sows. It winds round whatever he is growing, takes its light, and pricks. One blow and it is out: from now on he is the gardener.
public class Bindweed : Sown, IDamageable {
    [SerializeField] private EnemyHitbox pricks;
    [SerializeField] private Collider2D body;
    [SerializeField] private Sprite[] winds;
    [SerializeField] private Sprite cut;
    [SerializeField] private float growTime = 0.7f, stands = 16f;

    private static readonly List<Bindweed> all = new();
    private bool gone;

    private void OnEnable() => all.Add(this);
    private void OnDisable() => all.Remove(this);

    private void Awake() {
        pricks.gameObject.SetActive(false);
        body.enabled = false;
    }

    public static bool Near(float x, float within) {
        foreach (Bindweed w in all) if (w.Down && !w.gone && Mathf.Abs(w.X - x) < within) return true;
        return false;
    }

    // For the test player.
    public static Bindweed Nearest(float x, float within) {
        Bindweed best = null;
        foreach (Bindweed w in all) if (w.Down && !w.gone && Mathf.Abs(w.X - x) < within) { within = Mathf.Abs(w.X - x); best = w; }
        return best;
    }

    public static void Clear() { foreach (Bindweed w in all.ToArray()) w.Out(); }

    protected override void Landed() {
        body.enabled = true;
        SoundManager.PlayFrom(SoundId.MotherReed, transform.position);
        StartCoroutine(Wind());
    }

    protected override void LateUpdate() {
        base.LateUpdate();
        if (Down) transform.position = new Vector3(X, Ground, 0f);
    }

    private IEnumerator Wind() {
        for (int i = 0; i < winds.Length; i++) {
            look.sprite = winds[i];
            if (i == winds.Length - 1) pricks.gameObject.SetActive(true);
            yield return new WaitForSeconds(growTime / winds.Length);
        }
        yield return new WaitForSeconds(stands);
        Out();
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (gone || !Down) return false;
        SoundManager.PlayFrom(SoundId.HitDealt, transform.position);
        Out();
        return true;
    }

    public bool TakeBurn(int damage, Vector2 attackerPos) => TakeDamage(damage, attackerPos);

    private void Out() {
        if (gone) return;
        gone = true;
        StopAllCoroutines();
        pricks.gameObject.SetActive(false);
        body.enabled = false;
        if (!Down) { Destroy(gameObject); return; }
        IceBits.At(new Vector2(X, Ground + 0.5f), 7, 0.6f, 7f, Violet);
        look.sprite = cut;
        Destroy(gameObject, 0.5f);
    }

    private static readonly Color[] Violet = { new(0.95f, 0.89f, 0.94f), new(0.72f, 0.54f, 0.69f), new(0.48f, 0.29f, 0.47f) };
}

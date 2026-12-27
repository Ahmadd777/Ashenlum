using System.Collections;
using UnityEngine;

// A bird of wax that carries its own flame. Awake it melts, and every blow helps: tall and slow, then half as tall, then a stump that runs at him.
// Who only waits wins too. Where its flame comes down it lights candles.
public class BearerAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox tallBlow, halfBlow, hot;
    [SerializeField] private BoxCollider2D trunk;
    [SerializeField] private EnemyHealth life;
    [SerializeField] private LayerMask candles;
    [Tooltip("So much wax is in each of its three sizes. A second awake takes one, a blow more")] [SerializeField] private float wax = 13f, perBlow = 1f;
    [SerializeField] private float walk = 1.6f, run = 7f, leap = 12f, backs = 4.2f, tells = 0.85f, holds = 0.8f;

    private static readonly float[] High = { 2.9f, 2.1f, 1.3f };
    private static readonly float[] Reach = { 4.2f, 3.4f, 5f };

    private float used;
    private int size;
    private bool gone;

    private bool Melted => used >= wax * (size + 1);

    // It has no life of its own: the wax is its life.
    public int Soak(int damage, Vector2 from) {
        if (gone) return damage;
        used += damage * perBlow;
        return 1;
    }

    protected override void Quiet() {
        gone = false;
        used = 0f;
        if (trunk != null) Grow(0);
        Off();
    }

    private void OnDisable() => Off();

    private void Off() {
        foreach (EnemyHitbox h in new[] { tallBlow, halfBlow, hot }) if (h != null) h.gameObject.SetActive(false);
    }

    private void Grow(int to) {
        size = to;
        trunk.size = new Vector2(trunk.size.x, High[to]);
        trunk.offset = new Vector2(0f, High[to] * 0.5f);
    }

    private string Of(string clip) => clip + "abc"[size];
    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    private IEnumerator For(float time, float speed = 0f) {
        for (float t = 0f; t < time; t += Time.deltaTime) { used += Time.deltaTime; Slide(speed != 0f && Ahead(0.9f) ? speed : 0f); yield return null; }
    }

    protected override IEnumerator Live() {
        yield return null;
        int way = -1;
        float ready = 0.4f;
        while (true) {
            if (Melted) {
                if (size == 2) { yield return GoOut(); yield break; }
                Grow(size + 1);
                SoundManager.PlayFrom(SoundId.LampOut, transform.position);
                IceBits.At((Vector2)transform.position + Vector2.up * High[size], 8, 0.7f, 5f);
                ready = 0.35f;
            }
            float to = 0f;
            if (Sees(sight) && Mathf.Abs(player.position.y - 0.8f - transform.position.y) < 4f) {
                used += Time.deltaTime;
                Face();
                way = facing;
                ready -= Time.deltaTime;
                if (Gap < Reach[size] && ready <= 0f) {
                    if (size < 2) yield return Bow(); else yield return Leap();
                    ready = size == 2 ? 0.5f : 0.8f;
                    continue;
                }
                // Tall it keeps its distance to the end of its neck. Small it cannot wait.
                if (Ahead(0.9f) && Gap > (size == 2 ? 2.5f : Reach[size] - 0.8f)) to = size == 2 ? run : walk * (1f + size * 0.5f);
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > 5f && Mathf.Sign(off) == way || !Ahead(0.9f)) way = -way;
                Face(way);
                to = Ahead(0.9f) ? walk * 0.7f : 0f;
            }
            Slide(to);
            Show(to == 0f ? Of("idle") : size == 2 ? "runc" : Of("walk"));
            yield return null;
        }
    }

    private bool Behind() {
        facing = -facing;
        bool free = Ahead(0.9f);
        facing = -facing;
        return free;
    }

    private IEnumerator Bow() {
        float tell = tells - size * 0.2f;
        clips.Play(Of("tell"), tell);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        // Under its neck nothing would reach him, so it shuffles back while it rears.
        for (float t = 0f; t < tell; t += Time.deltaTime) {
            used += Time.deltaTime;
            Slide(Gap < Reach[size] - 0.6f && Behind() ? -backs : 0f);
            yield return null;
        }
        EnemyHitbox blow = size == 0 ? tallBlow : halfBlow;
        clips.Play(Of("blow"));
        SoundManager.PlayFrom(SoundId.Ignite, transform.position);
        blow.gameObject.SetActive(true);
        Shake(0.1f, 0.5f);
        var at = blow.GetComponent<BoxCollider2D>();
        foreach (Collider2D c in Physics2D.OverlapBoxAll(at.bounds.center, at.bounds.size, 0f, candles))
            if (c.TryGetComponent(out Wick wick)) wick.Of.Light();
        yield return For(0.16f);
        blow.gameObject.SetActive(false);
        clips.Play(Of("held"));
        yield return For(holds - size * 0.2f);
    }

    private IEnumerator Leap() {
        clips.Play("tellc", 0.55f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return For(0.55f);
        clips.Play("leapc");
        hot.gameObject.SetActive(true);
        body.linearVelocity = new Vector2(leap * facing, 9f);
        for (float t = 0f; t < 0.15f || Mathf.Abs(body.linearVelocity.y) > 0.05f && t < 1.2f; t += Time.deltaTime) { used += Time.deltaTime; yield return null; }
        hot.gameObject.SetActive(false);
        Show("idlec");
        yield return For(0.7f);
    }

    private IEnumerator GoOut() {
        Off();
        clips.Play("out", 0.5f);
        SoundManager.PlayFrom(SoundId.LampOut, transform.position);
        for (float t = 0f; t < 0.45f; t += Time.deltaTime) { Slide(0f); yield return null; }
        gone = true;
        while (true) { life.TakeDamage(99999, transform.position); yield return null; }
    }
}

using System.Collections;
using UnityEngine;

// It does not want him dead, it wants what he carries. The hook hurts little and takes a handful of lumens, and then it is up on some
// chimney with a glowing sack. It flies off when he comes near, but only so often: whoever follows it gets everything back.
public class LampThiefAI : Foe {
    [SerializeField] private EnemyHealth health;
    [SerializeField] private LumenDropper purse;
    [SerializeField] private LayerMask playerLayers;

    [Header("The hook")]
    [SerializeField] private float tellTime = 0.8f;
    [SerializeField] private float reach = 3.4f, dash = 15f;
    [SerializeField] private int damage = 6, takes = 15;

    [Header("With the loot")]
    [SerializeField] private float speed = 7f;
    [SerializeField] private float flight = 12f, shy = 5.5f;
    [SerializeField] private int flights = 2;

    private Collider2D solid;
    private PlayerHealth victim;
    private float gravity;
    private int loot, flown;
    private bool hops;

    protected override void Awake() {
        base.Awake();
        solid = GetComponent<Collider2D>();
        gravity = body.gravityScale;
        health.OnDied += Return;
    }

    protected override void Start() {
        base.Start();
        if (player != null) victim = player.GetComponentInParent<PlayerHealth>();
    }

    // It has claws: on a roof it stays where it stands.
    private void FixedUpdate() {
        if (solid.isTrigger) return;
        bool holds = !state.IsKnocked && !hops && Physics2D.Raycast((Vector2)transform.position + Vector2.up * 0.4f, Vector2.down, 0.75f, groundLayers);
        body.gravityScale = holds ? 0f : gravity;
        if (holds) body.linearVelocity = Vector2.zero;
    }

    private void Return() {
        if (loot > 0) purse.Give(loot);
        loot = 0;
    }

    protected override void Quiet() {
        flown = 0;
        hops = false;
        body.gravityScale = gravity;
        solid.isTrigger = false;
    }

    protected override IEnumerator Live() {
        while (true) {
            if (loot > 0) { yield return Rich(); continue; }
            clips.Play("idle");
            if (!Sees(sight) || victim == null) { yield return new WaitForSeconds(0.15f); continue; }
            Face();
            if (Gap > reach || Mathf.Abs(player.position.y - transform.position.y - 0.8f) > 2.4f) {
                clips.Play("hop");
                hops = true;
                for (float t = 0f; t < 0.3f && Gap > reach * 0.8f && Ahead(0.8f); t += Time.deltaTime) { Slide(speed); yield return null; }
                Slide(0f);
                hops = false;
                if (!Ahead(0.8f)) { clips.Play("idle"); yield return new WaitForSeconds(0.25f); }
                yield return null;
                continue;
            }
            yield return Hook();
        }
    }

    private IEnumerator Hook() {
        clips.Play("tell", tellTime);
        yield return new WaitForSeconds(tellTime);
        clips.Play("hook", 0.12f);
        SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);
        bool caught = false;
        hops = true;
        for (float t = 0f; t < 0.2f; t += Time.deltaTime) {
            Slide(Ahead(0.8f) ? dash : 0f);
            // Along the pole, from his hands to the point.
            if (!caught && Physics2D.OverlapBox((Vector2)transform.position + new Vector2(2f * facing, 0.55f), new Vector2(2.8f, 1.9f), 0f, playerLayers)) caught = victim.TakeDamage(damage, transform.position);
            yield return null;
        }
        Slide(0f);
        hops = false;
        if (caught && GameManager.Instance != null && GameManager.Instance.CurrentLumens > 0) {
            loot = Mathf.Min(takes, GameManager.Instance.CurrentLumens);
            GameManager.Instance.TakeLumens(loot);
            SoundManager.PlayFrom(SoundId.Pickup, transform.position);
            yield break;
        }
        // Stuck in a tile.
        clips.Play("miss");
        yield return new WaitForSeconds(1f);
    }

    private IEnumerator Rich() {
        // Out of breath after so many, it sits there and lets him come.
        if (flown < flights && Next(out Vector2 to)) {
            flown++;
            yield return Fly(to);
        }
        clips.Play("count");
        float near = 0f;
        while (near < 0.35f || flown >= flights) {
            near = player != null && Vector2.Distance(player.position, transform.position) < shy ? near + Time.deltaTime : 0f;
            yield return null;
        }
    }

    // Away from him, but never so far that he cannot see where.
    private bool Next(out Vector2 to) {
        to = default;
        float best = 0f;
        foreach (Perch p in Perch.All) {
            Vector2 at = p.transform.position;
            float far = Vector2.Distance(at, transform.position), his = player != null ? Vector2.Distance(at, player.position) : far;
            if (far > 34f || far < 4f || his < 9f) continue;
            float worth = 60f - far + his * 0.4f;
            if (worth > best) { best = worth; to = at; }
        }
        return best > 0f;
    }

    private IEnumerator Fly(Vector2 to) {
        body.gravityScale = 0f;
        body.linearVelocity = Vector2.zero;
        solid.isTrigger = true;
        Vector2 from = body.position;
        Face(to.x < from.x ? -1 : 1);
        clips.Play("fly");
        SoundManager.PlayFrom(SoundId.BirdFeathers, transform.position);
        float time = Mathf.Max(0.7f, Vector2.Distance(from, to) / flight);
        for (float t = 0f; t < 1f; t += Time.deltaTime / time) {
            body.position = Vector2.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t)) + Vector2.up * (3f * Mathf.Sin(t * Mathf.PI));
            yield return null;
        }
        body.position = to;
        solid.isTrigger = false;
        body.gravityScale = gravity;
        body.linearVelocity = Vector2.zero;
    }
}

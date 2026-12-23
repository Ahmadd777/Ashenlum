using System.Collections;
using UnityEngine;

// Stands in the water like something put there. Its neck is far longer than it looks. Crowd it and
// it hops away. Break it, and mind the pieces: they are still falling when it is already dead.
public class GlassCraneAI : Foe {
    [Header("Neck")]
    [SerializeField] private EnemyHitbox beak;
    [SerializeField] private float reach = 7.5f;
    [SerializeField] private float drawTime = 0.65f;
    [SerializeField] private float stuckTime = 0.9f;

    [Header("Hop")]
    [SerializeField] private float crowded = 2.4f;
    [SerializeField] private Vector2 hop = new Vector2(13f, 15f);

    [Header("Pieces")]
    [SerializeField] private EnemyHealth health;
    [SerializeField] private Shard piecePrefab;
    [SerializeField] private int pieces = 6;

    protected override void Awake() {
        base.Awake();
        health.OnDied += Shatter;
    }

    private void OnDestroy() => health.OnDied -= Shatter;

    protected override void Quiet() => beak.gameObject.SetActive(false);

    protected override IEnumerator Live() {
        var step = new WaitForFixedUpdate();
        while (true) {
            clips.Play("idle");
            Slide(0f);
            while (!Sees(sight)) yield return null;
            Face();
            yield return new WaitForSeconds(0.4f);

            if (Gap < crowded) {
                clips.Play("hop");
                Face();
                facing = -facing;
                bool room = Ahead(6f);
                facing = -facing;
                if (!room) { yield return Stab(); continue; }
                SoundManager.PlayFrom(SoundId.CraneCall, transform.position);
                body.linearVelocity = new Vector2(-facing * hop.x, hop.y);
                yield return new WaitForSeconds(0.3f);
                for (float t = 0f; t < 1.2f && !Physics2D.Raycast(transform.position + Vector3.up * 0.3f, Vector2.down, 0.6f, groundLayers); t += Time.fixedDeltaTime) yield return step;
                body.linearVelocity = Vector2.zero;
            }
            else if (Gap < reach) yield return Stab();
            else {
                clips.Play("walk");
                for (float t = 0f; t < 0.9f && Gap > reach - 1f; t += Time.fixedDeltaTime) { Face(); Slide(Ahead(1f) ? 3.4f : 0f); yield return step; }
            }
        }
    }

    private IEnumerator Stab() {
        Face();
        clips.Play("draw", drawTime * 0.8f);
        SoundManager.PlayFrom(SoundId.CraneCall, transform.position);
        yield return new WaitForSeconds(drawTime);
        clips.Play("stab", 0.08f);
        beak.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);
        yield return new WaitForSeconds(0.15f);
        beak.gameObject.SetActive(false);
        clips.Play("stuck");
        yield return new WaitForSeconds(stuckTime);
    }

    private void Shatter() {
        SoundManager.PlayFrom(SoundId.GlassBreak, transform.position);
        for (int i = 0; i < pieces; i++) {
            float a = Mathf.Lerp(25f, 155f, i / (pieces - 1f)) * Mathf.Deg2Rad;
            Instantiate(piecePrefab, transform.position + Vector3.up * 2.2f, Quaternion.identity).Launch(new Vector2(Mathf.Cos(a) * 8.5f, Mathf.Sin(a) * 13f));
        }
    }
}

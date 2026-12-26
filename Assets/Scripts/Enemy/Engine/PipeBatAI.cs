using System.Collections;
using UnityEngine;

// Sleeps under the hot pipes. Two of them never come at once: each has its own half of the bar. It lights up on one blow and comes on the next.
public class PipeBatAI : Foe {
    [SerializeField] private EnemyHitbox wings;
    [SerializeField] private float wakes = 9f, speed = 7.5f, dartSpeed = 19f, dartFor = 0.42f;
    [SerializeField] private Vector2 beside = new(4.4f, 2.6f);

    private readonly WaitForFixedUpdate step = new();
    private int mine;

    protected override void Awake() {
        base.Awake();
        mine = (Mathf.FloorToInt(home.x / 8f) & 1) * 2;
    }

    protected override void Quiet() {
        wings.gameObject.SetActive(false);
        body.linearVelocity = Vector2.zero;
    }

    protected override IEnumerator Live() {
        yield return null;
        while (true) {
            clips.Play("idle");
            while (player == null || Vector2.Distance(player.position, transform.position) > wakes || !Sees(wakes)) yield return step;
            clips.Play("wake", 0.3f);
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            yield return Beat.Wait(1);
            yield return Hunt();
            clips.Play("fly");
            while (Vector2.Distance(body.position, home) > 0.3f) {
                Vector2 to = home - body.position;
                Face(to.x < 0f ? -1 : 1);
                body.linearVelocity = Vector2.ClampMagnitude(to * 3f, speed);
                yield return step;
            }
            body.linearVelocity = Vector2.zero;
            body.position = home;
        }
    }

    private IEnumerator Hunt() {
        clips.Play("fly");
        while (player != null && Vector2.Distance(player.position, home) < leash) {
            Face();
            float side = transform.position.x < player.position.x ? -1f : 1f;
            Vector2 to = (Vector2)player.position + new Vector2(side * beside.x, beside.y + 0.5f * Mathf.Sin(Time.time * 5f)) - body.position;
            body.linearVelocity = Vector2.ClampMagnitude(to * 3f, speed);
            yield return step;
            if (Beat.Step != mine || Beat.Since > 0.1f || to.magnitude > 4f || !Sees(sight)) continue;
            clips.Play("tell", Beat.Seconds * 0.8f);
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            Vector2 way = Vector2.right * facing;
            for (int to_ = Beat.Count + 1; Beat.Count < to_;) {
                // It draws back first. The last tenth of a second it no longer aims.
                if (Beat.Until > 0.12f) { Face(); way = ((Vector2)player.position - body.position).normalized; }
                body.linearVelocity = -way * 1.6f;
                yield return step;
            }
            clips.Play("dart");
            wings.gameObject.SetActive(true);
            SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);
            for (float t = 0f; t < dartFor && !Physics2D.Raycast(body.position, way, 0.8f, groundLayers); t += Time.fixedDeltaTime) {
                body.linearVelocity = way * dartSpeed;
                yield return step;
            }
            Quiet();
            clips.Play("fly");
            yield return Beat.Wait(1);
        }
    }
}

using System.Collections;
using UnityEngine;

// Four panes and a thread. One blow is enough, but then it is broken glass: whoever strikes has to be gone again before it bursts.
public class GlassMothAI : Foe {
    [SerializeField] private EnemyHitbox wings;
    [SerializeField] private EnemyHealth health;
    [SerializeField] private GlassBurst burstPrefab;
    [SerializeField] private float tellTime = 0.65f, dartSpeed = 19f, dartFor = 0.45f, restTime = 0.9f, homeSpeed = 4.5f;

    private readonly WaitForFixedUpdate step = new();
    private float clock;

    protected override void Awake() {
        base.Awake();
        clock = home.x;
        health.OnDied += () => Instantiate(burstPrefab, transform.position, Quaternion.identity).Turn(facing);
    }

    protected override void Quiet() {
        wings.gameObject.SetActive(false);
        body.linearVelocity = Vector2.zero;
    }

    protected override IEnumerator Live() {
        yield return null;
        while (true) {
            clips.Play("fly");
            // Back to where it lives, never in a straight line.
            clock += Time.fixedDeltaTime;
            Vector2 to = home + new Vector2(Mathf.Sin(clock * 1.1f) * 1.4f, Mathf.Sin(clock * 2.3f) * 0.7f) - body.position;
            body.linearVelocity = Vector2.ClampMagnitude(to * 3f, homeSpeed);
            yield return step;
            if (to.magnitude > 2.5f || !Sees(sight)) continue;
            Face();
            clips.Play("tell", tellTime);
            Vector2 way = ((Vector2)player.position - body.position).normalized;
            for (float t = 0f; t < tellTime; t += Time.fixedDeltaTime) {
                // It draws back first. The last tenth of a second it no longer aims.
                if (t < tellTime - 0.12f) { Face(); way = ((Vector2)player.position - body.position).normalized; }
                body.linearVelocity = -way * 1.8f;
                yield return step;
            }
            clips.Play("dart");
            wings.gameObject.SetActive(true);
            for (float t = 0f; t < dartFor && !Physics2D.Raycast(body.position, way, 0.8f, groundLayers); t += Time.fixedDeltaTime) {
                body.linearVelocity = way * dartSpeed;
                yield return step;
            }
            Quiet();
            clips.Play("fly");
            yield return new WaitForSeconds(restTime);
        }
    }
}

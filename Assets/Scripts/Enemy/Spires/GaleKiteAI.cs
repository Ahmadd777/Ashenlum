using System.Collections;
using UnityEngine;

// A Gale Kite never dives straight. It takes a place high on one side, calls, and swings through the
// player like a pendulum to the same height on the other. Step under its start, not away from it.
public class GaleKiteAI : Foe {
    [Header("Flight")]
    [SerializeField] private EnemyHitbox talons;
    [SerializeField] private float speed = 8f;
    [SerializeField] private Vector2 stand = new Vector2(7f, 5.5f);

    [Header("Swing")]
    [SerializeField] private float callTime = 0.6f;
    [SerializeField] private float swingTime = 0.95f;
    [SerializeField] private float restTime = 1.2f;

    protected override void Quiet() {
        talons.gameObject.SetActive(false);
        transform.rotation = Quaternion.identity;
        if (body != null) body.linearVelocity = Vector2.zero;
    }

    protected override IEnumerator Live() {
        var step = new WaitForFixedUpdate();
        float phase = Random.value * 6f;
        while (true) {
            clips.Play("glide");
            while (!Sees(sight)) {
                phase += Time.fixedDeltaTime;
                Toward(home + new Vector2(Mathf.Sin(phase * 0.7f) * 4f, Mathf.Sin(phase * 1.9f) * 0.8f), speed * 0.5f);
                Face(Mathf.Cos(phase * 0.7f) < 0f ? -1 : 1);
                yield return step;
            }

            // Whichever side is nearer: it does not fly over him to get ready.
            float side = transform.position.x < player.position.x ? -1f : 1f;
            for (float t = 0f; t < 2.2f; t += Time.fixedDeltaTime) {
                Vector2 spot = (Vector2)player.position + new Vector2(side * stand.x, stand.y);
                Toward(spot, speed);
                Face();
                if (Vector2.Distance(spot, body.position) < 1f) break;
                yield return step;
            }

            clips.Play("call", callTime * 0.5f);
            SoundManager.PlayFrom(SoundId.KiteCall, transform.position);
            for (float t = 0f; t < callTime; t += Time.fixedDeltaTime) {
                Toward(body.position + Vector2.up, 1.2f);
                Face();
                yield return step;
            }

            // The whole swing is drawn now, through where he stands.
            Vector2 a = body.position, low = player.position, b = new Vector2(low.x * 2f - a.x, a.y), c = 2f * low - (a + b) * 0.5f;
            clips.Play("swoop");
            talons.gameObject.SetActive(true);
            SoundManager.PlayFrom(SoundId.KiteDive, transform.position);
            for (float t = 0f; t < swingTime; t += Time.fixedDeltaTime) {
                if (state.IsKnocked) break;
                float k = Mathf.Min(1f, (t + Time.fixedDeltaTime) / swingTime), u = 1f - k;
                Vector2 v = (u * u * a + 2f * u * k * c + k * k * b - body.position) / Time.fixedDeltaTime;
                if (Physics2D.CircleCast(body.position, 0.4f, v.normalized, 1f, groundLayers)) {
                    // Stone in the way: it pulls up.
                    body.linearVelocity = new Vector2(v.x * 0.2f, 9f);
                    yield return new WaitForSeconds(0.2f);
                    break;
                }
                body.linearVelocity = v;
                transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Clamp(v.y * 1.6f, -40f, 40f) * facing);
                yield return step;
            }
            talons.gameObject.SetActive(false);
            transform.rotation = Quaternion.identity;

            clips.Play("tired");
            for (float t = 0f; t < restTime; t += Time.fixedDeltaTime) {
                Toward(body.position + Vector2.up * 0.4f, 1f);
                yield return step;
            }
        }
    }

    private void Toward(Vector2 spot, float most) {
        if (state.IsKnocked) return;
        body.linearVelocity = Vector2.Lerp(body.linearVelocity, Vector2.ClampMagnitude((spot - body.position) * 2.4f, most), 0.14f);
    }
}

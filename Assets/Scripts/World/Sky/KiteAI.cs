using System.Collections;
using UnityEngine;

// A kite with a face. Its cord is pegged down where it was put, and it only comes as far as the cord lets it: then it hangs there like a rag, and that is
// when he reaches it. Whoever opens the peg instead lets it go. It never wanted anything else.
public class KiteAI : Foe {
    [SerializeField] private EnemyHitbox nose;
    [SerializeField] private LineRenderer cord;
    [SerializeField] private KitePeg peg;
    [SerializeField] private LumenDropper lumens;
    [SerializeField] private float high = 7.5f, length = 10f, diveSpeed = 21f, tells = 0.8f, hangs = 1.7f, rests = 1.1f;

    private readonly WaitForFixedUpdate step = new();
    private readonly Vector3[] line = new Vector3[14];
    private float slack, phase;
    private bool free;

    private Vector2 Spot => home + new Vector2(1.6f + Mathf.Sin(Time.time * 0.9f + phase) * 1.7f, high + Mathf.Sin(Time.time * 1.8f + phase) * 0.7f);

    protected override void Awake() {
        base.Awake();
        phase = home.x;
        body.position = transform.position = Spot;
        cord.positionCount = line.Length;
        cord.useWorldSpace = true;
    }

    protected override void Quiet() {
        nose.gameObject.SetActive(false);
        body.linearVelocity = Vector2.zero;
        slack = 0f;
        free = false;
        peg.Show(true);
    }

    protected override IEnumerator Live() {
        yield return null;
        float ready = 0f;
        clips.Play("idle");
        while (true) {
            Hold(Spot, 6f);
            Face();
            ready += Time.fixedDeltaTime;
            if (ready > rests && Sees(sight) && Vector2.Distance(player.position, home) < length + 1.5f && !state.IsKnocked) {
                yield return Dive();
                ready = 0f;
                clips.Play("idle");
            }
            yield return step;
        }
    }

    private void Hold(Vector2 to, float speed) {
        if (!state.IsKnocked) body.linearVelocity = Vector2.ClampMagnitude((to - body.position) * 4f, speed);
    }

    private IEnumerator Dive() {
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.KiteCall, transform.position);
        Vector2 way = Vector2.down;
        for (float t = 0f; t < tells; t += Time.fixedDeltaTime) {
            // The last tenth of a second it no longer aims.
            if (t < tells - 0.12f) { Face(); way = ((Vector2)player.position - body.position).normalized; }
            if (!state.IsKnocked) body.linearVelocity = -way * 2.4f;
            yield return step;
        }
        float down = Mathf.Atan2(-way.y, Mathf.Abs(way.x)) * Mathf.Rad2Deg;
        clips.Play(down < 26f ? "dive0" : down < 60f ? "dive1" : "dive2");
        nose.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.KiteDive, transform.position);
        for (float t = 0f; t < 1f && Vector2.Distance(body.position + way * 0.5f, home) < length && !Physics2D.Raycast(body.position, way, 0.9f, groundLayers); t += Time.fixedDeltaTime) {
            body.linearVelocity = way * diveSpeed;
            yield return step;
        }
        nose.gameObject.SetActive(false);
        // The cord is at its end. A jerk, and nothing carries it any more.
        clips.Play("slack");
        SoundManager.PlayFrom(SoundId.WeaponPull, transform.position);
        for (float t = 0f; t < hangs; t += Time.fixedDeltaTime) {
            bool ground = Physics2D.Raycast(body.position, Vector2.down, 1f, groundLayers);
            slack = Mathf.MoveTowards(slack, 1f, 3f * Time.fixedDeltaTime);
            if (!state.IsKnocked) body.linearVelocity = t < 0.12f ? -way * 7f : new Vector2(Mathf.Cos(t * 4f) * 1.4f, ground ? 0f : -1.5f);
            yield return step;
        }
        clips.Play("idle");
        for (float t = 0f; t < 1.4f && Vector2.Distance(body.position, Spot) > 0.6f; t += Time.fixedDeltaTime) {
            slack = Mathf.MoveTowards(slack, 0f, 2f * Time.fixedDeltaTime);
            Hold(Spot, 11f);
            yield return step;
        }
        slack = 0f;
    }

    // The peg is open.
    public bool Release() {
        if (free || !isActiveAndEnabled) return false;
        StopAllCoroutines();
        Quiet();
        free = true;
        peg.Show(false);
        StartCoroutine(Away());
        return true;
    }

    private IEnumerator Away() {
        clips.Play("free");
        SoundManager.PlayFrom(SoundId.Gust, transform.position);
        lumens.Drop();
        for (float t = 0f; t < 4.5f; t += Time.fixedDeltaTime) {
            body.linearVelocity = new Vector2(4f + t * 2f, 2f + t * 5f + Mathf.Sin(t * 5f) * 2f);
            yield return step;
        }
        // Gone until he rests, like one that was killed.
        string id = GetComponent<PersistentObject>().Id;
        if (GameManager.Instance != null && !string.IsNullOrEmpty(id)) GameManager.Instance.activeRun.temporaryRemoved.Add(id);
        gameObject.SetActive(false);
    }

    private void LateUpdate() {
        peg.transform.position = home;
        Vector2 a = home + Vector2.up * 0.5f, b = (Vector2)transform.position + Vector2.down * 0.4f;
        // Free, it takes its cord along.
        if (free) a = b + new Vector2(-2.4f, -6f + Mathf.Sin(Time.time * 6f));
        float sag = (free ? 0.4f : 0.15f) + slack * 2.6f, dot = 1f / PixelWorld.DotsPerUnit;
        for (int i = 0; i < line.Length; i++) {
            float k = i / (line.Length - 1f);
            Vector2 p = Vector2.Lerp(a, b, k) + Vector2.down * (sag * 4f * k * (1f - k));
            line[i] = new Vector3(Mathf.Round(p.x / dot) * dot, Mathf.Round(p.y / dot) * dot, 0f);
        }
        cord.SetPositions(line);
    }
}

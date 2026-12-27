using System.Collections.Generic;
using UnityEngine;

// One of her young, broad enough to stand on. It hangs on her thread and it was never made to carry anybody: under him it sinks, then it shivers, then it
// gives way. Left alone it gets its breath back. Up here there is nothing else to stand on.
[RequireComponent(typeof(Rigidbody2D))]
public class StepKite : MonoBehaviour, ICarries {
    [SerializeField] private SpriteClips clips;
    [SerializeField] private Collider2D ground;
    [SerializeField] private LineRenderer thread;
    [SerializeField] private float bears = 2.7f, warns = 0.8f, sinks = 0.55f, gone = 2.4f;

    public static readonly List<StepKite> All = new();

    public Vector2 Velocity { get; private set; }
    public Vector2 Home { get; set; }
    // Whether anybody could stand on it now.
    public bool Up => ground.enabled;
    public bool Carries { get; private set; }
    public bool Shivers => load > bears || held;
    public float Top => rb.position.y;

    private Rigidbody2D rb, player;
    private PlayerMovement legs;
    private float load, away, fall, phase, side;
    private bool falls, free, held;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        phase = Random.value * 6f;
        All.Add(this);
    }

    private void OnDestroy() => All.Remove(this);

    public void Set(Vector2 from, Vector2 home, Rigidbody2D hero) {
        player = hero;
        legs = hero.GetComponentInParent<PlayerMovement>() ?? hero.GetComponentInChildren<PlayerMovement>();
        rb.position = transform.position = from;
        Home = home;
        clips.Play("hang");
    }

    // She has her eye on it: it knows before he does.
    public void Fear(bool on) => held = on;

    // Pulled out from under him, or knocked down.
    public void Lose(Vector2 push) {
        if (falls || free) return;
        falls = true;
        held = false;
        ground.enabled = false;
        away = 0f;
        fall = push.y;
        side = push.x;
        clips.Play("drops");
        SoundManager.PlayFrom(SoundId.Gust, transform.position);
    }

    // Off the thread for good.
    public void Leave() {
        free = true;
        ground.enabled = false;
        side = Random.Range(-6f, 6f);
        fall = 3f;
        clips.Play("hang");
    }

    private void FixedUpdate() {
        float dt = Time.fixedDeltaTime;
        if (free) {
            fall += 9f * dt;
            rb.MovePosition(rb.position + new Vector2(side + Mathf.Sin(Time.time * 5f + phase) * 2f, fall) * dt);
            if (rb.position.y > Home.y + 40f) Destroy(gameObject);
            return;
        }
        if (falls) {
            fall -= 60f * dt;
            away += dt;
            Velocity = Vector2.zero;
            rb.MovePosition(rb.position + new Vector2(side, Mathf.Max(fall, -26f)) * dt);
            if (away < gone) return;
            // Another one comes up in its place.
            falls = false;
            load = 0f;
            ground.enabled = true;
            rb.position = transform.position = new Vector3(Home.x, Home.y - 14f, 0f);
            clips.Play("hang");
            return;
        }
        Carries = On();
        load = Carries ? load + dt : Mathf.Max(0f, load - dt * 1.6f);
        if (load > bears + warns) { Lose(Vector2.zero); return; }
        string look = Shivers ? "drops" : Carries ? "bends" : "hang";
        if (clips.Now != look) {
            clips.Play(look);
            if (look == "drops") SoundManager.PlayFrom(SoundId.KiteCall, transform.position);
        }
        Vector2 to = Home + Vector2.up * (Mathf.Sin(Time.time * 1.5f + phase) * 0.18f - Mathf.Min(load, bears + warns) * sinks);
        if (Shivers) to.x += Mathf.Sin(Time.time * 42f) * 0.05f;
        Vector2 next = Vector2.MoveTowards(rb.position, to, 13f * dt);
        Velocity = (next - rb.position) / dt;
        rb.MovePosition(next);
    }

    private bool On() {
        if (player == null || legs == null || legs.LastOnGroundTime <= 0f) return false;
        float up = player.position.y - rb.position.y;
        return Mathf.Abs(player.position.x - rb.position.x) < 2.6f && up > 0.3f && up < 1.7f;
    }

    private void LateUpdate() {
        thread.enabled = !free;
        if (free) return;
        // Up out of the picture, a little slack in the wind.
        Vector3 at = transform.position;
        for (int i = 0; i < thread.positionCount; i++) {
            float k = i / (thread.positionCount - 1f);
            thread.SetPosition(i, at + new Vector3(Mathf.Sin(k * 3f + Time.time * 1.3f + phase) * k * 0.7f, -0.1f + k * 24f, 0f));
        }
    }
}

using System.Collections;
using UnityEngine;

// A press that got tired of standing in its row. It crouches for two blows, jumps on the next and comes down flat on whoever is there.
// Its lid is as good a floor as any other, and whoever stands on it when it jumps goes up a good deal further than it does.
[RequireComponent(typeof(Rigidbody2D))]
public class PressAI : Foe, IArmoured, ICarries {
    [SerializeField] private EnemyHitbox jaws;
    [SerializeField] private float speed = 1.3f, range = 3.5f, far = 7.5f, high = 4.6f, leapTime = 0.62f;

    private readonly WaitForFixedUpdate step = new();
    private bool open;

    public Vector2 Velocity { get; private set; }
    public bool Throws => true;

    // The iron turns a blow, the red inside does not.
    public int Soak(int damage, Vector2 from) => open ? damage * 2 : Mathf.Max(1, damage / 2);

    protected override void Quiet() {
        open = false;
        Velocity = Vector2.zero;
        jaws.gameObject.SetActive(false);
        body.position = home;
        transform.position = home;
    }

    private void To(Vector2 at) {
        Velocity = (at - body.position) / Time.fixedDeltaTime;
        body.MovePosition(at);
    }

    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    private bool Ridden => player != null && Gap < 1.6f && player.position.y - transform.position.y is > 2.6f and < 4.2f;

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        while (true) {
            bool hunts = Ridden || Sees(sight) && Gap < far + 2f && Mathf.Abs(player.position.y - transform.position.y) < 5f;
            if (hunts && Beat.Step is 1 or 3 && Beat.Since < 0.1f && hunts) { yield return Leap(); continue; }
            float off = body.position.x - home.x;
            if (hunts) Face();
            else {
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(1.7f) || Hammer.Over(body.position + new Vector2(way, 1f), 1.4f)) way = -way;
                Face(way);
            }
            Show(hunts ? "idle" : "walk");
            To(new Vector2(body.position.x + (hunts ? 0f : speed * way * Time.fixedDeltaTime), home.y));
            yield return step;
        }
    }

    // As far as there is floor for it.
    private float Lands(float x) {
        x = Mathf.Clamp(x, home.x - far, home.x + far);
        float from = body.position.x, at = from;
        for (float way = Mathf.Sign(x - from); Mathf.Abs(x - at) > 0.25f; at += way * 0.25f) {
            Vector2 next = new(at + way * 1.7f, home.y + 0.8f);
            if (Physics2D.OverlapPoint(next, groundLayers) && !Mine(Physics2D.OverlapPoint(next, groundLayers)) || !Physics2D.Raycast(next, Vector2.down, 1.4f, groundLayers)) break;
        }
        return at;
    }

    private bool Mine(Collider2D c) => c.transform.IsChildOf(transform);

    private IEnumerator Leap() {
        Face();
        To(body.position);
        open = true;
        clips.Play("tell", Beat.Seconds * 1.6f);
        SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
        yield return Beat.Wait(2);
        float from = body.position.x, to = Ridden ? from : Lands(player.position.x);
        clips.Play("air");
        SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);
        for (float t = 0f; t < 1f;) {
            t = Mathf.Min(1f, t + Time.fixedDeltaTime / leapTime);
            float k = t * 2f - 1f;
            To(new Vector2(Mathf.Lerp(from, to, t), home.y + high * (1f - k * k)));
            jaws.gameObject.SetActive(t > 0.55f);
            yield return step;
        }
        To(new Vector2(to, home.y));
        clips.Play("land", 0.3f);
        SoundManager.PlayFrom(SoundId.HammerFalls, transform.position);
        Shake(0.2f, 1.2f);
        yield return new WaitForSeconds(0.08f);
        jaws.gameObject.SetActive(false);
        Velocity = Vector2.zero;
        yield return Beat.Wait(2);
        open = false;
        clips.Play("idle");
    }
}

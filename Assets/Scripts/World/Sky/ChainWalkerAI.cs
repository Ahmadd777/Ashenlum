using System.Collections;
using UnityEngine;

// An old stork with an iron ball on its foot. The ball comes over its head and lands well in front of it: whoever runs away runs into it, whoever goes
// close is under it. Then it cannot leave until it has pulled the ball out again, and a blow counts twice.
public class ChainWalkerAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox iron;
    [SerializeField] private Transform ball;
    [SerializeField] private Transform[] links;
    [SerializeField] private float speed = 1.7f, range = 6f, near = 3.2f, far = 7.6f, tells = 0.9f, swing = 0.3f, stuck = 1.5f, drags = 2.4f;

    private bool open, thrown;
    private Vector2 at;

    public int Soak(int damage, Vector2 from) => open ? damage * 2 : damage;

    protected override void Awake() {
        base.Awake();
        at = Floor((Vector2)transform.position + Vector2.left * drags);
    }

    protected override void Quiet() {
        open = thrown = false;
        iron.gameObject.SetActive(false);
    }

    private Vector2 Floor(Vector2 p) {
        RaycastHit2D hit = Physics2D.Raycast(p + Vector2.up * 2f, Vector2.down, 6f, groundLayers);
        return hit ? hit.point + Vector2.up * 0.6f : p + Vector2.up * 0.6f;
    }

    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        float ready = 0.4f;
        while (true) {
            bool hunts = Sees(sight) && Mathf.Abs(player.position.y - transform.position.y) < 5f;
            float to = 0f;
            if (hunts) {
                Face();
                way = facing;
                ready -= Time.deltaTime;
                if (ready <= 0f && Gap > near - 0.6f && Gap < far && Mathf.Abs(player.position.y - transform.position.y) < 3.5f) { yield return Throw(); ready = 0.9f; continue; }
                // Too close it steps back, without turning round.
                if (Gap < near && Behind()) to = -speed * 1.5f;
                else if (Gap > far - 1.5f && Ahead(1.4f)) to = speed * 1.5f;
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(1.4f)) way = -way;
                Face(way);
                to = Ahead(1.4f) ? speed : 0f;
            }
            Slide(to);
            Show(to != 0f ? "walk" : "idle");
            yield return null;
        }
    }

    private bool Behind() => Physics2D.Raycast((Vector2)transform.position + new Vector2(-1.8f * facing, 0.8f), Vector2.down, 1.6f, groundLayers);

    private IEnumerator Throw() {
        Slide(0f);
        thrown = true;
        Vector2 foot = transform.position, from = at, back = foot + new Vector2(-2.6f * facing, 2.6f);
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        for (float t = 0f; t < tells; t += Time.deltaTime) {
            // It takes the chain in its beak, and the ball goes round behind it.
            float k = Mathf.SmoothStep(0f, 1f, t / (tells * 0.6f)), a = t * 13f;
            at = Vector2.Lerp(from, back + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 0.7f * k, k);
            Slide(0f);
            yield return null;
        }
        float reach = Mathf.Clamp(Gap, near + 0.6f, far - 0.6f);
        Vector2 aim = Floor(foot + Vector2.right * (reach * facing)), start = at;
        clips.Play("swing", swing);
        SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);
        for (float t = 0f; t < swing; t += Time.deltaTime) {
            float k = t / swing;
            at = Vector2.Lerp(start, aim, k) + Vector2.up * (4f * k * (1f - k) * 4.6f);
            // Going up it hurts nobody.
            iron.gameObject.SetActive(k > 0.45f);
            yield return null;
        }
        at = aim;
        SoundManager.PlayFrom(SoundId.HammerFalls, at);
        Shake(0.15f, 0.7f);
        yield return new WaitForSeconds(0.1f);
        iron.gameObject.SetActive(false);
        open = true;
        clips.Play("stuck");
        for (float t = 0f; t < stuck; t += Time.deltaTime) { Slide(0f); yield return null; }
        open = false;
        SoundManager.PlayFrom(SoundId.WeaponPull, transform.position);
        for (float t = 0f; t < 0.45f; t += Time.deltaTime) { at = Vector2.Lerp(aim, Floor(foot + Vector2.right * (drags * 0.8f * facing)), Mathf.SmoothStep(0f, 1f, t / 0.45f)); yield return null; }
        thrown = false;
    }

    private void LateUpdate() {
        Vector2 foot = (Vector2)transform.position + new Vector2(-0.3f * facing, 0.35f);
        if (!thrown) {
            // It drags it. The ball stays where it is until the chain is tight.
            float gap = at.x - foot.x;
            at = Floor(new Vector2(foot.x + Mathf.Clamp(gap, -drags, drags), foot.y));
        }
        float dot = 1f / PixelWorld.DotsPerUnit;
        Vector3 Dot(Vector2 p) => new(Mathf.Round(p.x / dot) * dot, Mathf.Round(p.y / dot) * dot, 0f);
        ball.position = Dot(at);
        float sag = Mathf.Max(0f, 1f - Vector2.Distance(foot, at) / 6f) * (thrown ? 0.3f : 0.6f);
        for (int i = 0; i < links.Length; i++) {
            float k = (i + 0.6f) / (links.Length + 0.8f);
            links[i].position = Dot(Vector2.Lerp(foot, at, k) + Vector2.down * Mathf.Min(sag * 4f * k * (1f - k), 0.25f));
        }
    }
}

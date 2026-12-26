using System.Collections;
using UnityEngine;

// One of the kneeling birds is not frozen. It strikes at the ice, not at him: its beak hangs in it for a moment, the ice cracks around it,
// and then the ground is gone. What it tears out it throws after him. So he has to leave the cracks, and the best place is behind the bird.
public class IceCraneAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox beak;
    [SerializeField] private Shard piece;
    [SerializeField] private float speed = 1.7f, range = 2.5f, reach = 4.6f, tells = 0.85f, hangs = 1.25f, open = 7f, flies = 0.85f, rests = 1.1f;
    [Tooltip("Where the tip of the beak goes in, and where it holds the piece")] [SerializeField] private float tip = 2.9f;
    [SerializeField] private Vector2 holds = new(2.6f, 3.9f);

    private const float Fall = 42f;
    private bool stuck;

    public int Soak(int damage, Vector2 from) => stuck ? damage * 2 : damage;

    protected override void Quiet() {
        stuck = false;
        if (beak != null) beak.gameObject.SetActive(false);
    }

    private void OnDisable() => Quiet();
    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    private IEnumerator Stand(float seconds) {
        for (float t = 0f; t < seconds; t += Time.deltaTime) { Slide(0f); yield return null; }
    }

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        float ready = 0.4f;
        while (true) {
            float to = 0f;
            if (Sees(sight) && Mathf.Abs(player.position.y - 0.9f - transform.position.y) < 4f) {
                Face();
                way = facing;
                ready -= Time.deltaTime;
                if (ready <= 0f && Gap < reach) { yield return Stab(); ready = rests; continue; }
                if (Gap > reach - 1f && Ahead(1.3f)) to = speed * 1.5f;
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(1.3f)) way = -way;
                Face(way);
                to = Ahead(1.3f) ? speed : 0f;
            }
            Slide(to);
            Show(to != 0f ? "walk" : "idle");
            yield return null;
        }
    }

    private IEnumerator Stab() {
        Slide(0f);
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.CraneCall, transform.position);
        yield return Stand(tells);
        clips.Play("stab", 0.12f);
        SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);
        yield return Stand(0.05f);
        beak.gameObject.SetActive(true);
        yield return Stand(0.13f);
        beak.gameObject.SetActive(false);

        float x = transform.position.x + tip * facing;
        Shake(0.15f, 0.9f);
        IceBits.At(new Vector2(x, transform.position.y), 9, 0.5f, 9f);
        if (ThinIce.Here != null) ThinIce.Here.Break(x, hangs, open);
        stuck = true;
        clips.Play("stuck");
        yield return Stand(hangs);
        stuck = false;

        clips.Play("yank", 0.34f);
        yield return Stand(0.36f);
        if (piece != null && player != null) {
            Vector2 from = (Vector2)transform.position + new Vector2(holds.x * facing, holds.y), to = player.position;
            Shard s = Instantiate(piece, from, Quaternion.identity);
            s.Launch(new Vector2((to.x - from.x) / flies, (to.y - from.y) / flies + Fall * flies / 2f));
            SoundManager.PlayFrom(SoundId.EnemyShot, from);
        }
        Show("idle");
    }
}

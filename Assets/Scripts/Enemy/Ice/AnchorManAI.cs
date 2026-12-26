using System.Collections;
using UnityEngine;

// He was swinging the anchor when the wave froze over him. The first blow, or somebody warm who stands there too long, sets him free, and he
// brings the stroke to its end. Where the anchor comes down a small wave runs over the ice: he has to be in the air for it. Then the
// anchor is stuck, and he hangs on to it, because it is the only thing he still has.
public class AnchorManAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox anchor;
    [SerializeField] private IceWave wave;
    [SerializeField] private float near = 4.5f, thaws = 1.1f, cracks = 0.75f, walk = 2.1f, reach = 5f, tells = 0.9f, held = 1.35f, rests = 0.7f, forgets = 7f;
    [Tooltip("Where the anchor hits the ground")] [SerializeField] private float strikes = 3f;

    private bool frozen = true, stuck, struck;

    public int Soak(int damage, Vector2 from) {
        if (!frozen) return stuck ? damage * 2 : damage;
        // The wave takes the first one.
        if (!struck) { SoundManager.PlayFrom(SoundId.GlassBreak, transform.position); IceBits.At((Vector2)transform.position + Vector2.up * 2f, 9, 1.2f, 8f); }
        struck = true;
        return 0;
    }

    protected override void Quiet() {
        stuck = struck = false;
        frozen = true;
        if (anchor != null) anchor.gameObject.SetActive(false);
    }

    private void OnDisable() => Quiet();
    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    private IEnumerator Stand(float seconds) {
        for (float t = 0f; t < seconds; t += Time.deltaTime) { Slide(0f); yield return null; }
    }

    protected override IEnumerator Live() {
        yield return null;
        while (true) {
            frozen = true;
            struck = false;
            clips.Play("frozen");
            for (float warm = 0f; !struck && warm < thaws;) {
                warm = Sees(near) ? warm + Time.deltaTime : 0f;
                Slide(0f);
                yield return null;
            }
            Face();
            clips.Play("crack", cracks);
            SoundManager.PlayFrom(SoundId.SentinelWake, transform.position);
            yield return Stand(cracks);
            SoundManager.PlayFrom(SoundId.Break, transform.position);
            IceBits.At((Vector2)transform.position + Vector2.up * 1.5f, 26, 2.4f, 14f);
            Shake(0.2f, 1.2f);
            frozen = false;
            yield return Blow();
            yield return Hunt();
            clips.Play("freeze", 0.9f);
            SoundManager.PlayFrom(SoundId.MirrorDash, transform.position);
            yield return Stand(0.95f);
        }
    }

    private IEnumerator Hunt() {
        float ready = rests, alone = 0f;
        while (alone < forgets) {
            float to = 0f;
            if (Sees(sight)) {
                alone = 0f;
                Face();
                ready -= Time.deltaTime;
                if (ready <= 0f && Gap < reach) { yield return Swing(); ready = rests; continue; }
                if (Gap > reach - 1.4f && Ahead(1.3f)) to = walk;
            } else alone += Time.deltaTime;
            Slide(to);
            Show(to != 0f ? "walk" : "stand");
            yield return null;
        }
    }

    private IEnumerator Swing() {
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.BruteTell, transform.position);
        yield return Stand(tells);
        yield return Blow();
    }

    private IEnumerator Blow() {
        clips.Play("blow", 0.16f);
        SoundManager.PlayFrom(SoundId.KnightLunge, transform.position);
        yield return Stand(0.07f);
        anchor.gameObject.SetActive(true);
        yield return Stand(0.1f);
        Vector2 at = (Vector2)transform.position + Vector2.right * (strikes * facing);
        Shake(0.2f, 1.5f);
        SoundManager.PlayFrom(SoundId.WardenSlam, at);
        IceBits.At(at, 10, 0.8f, 9f);
        if (wave != null) Instantiate(wave, at, Quaternion.identity).Run(facing);
        yield return Stand(0.06f);
        anchor.gameObject.SetActive(false);
        stuck = true;
        clips.Play("held");
        yield return Stand(held);
        stuck = false;
    }
}

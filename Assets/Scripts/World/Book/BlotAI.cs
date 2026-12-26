using System.Collections;
using UnityEngine;

// A stain that has seen him. It creeps under him as a puddle, where no blade finds it, stands up as his own shape and does what he did,
// a moment later. Whoever strikes and stays is struck by himself. Whoever strikes and steps back has it.
public class BlotAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox blade;
    [SerializeField] private float creeps = 4.6f, near = 2.8f, risesIn = 0.55f, echo = 0.6f, patience = 1.5f, lunge = 1.1f, lies = 1.4f;
    [SerializeField] private int blows = 2;

    private bool puddle = true;
    private float struck = -9f;
    private PlayerCombat combat;

    // Nobody cuts water.
    public int Soak(int damage, Vector2 from) => puddle ? 0 : damage;

    protected override void Start() {
        base.Start();
        if (player == null) return;
        combat = player.GetComponentInParent<PlayerCombat>();
        if (combat == null) combat = player.GetComponentInChildren<PlayerCombat>();
        if (combat != null) combat.Swung += Saw;
    }

    private void OnDestroy() { if (combat != null) combat.Swung -= Saw; }

    private void Saw(Vector2 at) { if (!puddle && Gap < 7f) struck = Time.time; }

    protected override void Quiet() {
        puddle = true;
        blade.gameObject.SetActive(false);
    }

    private bool Level => player != null && Mathf.Abs(player.position.y - 0.9f - transform.position.y) < 3f;

    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        float waits = 0.3f;
        while (true) {
            waits -= Time.deltaTime;
            float to = 0f;
            Show("pool");
            if (Sees(sight) && Level) {
                Face();
                way = facing;
                if (Gap < near && waits <= 0f) { yield return Stands(); waits = lies; continue; }
                // After it has fallen back it first runs away from him.
                if (waits > 0.4f) Face(-facing);
                if (Ahead(1f) && (Gap > near * 0.8f || waits > 0.4f)) to = creeps;
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > 5f && Mathf.Sign(off) == way || !Ahead(1f)) way = -way;
                Face(way);
                to = Ahead(1f) ? 1.4f : 0f;
            }
            Slide(to);
            yield return null;
        }
    }

    private IEnumerator Stands() {
        Slide(0f);
        Face();
        clips.Play("rise", risesIn);
        SoundManager.PlayFrom(SoundId.WraithRise, transform.position);
        yield return Still(risesIn);
        puddle = false;
        struck = -9f;
        for (int i = 0; i < blows; i++) {
            clips.Play("idle");
            float since = Time.time;
            while (struck < since && Time.time - since < patience) {
                Face();
                // It keeps the distance he keeps.
                Slide(Gap > 2.2f && Gap < 9f && Ahead(1f) ? 2.6f : 0f);
                yield return null;
            }
            Slide(0f);
            Face();
            clips.Play("tell", echo);
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            yield return Still(echo);
            clips.Play("strike", 0.34f);
            SoundManager.PlayFrom(SoundId.Attack, transform.position);
            blade.gameObject.SetActive(true);
            for (float t = 0f; t < 0.14f; t += Time.deltaTime) { Slide(Ahead(0.9f) ? lunge / 0.14f : 0f); yield return null; }
            Slide(0f);
            blade.gameObject.SetActive(false);
            yield return Still(0.4f);
            if (!Level || Gap > 9f) break;
        }
        clips.Play("sink", 0.4f);
        yield return Still(0.32f);
        puddle = true;
        yield return Still(0.1f);
    }

    private IEnumerator Still(float time) {
        for (float t = 0f; t < time; t += Time.deltaTime) { Slide(0f); yield return null; }
    }
}

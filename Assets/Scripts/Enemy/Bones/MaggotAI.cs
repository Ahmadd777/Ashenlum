using System.Collections;
using UnityEngine;

// It burns. Where it rolls the bone stays alight behind it for a while, so he must choose where his feet go next.
// When the roll is over its fire is spent: grey, soft and slow. That is the moment to strike.
public class MaggotAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox hot;
    [SerializeField] private BoneFlame flame;
    [SerializeField] private float walk = 1.3f, range = 4f, tells = 0.85f, fast = 10.5f, rolls = 0.9f, lies = 1.7f, rests = 1.1f, longest = 11f;
    [Tooltip("One flame for so much of the way")] [SerializeField] private float every = 1.1f;

    private bool spent;

    public int Soak(int damage, Vector2 from) => spent ? damage * 2 : damage;

    protected override void Quiet() {
        spent = false;
        if (hot != null) hot.gameObject.SetActive(false);
    }

    private void OnDisable() => Quiet();
    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        float ready = 0.4f;
        while (true) {
            float to = 0f;
            if (Sees(sight) && Mathf.Abs(player.position.y - 0.8f - transform.position.y) < 2.4f) {
                Face();
                way = facing;
                ready -= Time.deltaTime;
                if (ready <= 0f && Gap < longest) { yield return Roll(); ready = rests; continue; }
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(0.9f)) way = -way;
                Face(way);
                to = Ahead(0.9f) ? walk : 0f;
            }
            Slide(to);
            Show(to != 0f ? "crawl" : "idle");
            yield return null;
        }
    }

    private IEnumerator Roll() {
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        for (float t = 0f; t < tells; t += Time.deltaTime) { Slide(0f); yield return null; }

        clips.Play("roll");
        SoundManager.PlayFrom(SoundId.GrubRoll, transform.position);
        hot.gameObject.SetActive(true);
        float last = transform.position.x;
        // It never rolls off its own bone.
        for (float t = 0f; t < rolls && Ahead(0.9f); t += Time.deltaTime) {
            Slide(fast);
            if (Mathf.Abs(transform.position.x - last) >= every) {
                last = transform.position.x;
                Instantiate(flame, new Vector3(last - 0.5f * facing, transform.position.y, 0f), Quaternion.identity);
            }
            yield return null;
        }
        hot.gameObject.SetActive(false);

        spent = true;
        clips.Play("spent");
        for (float t = 0f; t < lies; t += Time.deltaTime) { Slide(0f); yield return null; }
        spent = false;
        clips.Play("light");
        for (float t = 0f; t < 0.3f; t += Time.deltaTime) { Slide(0f); yield return null; }
    }
}

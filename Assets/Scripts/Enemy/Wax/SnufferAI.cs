using System.Collections;
using UnityEngine;

// A servant with a bell on a pole. It does not care who he is: it goes from flame to flame and puts out what burns. In its way he gets the bell on his head.
public class SnufferAI : Foe {
    [SerializeField] private EnemyHitbox bell;
    [SerializeField] private float walk = 2.2f, hurry = 4.2f, sees = 16f, reach = 3.4f, tells = 0.8f, holds = 0.6f;

    private Candle[] all;

    protected override void Quiet() { if (bell != null) bell.gameObject.SetActive(false); }
    private void OnDisable() => Quiet();
    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }
    private IEnumerator Stand(float time) { for (float t = 0f; t < time; t += Time.deltaTime) { Slide(0f); yield return null; } }

    // Only what stands on its own floor.
    private Candle Burning() {
        Candle best = null;
        float near = sees;
        foreach (Candle c in all) {
            float d = Mathf.Abs(c.transform.position.x - transform.position.x);
            if (!c.Lit || Mathf.Abs(c.Foot - transform.position.y) > 1.5f || d > near) continue;
            near = d;
            best = c;
        }
        return best;
    }

    protected override IEnumerator Live() {
        yield return null;
        all = FindObjectsByType<Candle>(FindObjectsSortMode.None);
        int way = 1;
        while (true) {
            Candle to = Burning();
            float speed;
            if (to != null) {
                float d = to.transform.position.x - transform.position.x;
                Face(d < 0f ? -1 : 1);
                if (Mathf.Abs(d) < reach) { yield return Snuff(to); continue; }
                speed = Ahead(0.9f) ? hurry : 0f;
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > 5f && Mathf.Sign(off) == way || !Ahead(1.8f)) way = -way;
                Face(way);
                speed = Ahead(0.9f) ? walk : 0f;
            }
            Slide(speed);
            Show(speed == 0f ? "idle" : "walk");
            yield return null;
        }
    }

    private IEnumerator Snuff(Candle c) {
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return Stand(tells);
        clips.Play("snuff");
        bell.gameObject.SetActive(true);
        c.Snuff();
        yield return Stand(0.14f);
        bell.gameObject.SetActive(false);
        clips.Play("held");
        yield return Stand(holds);
    }
}

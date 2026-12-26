using System.Collections;
using UnityEngine;

// He swallowed his own furnace, so the iron on him turns a blow. On three he opens the door and leans back, on one the fire comes out,
// and until the next three he stands there open and empty: that is when he can be hurt.
public class StokerAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox fire;
    [SerializeField] private float speed = 2.2f, range = 5.5f, reach = 5.4f, near = 3f;

    private bool open;

    public int Soak(int damage, Vector2 from) => open ? damage * 2 : Mathf.Max(1, damage / 2);

    protected override void Quiet() {
        open = false;
        fire.gameObject.SetActive(false);
    }

    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        while (true) {
            bool hunts = Sees(sight) && Mathf.Abs(player.position.y - transform.position.y) < 5f;
            if (hunts) { Face(); way = facing; }
            else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(1.4f) || Hammer.Over((Vector2)transform.position + new Vector2(way, 1f), 1f)) way = -way;
                Face(way);
            }
            if (hunts && Gap < reach && Beat.Step == 2 && Beat.Since < 0.12f) { yield return Blast(); continue; }
            bool goes = Ahead(1.4f) && (!hunts || Gap > near && Mathf.Abs(transform.position.x + facing - home.x) < range * 1.7f);
            Slide(goes ? speed * (hunts ? 1.4f : 1f) : 0f);
            Show(goes ? "walk" : "idle");
            yield return null;
        }
    }

    private IEnumerator Blast() {
        Slide(0f);
        open = true;
        clips.Play("open", Beat.Seconds * 1.5f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return Beat.Wait(2);
        clips.Play("blast", Beat.Seconds * 0.45f);
        SoundManager.PlayFrom(SoundId.WardenStoke, transform.position);
        fire.gameObject.SetActive(true);
        yield return new WaitForSeconds(Beat.Seconds * 0.7f);
        fire.gameObject.SetActive(false);
        clips.Play("spent");
        yield return Beat.Till(2);
        open = false;
    }
}

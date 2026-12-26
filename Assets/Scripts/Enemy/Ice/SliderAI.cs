using System.Collections;
using UnityEngine;

// On its feet it is slow. On its belly nothing stops it: no edge, no hole, not the other side of the world. Only a wall, and then it lies
// on its back and cannot get up. He jumps over it, or stands so that there is a wall behind him.
[RequireComponent(typeof(LakeFaller))]
public class SliderAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox belly;
    [SerializeField] private float walk = 1.6f, range = 5f, tells = 0.8f, fast = 17f, drag = 3.2f, slow = 6f, lies = 1.7f, rests = 1.2f, longest = 13f;

    private bool helpless;

    public int Soak(int damage, Vector2 from) => helpless ? damage * 2 : damage;

    protected override void Awake() {
        base.Awake();
        // It lives where it comes up.
        GetComponent<LakeFaller>().Crossed += () => home = transform.position;
    }

    protected override void Quiet() {
        helpless = false;
        if (belly != null) belly.gameObject.SetActive(false);
    }

    private void OnDisable() => Quiet();
    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }
    private bool Down => Physics2D.Raycast((Vector2)transform.position + Vector2.up * 0.4f, Vector2.down, 0.65f, groundLayers);
    private bool Wall => Physics2D.Raycast((Vector2)transform.position + Vector2.up * 0.7f, Vector2.right * facing, 1.2f, groundLayers);

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        float ready = 0.3f;
        while (true) {
            float to = 0f;
            if (Sees(sight) && Mathf.Abs(player.position.y - 0.9f - transform.position.y) < 2.6f) {
                Face();
                way = facing;
                ready -= Time.deltaTime;
                if (ready <= 0f && Gap < longest && Down) { yield return Go(); ready = rests; continue; }
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(1f)) way = -way;
                Face(way);
                to = Ahead(1f) ? walk : 0f;
            }
            Slide(to);
            Show(to != 0f ? "walk" : "idle");
            yield return null;
        }
    }

    private IEnumerator Go() {
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        for (float t = 0f; t < tells; t += Time.deltaTime) { Slide(0f); yield return null; }
        clips.Play("dive", 0.16f);
        SoundManager.PlayFrom(SoundId.GrubRoll, transform.position);
        belly.gameObject.SetActive(true);
        float speed = fast;
        for (float t = 0f; speed > slow; t += Time.deltaTime) {
            bool down = Down;
            // In the air it loses nothing.
            if (down) speed -= drag * Time.deltaTime * (t < 0.6f ? 0f : 1.6f);
            if (t > 0.16f) Show(down ? "slide" : "air");
            if (Wall) { yield return Bump(); yield break; }
            Slide(speed);
            yield return null;
        }
        belly.gameObject.SetActive(false);
        clips.Play("up", 0.3f);
        for (float t = 0f; t < 0.32f; t += Time.deltaTime) { Slide(slow * (1f - t / 0.32f)); yield return null; }
    }

    private IEnumerator Bump() {
        belly.gameObject.SetActive(false);
        helpless = true;
        Shake(0.12f, 0.8f);
        SoundManager.PlayFrom(SoundId.GolemSlam, transform.position);
        IceBits.At((Vector2)transform.position + new Vector2(facing, 0.5f), 8, 0.4f, 8f);
        clips.Play("bump", 0.3f);
        body.linearVelocity = new Vector2(-4.5f * facing, 9f);
        for (float t = 0f; t < 0.34f; t += Time.deltaTime) yield return null;
        clips.Play("back");
        for (float t = 0f; t < lies; t += Time.deltaTime) { if (Down) Slide(0f); yield return null; }
        helpless = false;
        clips.Play("up", 0.3f);
        for (float t = 0f; t < 0.32f; t += Time.deltaTime) { Slide(0f); yield return null; }
    }
}

using System.Collections;
using UnityEngine;

// The one who crosses out. Its red beak draws a stroke through the line he stands on, and what is crossed out does not stay: a moment later
// thorns of ink come up out of it. So he has to be off that line, in the air or behind the bird, and there its back is open.
public class InkHeronAI : Foe, IArmoured {
    [SerializeField] private SpriteRenderer stroke, thorns;
    [SerializeField] private Sprite[] grows;
    [SerializeField] private EnemyHitbox prick;
    [SerializeField] private BoxCollider2D pricks;
    [SerializeField] private float speed = 1.6f, range = 6f, tells = 0.85f, longest = 11f, draws = 34f, fuse = 0.62f, stands = 0.4f, wipes = 1.2f;

    private bool open;

    public int Soak(int damage, Vector2 from) => open ? damage * 2 : damage;

    protected override void Awake() {
        base.Awake();
        // They stay where they were drawn, also when the bird turns round.
        stroke.transform.SetParent(null, true);
        thorns.transform.SetParent(null, true);
    }

    private void OnDestroy() {
        if (stroke != null) Destroy(stroke.gameObject);
        if (thorns != null) Destroy(thorns.gameObject);
    }

    private void OnDisable() => Quiet();

    protected override void Quiet() {
        open = false;
        if (stroke != null) stroke.enabled = false;
        if (thorns != null) thorns.gameObject.SetActive(false);
    }

    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        float ready = 0.5f;
        while (true) {
            float to = 0f;
            bool hunts = Sees(sight) && Mathf.Abs(player.position.y - transform.position.y) < 4.5f;
            if (hunts) {
                Face();
                way = facing;
                ready -= Time.deltaTime;
                if (ready <= 0f && Gap < longest && Mathf.Abs(player.position.y - 0.9f - transform.position.y) < 2.6f) { yield return Cross(); ready = 0.8f; continue; }
                if (Gap > 6f && Ahead(1.2f)) to = speed * 1.6f;
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(1.2f)) way = -way;
                Face(way);
                to = Ahead(1.2f) ? speed : 0f;
            }
            Slide(to);
            Show(to != 0f ? "walk" : "idle");
            yield return null;
        }
    }

    private IEnumerator Cross() {
        Slide(0f);
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.CraneCall, transform.position);
        for (float t = 0f; t < tells; t += Time.deltaTime) { Slide(0f); yield return null; }

        // As far as the line goes.
        float foot = transform.position.y, from = transform.position.x + 1.2f * facing, length = 0f;
        while (length < longest && Physics2D.Raycast(new Vector2(from + (length + 0.5f) * facing, foot + 0.5f), Vector2.down, 1f, groundLayers)) length += 0.5f;
        clips.Play("cross", 0.24f);
        SoundManager.PlayFrom(SoundId.Paper, transform.position);
        stroke.enabled = length > 0f;
        stroke.color = Color.white;
        for (float l = 0f; l < length; l += draws * Time.deltaTime) { Lay(stroke, from, foot, l); Slide(0f); yield return null; }
        Lay(stroke, from, foot, length);

        open = true;
        for (float t = 0f; t < fuse; t += Time.deltaTime) {
            if (t > 0.2f && clips.Now != "wipe") clips.Play("wipe");
            stroke.color = new Color(1f, 1f, 1f, t > fuse * 0.5f && Mathf.Repeat(t, 0.12f) < 0.05f ? 0.35f : 1f);
            Slide(0f);
            yield return null;
        }
        stroke.enabled = false;
        if (length > 0f) {
            thorns.gameObject.SetActive(true);
            SoundManager.PlayFrom(SoundId.WraithGrasp, thorns.transform.position);
            pricks.enabled = false;
            for (float t = 0f; t < stands; t += Time.deltaTime) {
                float k = t / stands;
                thorns.sprite = grows[k < 0.12f ? 0 : k < 0.24f ? 1 : k < 0.8f ? 2 : 0];
                Lay(thorns, from, foot, length);
                pricks.size = new Vector2(length - 0.3f, 1.1f);
                pricks.offset = new Vector2(length * 0.5f, 0.55f);
                // Only what stands up pricks.
                pricks.enabled = k > 0.12f && k < 0.8f;
                Slide(0f);
                yield return null;
            }
            thorns.gameObject.SetActive(false);
        }
        for (float t = 0f; t < wipes - stands; t += Time.deltaTime) { Slide(0f); yield return null; }
        open = false;
    }

    private void Lay(SpriteRenderer r, float from, float foot, float length) {
        float left = facing > 0 ? from : from - length;
        r.transform.position = new Vector3(Mathf.Round(left * 16f) / 16f, foot, 0f);
        r.size = new Vector2(Mathf.Max(length, 0.1f), r.sprite.bounds.size.y);
    }
}

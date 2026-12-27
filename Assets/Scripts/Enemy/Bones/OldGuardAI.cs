using System.Collections;
using UnityEngine;

// Armour with nobody in it. A coal burns in its breast and wears it. Beaten, the armour falls in a heap and the coal hops out: strike the coal
// before it is home again, or the guard stands up once more.
public class OldGuardAI : Foe, IArmoured {
    [SerializeField] private EnemyHitbox axe;
    [SerializeField] private BoxCollider2D body2;
    [SerializeField] private Coal coal;
    [SerializeField] private EnemyHealth life;
    [SerializeField] private float walk = 2.3f, range = 5f, reach = 4.4f, tells = 0.8f, strikes = 0.16f, holds = 0.75f, rests = 0.9f;
    [Tooltip("So many hits until it falls apart")] [SerializeField] private int plates = 12;
    [SerializeField] private float lies = 4.2f;

    private int left;
    private bool down, gone;

    // The armour itself never dies: its life is a number nobody reaches. Only when the coal is out does it go.
    public int Soak(int damage, Vector2 from) {
        if (gone) return damage;
        if (down) return 0;
        left -= damage;
        return 1;
    }

    protected override void Awake() {
        base.Awake();
        coal.Struck += () => gone = true;
    }

    protected override void Quiet() {
        left = plates;
        down = gone = false;
        if (axe != null) axe.gameObject.SetActive(false);
        if (coal != null) coal.gameObject.SetActive(false);
        if (body2 != null) body2.enabled = true;
    }

    private void OnDisable() => Quiet();
    private void Show(string clip) { if (clips.Now != clip) clips.Play(clip); }
    private IEnumerator Stand(float time) { for (float t = 0f; t < time && left > 0; t += Time.deltaTime) { Slide(0f); yield return null; } }

    protected override IEnumerator Live() {
        yield return null;
        int way = Random.value < 0.5f ? 1 : -1;
        float ready = 0.3f;
        while (true) {
            if (left <= 0) { yield return Fall(); ready = 0.5f; continue; }
            float to = 0f;
            if (Sees(sight) && Mathf.Abs(player.position.y - 0.8f - transform.position.y) < 3f) {
                Face();
                way = facing;
                ready -= Time.deltaTime;
                if (Gap < reach) { if (ready <= 0f) { yield return Strike(); ready = rests; continue; } }
                else to = Ahead(1f) ? walk : 0f;
            } else {
                float off = transform.position.x - home.x;
                if (Mathf.Abs(off) > range && Mathf.Sign(off) == way || !Ahead(1f)) way = -way;
                Face(way);
                to = Ahead(1f) ? walk * 0.6f : 0f;
            }
            Slide(to);
            Show(to != 0f ? "walk" : "idle");
            yield return null;
        }
    }

    private IEnumerator Strike() {
        clips.Play("tell", tells);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return Stand(tells);
        if (left <= 0) yield break;
        clips.Play("blow", strikes);
        SoundManager.PlayFrom(SoundId.GolemSlam, transform.position);
        yield return Stand(strikes * 0.5f);
        axe.gameObject.SetActive(true);
        Shake(0.1f, 0.7f);
        yield return Stand(strikes * 0.5f + 0.1f);
        axe.gameObject.SetActive(false);
        // The axe sticks in the bone: his moment.
        clips.Play("held");
        yield return Stand(holds);
    }

    private IEnumerator Fall() {
        down = true;
        axe.gameObject.SetActive(false);
        body2.enabled = false;
        clips.Play("fall", 0.2f);
        SoundManager.PlayFrom(SoundId.GlassBreak, transform.position);
        IceBits.At((Vector2)transform.position + Vector2.up * 1.6f, 14, 0.8f, 8f, IceBits.Hot);
        Shake(0.15f, 0.9f);
        int away = player != null && player.position.x > transform.position.x ? -1 : 1;
        coal.Leave((Vector2)transform.position + Vector2.up * 1.4f, away, lies);
        for (float t = 0f; t < 0.2f; t += Time.deltaTime) { Slide(0f); yield return null; }
        clips.Play("heap");
        while (coal.Out) { Slide(0f); if (coal.Nearly) Show("shake"); yield return null; }
        if (gone) {
            // It may still be safe from the last blow for a moment.
            while (true) { life.TakeDamage(99999, transform.position); yield return null; }
        }
        clips.Play("rise", 0.45f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        for (float t = 0f; t < 0.45f; t += Time.deltaTime) { Slide(0f); yield return null; }
        body2.enabled = true;
        left = plates;
        down = false;
    }
}

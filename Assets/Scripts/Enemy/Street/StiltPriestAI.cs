using System.Collections;
using UnityEngine;

// He walks over the water on fifteen units of wood. While the street is under it he swings his lamp at whoever wades by. When it is dry he
// is far overhead and rings the water back. His legs are down there with the hero, though: two blows and he lies in the street.
public class StiltPriestAI : Foe {
    [SerializeField] private Transform[] legs;
    [SerializeField] private SpriteRenderer[] wood;
    [SerializeField] private EnemyHitbox lamp;
    [SerializeField] private BoxCollider2D hurt;
    [SerializeField] private Collider2D shins;
    [SerializeField] private float tall = 15.4f, range = 7f, speed = 2f;
    [Tooltip("The lamp")] [SerializeField] private float tellTime = 0.85f, reach = 5f;
    [Tooltip("The bell")] [SerializeField] private float patience = 4.5f, ringTime = 1.5f;
    [Tooltip("In the street")] [SerializeField] private float liesTime = 4f;
    [SerializeField] private int blows = 2;

    private float stride, dry;
    private int left;
    private bool tripped, down;

    protected override void Quiet() {
        lamp.gameObject.SetActive(false);
        down = tripped = false;
        left = blows;
        dry = 0f;
        Shape(false);
        Legs(0f, 1f);
        transform.position = home;
    }

    // Somebody is at the legs.
    public void Chop() {
        if (down || tripped) return;
        SoundManager.PlayFrom(SoundId.Break, shins.bounds.center);
        if (--left <= 0) tripped = true;
    }

    private void Update() => dry = Tide.Dry ? dry + Time.deltaTime : 0f;

    private void Shape(bool lies) {
        hurt.offset = lies ? new Vector2(0f, 0.6f) : new Vector2(0f, 1.4f);
        hurt.size = lies ? new Vector2(3.4f, 1.2f) : new Vector2(1.6f, 2.8f);
        shins.enabled = !lies;
    }

    private void Legs(float swing, float stand) {
        for (int i = 0; i < legs.Length; i++) {
            float side = i == 0 ? 1f : -1f;
            legs[i].localRotation = Quaternion.Euler(0f, 0f, side * swing + (1f - stand) * (60f + i * 25f) * -facing);
            wood[i].color = new Color(1f, 1f, 1f, Mathf.Clamp01(stand * 1.6f));
        }
    }

    protected override IEnumerator Live() {
        int way = Random.value < 0.5f ? 1 : -1;
        while (true) {
            if (tripped) { yield return Fall(); continue; }
            float high = player != null ? player.position.y - transform.position.y : 99f;
            if (Gap < reach - 0.6f && high > -3.2f && high < 5f) { yield return Swing(); continue; }
            if (dry > patience && Gap < 26f) { yield return Ring(); continue; }
            clips.Play("walk");
            bool hunts = Gap < 13f && high > -5f;
            if (hunts) way = player.position.x < transform.position.x ? -1 : 1;
            else if (Mathf.Abs(transform.position.x - home.x) > range && Mathf.Sign(transform.position.x - home.x) == way) way = -way;
            Face(way);
            float go = speed * (hunts ? 1.5f : 1f), next = transform.position.x + way * go * Time.deltaTime;
            if (Mathf.Abs(next - home.x) < range + 0.5f) transform.position = new Vector3(next, home.y, 0f);
            else if (hunts) clips.Play("idle");
            stride += Time.deltaTime * go * 1.3f;
            Legs(3.2f * Mathf.Sin(stride), 1f);
            yield return null;
        }
    }

    private IEnumerator Swing() {
        Face();
        clips.Play("tell", tellTime);
        for (float t = 0f; t < tellTime; t += Time.deltaTime) { if (tripped) yield break; yield return null; }
        clips.Play("swing", 0.36f);
        SoundManager.PlayFrom(SoundId.EnemyLunge, transform.position);
        yield return new WaitForSeconds(0.07f);
        lamp.gameObject.SetActive(true);
        yield return new WaitForSeconds(0.2f);
        lamp.gameObject.SetActive(false);
        yield return new WaitForSeconds(0.1f);
        clips.Play("idle");
        for (float t = 0f; t < 0.9f; t += Time.deltaTime) { if (tripped) yield break; yield return null; }
    }

    private IEnumerator Ring() {
        clips.Play("call");
        for (float t = 0f, next = 0f; t < ringTime; t += Time.deltaTime) {
            if (tripped) yield break;
            if (t >= next) { next += 0.5f; SoundManager.PlayFrom(SoundId.Clang, transform.position); LightFlash.Ring((Vector2)transform.position + Vector2.up * 3f, 3f, 0.4f, new Color(1f, 0.86f, 0.5f)); }
            yield return null;
        }
        Tide.Call();
        yield return new WaitForSeconds(0.6f);
    }

    private IEnumerator Fall() {
        lamp.gameObject.SetActive(false);
        down = true;
        clips.Play("fall", 0.6f);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        float street = home.y - tall;
        Vector2 from = transform.position;
        for (float t = 0f; t < 1f; t += Time.deltaTime / 0.75f) {
            transform.position = new Vector3(from.x + facing * 2f * t, Mathf.Max(Mathf.Lerp(from.y, street, t * t), Tide.Level - 1f), 0f);
            Legs(0f, 1f - t);
            yield return null;
        }
        Shape(true);
        Shake(0.25f, 0.8f);
        SoundManager.PlayFrom(Tide.Level > street + 1f ? SoundId.Splash : SoundId.Land, transform.position);
        clips.Play("down");
        // He swims no better than the hero does.
        for (float t = 0f; t < liesTime; t += Time.deltaTime) { transform.position = new Vector3(transform.position.x, Mathf.Max(street, Tide.Level - 1f), 0f); yield return null; }
        Shape(false);
        shins.enabled = false;
        clips.Play("idle");
        from = transform.position;
        float to = Mathf.Clamp(from.x, home.x - range, home.x + range);
        for (float t = 0f; t < 1f; t += Time.deltaTime / 1.1f) {
            float s = Mathf.SmoothStep(0f, 1f, t);
            transform.position = new Vector3(Mathf.Lerp(from.x, to, s), Mathf.Lerp(from.y, home.y, s), 0f);
            Legs(0f, s);
            yield return null;
        }
        transform.position = new Vector3(to, home.y, 0f);
        Legs(0f, 1f);
        Shape(false);
        left = blows;
        down = tripped = false;
    }
}

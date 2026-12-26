using System.Collections;
using UnityEngine;

// Two eyes under the water. They follow whoever wades, and where he stands still for long they come up with everything behind them. When
// the street is dry it lies there like any fish. So nobody stands about in the water, and whoever has a bell has nothing to fear.
public class TwoEyesAI : Foe {
    [SerializeField] private EnemyHitbox jaws;
    [SerializeField] private Collider2D hurt;
    [Tooltip("How far to each side of where it was put")] [SerializeField] private float range = 16f;
    [SerializeField] private float speed = 8f, patience = 1f, tellTime = 0.8f, restTime = 1.6f;

    private const float Eyes = 2.5f, Under = 3f;
    private PlayerMovement hero;

    protected override void Start() {
        base.Start();
        if (player != null) hero = player.GetComponentInParent<PlayerMovement>();
    }

    protected override void Quiet() {
        jaws.gameObject.SetActive(false);
        hurt.enabled = false;
    }

    private bool Prey => hero != null && hero.Wade < 1f && Mathf.Abs(player.position.x - home.x) < range && Mathf.Abs(player.position.y - Tide.Level) < 3f;
    // The deeper it goes the less is seen of it.
    private float Deep => Tide.Level - Under - Eyes;

    private void At(float x, float y) => transform.position = new Vector3(x, Mathf.Max(home.y, y), 0f);

    protected override IEnumerator Live() {
        float waded = 0f;
        yield return null;
        while (true) {
            // Not enough water to hide in.
            if (Deep < home.y + 0.5f) { yield return Stranded(); waded = 0f; continue; }
            hurt.enabled = false;
            sprite.sortingOrder = 43;
            sprite.flipX = false;
            clips.Play("eyes");
            float x = transform.position.x;
            if (Prey) {
                waded += Time.deltaTime;
                x = Mathf.MoveTowards(x, player.position.x, speed * Time.deltaTime);
            } else {
                waded = 0f;
                x = Mathf.MoveTowards(x, home.x + 4f * Mathf.Sin(Time.time * 0.4f), 3f * Time.deltaTime);
            }
            At(x, Deep + 0.15f * Mathf.Sin(Time.time * 2f));
            if (waded > patience && Mathf.Abs(player.position.x - x) < 1.3f) { yield return Leap(); waded = 0f; continue; }
            yield return null;
        }
    }

    private IEnumerator Leap() {
        clips.Play("wide", tellTime);
        float x = transform.position.x;
        for (float t = 0f; t < tellTime && Deep > home.y + 0.5f; t += Time.deltaTime) {
            // It aims for the first half. After that he only has to go on.
            if (t < tellTime * 0.5f && player != null) x = Mathf.MoveTowards(x, player.position.x, speed * Time.deltaTime);
            At(x + 0.06f * Mathf.Sin(t * 60f), Deep + t);
            yield return null;
        }
        if (Deep < home.y + 0.5f) yield break;
        SoundManager.PlayFrom(SoundId.Splash, transform.position);
        SoundManager.PlayFrom(SoundId.GulperLeap, transform.position);
        sprite.sortingOrder = 2;
        clips.Play("leap", 0.5f);
        hurt.enabled = true;
        jaws.gameObject.SetActive(true);
        const float Up = 0.16f, Hang = 0.55f, Down = 0.45f;
        float low = Deep - 1.5f;
        for (float t = 0f; t < Up + Hang + Down; t += Time.deltaTime) {
            if (t > Up + 0.1f) jaws.gameObject.SetActive(false);
            float up = t < Up ? t / Up : t < Up + Hang ? 1f : 1f - Mathf.Pow((t - Up - Hang) / Down, 2f);
            At(x, Mathf.Lerp(low, Tide.Level - 1.7f, up) + (t > Up && t < Up + Hang ? 0.4f * Mathf.Sin((t - Up) / Hang * Mathf.PI) : 0f));
            yield return null;
        }
        Quiet();
        SoundManager.PlayFrom(SoundId.Splash, transform.position);
        clips.Play("eyes");
        sprite.sortingOrder = 43;
        for (float t = 0f; t < restTime; t += Time.deltaTime) { At(x, Deep - 1f); yield return null; }
    }

    private IEnumerator Stranded() {
        jaws.gameObject.SetActive(false);
        sprite.sortingOrder = 2;
        clips.Play("flop");
        hurt.enabled = true;
        Face();
        while (Deep < home.y + 0.5f) {
            At(transform.position.x, Tide.Level - 1.2f);
            yield return null;
        }
    }
}

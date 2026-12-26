using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// A seed on the sleeper's back. Struck, it shoots up into a step, carries him for a while and withers. It stands on her, so it goes up with her
// chest: seed and breath together reach what neither reaches alone.
public class SeedPod : MonoBehaviour, IDamageable {
    [SerializeField] private float height = 4.6f;
    [SerializeField] private float growTime = 0.45f;
    [SerializeField] private float holds = 6f;
    [Tooltip("It droops this long before it goes, so nobody is dropped without a word")] [SerializeField] private float droops = 1.4f;
    [SerializeField] private float shrinkTime = 0.5f;
    [Tooltip("Off for a seed in a room that does not breathe")] [SerializeField] private bool onHer = true;

    [Header("Parts")]
    [SerializeField] private SpriteRenderer pod;
    [SerializeField] private LiftBasket cap;
    [SerializeField] private SpriteRenderer capPicture;
    [SerializeField] private SpriteRenderer stalk;
    [SerializeField] private Collider2D step;
    [SerializeField] private Sprite fresh;
    [SerializeField] private Sprite tired;

    private static readonly List<SeedPod> all = new();

    private float ground, grown;
    private bool busy;
    private Vector3 podAt;

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (!busy) StartCoroutine(Life());
        return false;
    }

    private void OnEnable() {
        all.Add(this);
        // Put away in the middle of its life (a fight does that) it begins again as a seed.
        if (busy) { busy = false; Show(false); }
    }
    private void OnDisable() => all.Remove(this);

    // For whoever cannot leave a step alone: the nearest one that stands.
    public static SeedPod Nearest(Vector2 to, float within) {
        SeedPod best = null;
        foreach (SeedPod p in all) {
            float d = Mathf.Abs(p.transform.position.x - to.x);
            if (d > within || !p.step.enabled || Mathf.Abs(p.transform.position.y - to.y) > 5f) continue;
            within = d;
            best = p;
        }
        return best;
    }

    public void Cut() {
        if (!step.enabled) return;
        StopAllCoroutines();
        StartCoroutine(Fall());
    }

    private IEnumerator Fall() {
        busy = true;
        step.enabled = false;
        capPicture.sprite = tired;
        capPicture.transform.localPosition = Vector3.zero;
        SoundManager.PlayFrom(SoundId.HitDealt, transform.position);
        float high = grown;
        for (float t = 0f; t < 0.3f; t += Time.fixedDeltaTime) {
            grown = high * (1f - t * t / 0.09f);
            yield return new WaitForFixedUpdate();
        }
        Show(false);
        yield return new WaitForSeconds(0.6f);
        busy = false;
    }

    public bool TakeBurn(int damage, Vector2 attackerPos) => TakeDamage(damage, attackerPos);

    private void Start() {
        ground = transform.position.y;
        podAt = pod.transform.localPosition;
        Show(false);
    }

    private float Rise => onHer ? Sleeper.RiseAt(transform.position.x) : 0f;

    private void FixedUpdate() => cap.Go(ground + Rise + grown);

    private void LateUpdate() {
        float foot = ground + Mathf.Round(Rise * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;
        transform.position = new Vector3(transform.position.x, foot, 0f);
        if (!stalk.enabled) return;
        // It hangs from the step, and the ground hides what has not come out yet.
        float high = Mathf.Max(0.0625f, cap.transform.position.y - foot);
        stalk.size = new Vector2(stalk.size.x, high);
        stalk.transform.position = new Vector3(transform.position.x, cap.transform.position.y, 0f);
    }

    private void Show(bool on) {
        capPicture.enabled = stalk.enabled = step.enabled = on;
        capPicture.sprite = fresh;
        pod.enabled = !on;
        grown = 0f;
    }

    private IEnumerator Life() {
        busy = true;
        SoundManager.PlayFrom(SoundId.HitDealt, transform.position);
        // It shudders first. That is when he learns that it was he who did it.
        for (int i = 0; i < 4; i++) {
            pod.transform.localPosition = podAt + new Vector3(i % 2 == 0 ? 0.0625f : -0.0625f, 0f, 0f);
            yield return new WaitForSeconds(0.04f);
        }
        pod.transform.localPosition = podAt;
        Show(true);
        for (float t = 0f; t < growTime; t += Time.fixedDeltaTime) {
            float k = 1f - t / growTime;
            grown = height * (1f - k * k);
            yield return new WaitForFixedUpdate();
        }
        grown = height;
        yield return new WaitForSeconds(holds - droops);
        capPicture.sprite = tired;
        for (float t = 0f; t < droops; t += Time.deltaTime) {
            capPicture.transform.localPosition = new Vector3(0f, t > droops * 0.5f && Mathf.Repeat(t, 0.16f) < 0.08f ? -0.0625f : 0f, 0f);
            yield return null;
        }
        capPicture.transform.localPosition = Vector3.zero;
        step.enabled = false;
        for (float t = 0f; t < shrinkTime; t += Time.fixedDeltaTime) {
            grown = height * (1f - t / shrinkTime);
            yield return new WaitForFixedUpdate();
        }
        Show(false);
        busy = false;
    }
}

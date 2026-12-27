using System.Collections;
using UnityEngine;

// One of her young on its red thread. The thread shows where it comes down. For a moment it sticks in the floor: struck then, it is free, and she feels it.
public class DivingKite : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteClips clips;
    [SerializeField] private SpriteRenderer look, mark;
    [SerializeField] private LineRenderer thread;
    [SerializeField] private EnemyHitbox nose;
    [SerializeField] private Collider2D body;
    [SerializeField] private float height = 19f, speed = 40f, sticks = 1.25f;

    private Matriarch hers;
    private bool stuck, leaves;
    public bool Stuck => stuck;
    public float Lands { get; private set; }

    private void Awake() {
        nose.gameObject.SetActive(false);
        mark.enabled = thread.enabled = body.enabled = false;
    }

    public void Fall(float x, float floor, int side, float warns, Matriarch mother) {
        hers = mother;
        Lands = x;
        StartCoroutine(Falling(new Vector2(x + side * height * 0.25f, floor + height), new Vector2(x, floor + 0.9f), warns));
    }

    private IEnumerator Falling(Vector2 from, Vector2 to, float warns) {
        transform.position = from;
        look.flipX = to.x < from.x;
        clips.Play("dive2");
        mark.enabled = thread.enabled = true;
        mark.transform.SetParent(null);
        mark.transform.position = new Vector3(to.x, to.y - 0.9f, 0f);
        thread.SetPositions(new Vector3[] { from, to + Vector2.down * 0.9f });
        SoundManager.PlayFrom(SoundId.KiteCall, to);
        for (float t = 0f; t < warns; t += Time.deltaTime) {
            thread.enabled = mark.enabled = Mathf.Repeat(t * (4f + t * 7f), 1f) < 0.65f;
            yield return null;
        }
        thread.enabled = mark.enabled = true;
        SoundManager.PlayFrom(SoundId.KiteDive, to);
        nose.gameObject.SetActive(true);
        while (((Vector2)transform.position - to).sqrMagnitude > 0.01f) {
            transform.position = Vector2.MoveTowards(transform.position, to, speed * Time.deltaTime);
            yield return null;
        }
        yield return null;
        nose.gameObject.SetActive(false);
        mark.enabled = false;
        stuck = body.enabled = true;
        for (float t = 0f; t < sticks; t += Time.deltaTime) {
            // It pulls, and cannot get out.
            transform.position = to + new Vector2(Mathf.Round(Mathf.Sin(t * 40f) * 1.2f) / PixelWorld.DotsPerUnit, 0f);
            yield return null;
        }
        stuck = body.enabled = false;
        // Pulled back up on its thread.
        clips.Play("slack");
        for (float t = 0f; t < 1.2f; t += Time.deltaTime) {
            transform.position = Vector2.MoveTowards(transform.position, from, 24f * Time.deltaTime);
            thread.SetPosition(1, transform.position);
            yield return null;
        }
        Destroy(gameObject);
    }

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (!stuck) return false;
        PixelSpark.Show(transform.position, attackerPos.x < transform.position.x, false);
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        if (hers != null) hers.Lost(transform.position);
        Leave();
        return true;
    }

    public bool TakeBurn(int amount, Vector2 attackerPos) => TakeDamage(amount, attackerPos);

    public void Leave() {
        if (leaves) return;
        leaves = true;
        stuck = false;
        StopAllCoroutines();
        body.enabled = thread.enabled = mark.enabled = false;
        nose.gameObject.SetActive(false);
        StartCoroutine(Away());
    }

    private IEnumerator Away() {
        clips.Play("free");
        SoundManager.PlayFrom(SoundId.Gust, transform.position);
        float side = Random.Range(-5f, 5f), phase = Random.value * 6f;
        look.flipX = side < 0f;
        for (float t = 0f; t < 3.4f; t += Time.deltaTime) {
            transform.position += new Vector3(side + Mathf.Sin(t * 5f + phase) * 2f, 2f + t * 7f, 0f) * Time.deltaTime;
            yield return null;
        }
        Destroy(gameObject);
    }

    private void OnDestroy() { if (mark != null) Destroy(mark.gameObject); }
}

using System.Collections;
using UnityEngine;

// The weaver sews the town together, and whoever walks under her is cloth. She hangs still, shivers, and comes down on her thread as far
// as his chest. The place under her is bad, the place beside her is good: then she hangs there with her beak in nothing.
public class WeaverAI : MonoBehaviour, IRespawnReset {
    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private Rigidbody2D body;
    [SerializeField] private EnemyHitbox contact;
    [SerializeField] private SpriteRenderer thread;

    [Header("Watching")]
    [SerializeField] private float width = 2.6f;
    [SerializeField] private float depth = 15f;

    [Header("Stitch")]
    [SerializeField] private float tellTime = 0.8f;
    [SerializeField] private float fallSpeed = 26f;
    [Tooltip("From her feet to the point of her beak")] [SerializeField] private float length = 2.7f;
    [SerializeField] private float hangTime = 1.25f;
    [SerializeField] private float climbSpeed = 7f;
    [SerializeField] private float restTime = 0.7f;
    [Tooltip("How far up her thread is tied")] [SerializeField] private float tied = 12f;

    private Transform player;
    private Vector2 home;
    private bool busy;
    private float ready;

    private void Awake() => home = transform.position;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        busy = false;
        contact.gameObject.SetActive(false);
        transform.position = home;
        ready = Time.time + 0.5f;
        clips.Play("hang");
    }

    private void Update() {
        if (busy || player == null || Time.time < ready) return;
        Vector2 to = (Vector2)player.position - home;
        if (Mathf.Abs(to.x) < width && to.y < -1.5f && to.y > -depth) StartCoroutine(Stitch());
    }

    private IEnumerator Stitch() {
        busy = true;
        clips.Play("tell", tellTime);
        SoundManager.PlayFrom(SoundId.BirdScream, transform.position);
        for (float t = 0f; t < tellTime; t += Time.deltaTime) {
            // The whole thread shivers, and it shivers more the closer it is.
            body.MovePosition(home + new Vector2(Mathf.Round(Mathf.Sin(t * 60f)) * 0.0625f, 0.5f * t / tellTime));
            yield return null;
        }
        // How deep is settled now. He can still step aside or jump over nothing.
        float stop = Mathf.Clamp(player.position.y - 0.3f + length, home.y - depth, home.y - 1f);
        clips.Play("dive");
        contact.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.EnemyDive, transform.position);
        var step = new WaitForFixedUpdate();
        float y = body.position.y;
        while (y > stop) {
            y = Mathf.MoveTowards(y, stop, fallSpeed * Time.fixedDeltaTime);
            body.MovePosition(new Vector2(home.x, y));
            yield return step;
        }
        contact.gameObject.SetActive(false);
        clips.Play("stuck");
        for (float t = 0f; t < hangTime; t += Time.fixedDeltaTime) {
            body.MovePosition(new Vector2(home.x + Mathf.Sin(t * 7f) * 0.5f * (1f - t / hangTime), stop + Mathf.Abs(Mathf.Sin(t * 9f)) * 0.35f * (1f - t / hangTime)));
            yield return step;
        }
        clips.Play("climb");
        while (y < home.y) {
            y = Mathf.MoveTowards(y, home.y, climbSpeed * Time.fixedDeltaTime);
            body.MovePosition(new Vector2(home.x, y));
            yield return step;
        }
        clips.Play("hang");
        ready = Time.time + restTime;
        busy = false;
    }

    private void LateUpdate() {
        thread.transform.position = transform.position;
        thread.size = new Vector2(thread.size.x, Mathf.Max(0.1f, home.y + tied - transform.position.y));
    }
}

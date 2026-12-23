using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The Forge Warden's floor. It can roll, and its plates can glow, every other one at a time.
public class WardenFloor : MonoBehaviour {
    [SerializeField] private float width = 42f;
    [SerializeField] private LayerMask playerLayers;

    [Header("Belt")]
    [SerializeField] private SpriteRenderer belt;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float frameTime = 0.07f;
    // A force and not a speed, so running against it still feels like running.
    [SerializeField] private float push = 110f;

    [Header("Plates")]
    [SerializeField] private SpriteRenderer[] plates;
    [SerializeField] private Light2D[] lights;
    [SerializeField] private int damage = 14;
    [SerializeField] private float brightness = 1.1f;

    private int rolling, hot = -1;
    private float clock;
    private PlayerMovement walker;

    public int Rolling => rolling;

    private void Awake() => Cool();

    public void Roll(int dir) {
        if (dir != rolling && dir != 0) SoundManager.Play(SoundId.WardenFloor);
        rolling = dir;
    }

    // Parity says which half: 0 or 1.
    public void Heat(int parity, float warning, float time) {
        StopAllCoroutines();
        StartCoroutine(Glow(parity, warning, time));
    }

    public void Cool() {
        StopAllCoroutines();
        hot = -1;
        for (int i = 0; i < plates.Length; i++) Show(i, 0f);
    }

    private IEnumerator Glow(int parity, float warning, float time) {
        hot = -1;
        for (float t = 0f; t < warning; t += Time.deltaTime) {
            for (int i = 0; i < plates.Length; i++) Show(i, i % 2 == parity ? 0.2f + Mathf.PingPong(t * 5f, 1f) * 0.25f : 0f);
            yield return null;
        }
        hot = parity;
        for (int i = 0; i < plates.Length; i++) Show(i, i % 2 == parity ? 1f : 0f);
        yield return new WaitForSeconds(time);
        hot = -1;
        for (float t = 1f; t > 0f; t -= Time.deltaTime * 4f) {
            for (int i = 0; i < plates.Length; i++) Show(i, i % 2 == parity ? t : 0f);
            yield return null;
        }
        Cool();
    }

    private void Show(int i, float heat) {
        Color c = plates[i].color;
        c.a = heat;
        plates[i].color = c;
        lights[i].intensity = brightness * heat;
    }

    private void Update() {
        if (rolling == 0) return;
        clock += Time.deltaTime * rolling;
        belt.flipX = rolling < 0;
        belt.sprite = frames[Mathf.FloorToInt(Mathf.Abs(clock) / frameTime) % frames.Length];
    }

    private void FixedUpdate() {
        if (rolling != 0) {
            Collider2D c = Physics2D.OverlapBox((Vector2)transform.position + Vector2.up * 0.3f, new Vector2(width, 0.6f), 0f, playerLayers);
            if (c != null && c.attachedRigidbody != null) {
                if (walker == null) walker = c.attachedRigidbody.GetComponent<PlayerMovement>();
                // A dash is meant to be the way out of everything.
                if (walker != null && walker.LastOnGroundTime > 0f) c.attachedRigidbody.AddForce(Vector2.right * (rolling * push));
            }
        }
        if (hot < 0) return;
        for (int i = hot; i < plates.Length; i += 2) {
            Vector2 at = plates[i].transform.position;
            // A little narrower than it looks: a toe over the edge is forgiven.
            Collider2D c = Physics2D.OverlapBox(at + Vector2.up * 0.25f, new Vector2(plates[i].size.x - 1f, 0.5f), 0f, playerLayers);
            PlayerHealth health = c != null ? c.GetComponentInParent<PlayerHealth>() : null;
            if (health == null || health.CurrentStabilityState == PlayerHealth.StabilityState.Low) continue;
            health.TakeDamage(damage, new Vector2(c.bounds.center.x, at.y - 1f));
        }
    }
}

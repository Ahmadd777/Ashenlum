using System.Collections;
using UnityEngine;

// A patch of bog that bubbles, then answers with thorns. The bubbles are always as wide as the
// thorns, and always come first.
public class MireReed : MonoBehaviour {
    [SerializeField] private SpriteRenderer bubbles;
    [SerializeField] private Sprite[] bubbleFrames;
    [SerializeField] private Transform thorns;
    [SerializeField] private Vector2 hitSize = new Vector2(1.5f, 4.2f);
    [SerializeField] private int damage = 20;
    [SerializeField] private float riseTime = 0.07f;
    [SerializeField] private float holdTime = 0.4f;
    [SerializeField] private float sinkTime = 0.25f;
    [SerializeField] private LayerMask playerLayers;

    private float clock;

    private void Awake() => thorns.localScale = new Vector3(1f, 0f, 1f);

    // Without this call it only bubbles: the boss uses one that way as her trail under the bog.
    public void Begin(float warning) => StartCoroutine(Run(warning));

    private void Update() {
        clock += Time.deltaTime;
        if (bubbleFrames.Length > 0) bubbles.sprite = bubbleFrames[Mathf.FloorToInt(clock / 0.12f) % bubbleFrames.Length];
    }

    private IEnumerator Run(float warning) {
        for (float t = 0f; t < warning; t += Time.deltaTime) {
            // Quickens as it runs out, so the last moment is felt and not counted.
            bubbles.transform.localScale = Vector3.one * (1f + 0.14f * Mathf.Sin(t * Mathf.Lerp(10f, 34f, t / warning)));
            yield return null;
        }

        SoundManager.Play(SoundId.MotherReed);
        for (float t = 0f; t < riseTime + holdTime; t += Time.deltaTime) {
            float k = Mathf.Clamp01(t / riseTime);
            thorns.localScale = new Vector3(1f, k, 1f);

            Vector2 centre = (Vector2)transform.position + Vector2.up * (hitSize.y * k * 0.5f);
            Collider2D hit = Physics2D.OverlapBox(centre, new Vector2(hitSize.x, hitSize.y * k), 0f, playerLayers);
            PlayerHealth player = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
            if (player != null) player.TakeDamage(damage, transform.position);
            yield return null;
        }

        for (float t = 0f; t < sinkTime; t += Time.deltaTime) {
            thorns.localScale = new Vector3(1f, 1f - t / sinkTime, 1f);
            yield return null;
        }
        Destroy(gameObject);
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.red;
        Gizmos.DrawWireCube((Vector2)transform.position + Vector2.up * (hitSize.y * 0.5f), hitSize);
    }
}

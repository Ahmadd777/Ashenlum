using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The Gulper waits in the bog with only its eyes out, then asks where you are going to land.
//   Leap: its throat fills with light, then it jumps to where you were standing. Move, and it lands
//         on nothing and has to gather itself.
//   Lash: up close it gapes, then the tongue covers the ground in front of it. Jump, or get behind.
// Hitting it in the air drops it short, because knockback ends the arc.
public class GulperAI : MonoBehaviour, IRespawnReset {
    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private EnemyState state;
    [SerializeField] private Rigidbody2D body;
    [SerializeField] private Collider2D solid;
    [SerializeField] private EnemyHitbox contact;
    [SerializeField] private EnemyHitbox tongue;
    [SerializeField] private Light2D throat;
    [SerializeField] private LayerMask groundLayers;

    [Header("Waking")]
    [SerializeField] private float wakeRange = 8f;
    [SerializeField] private float wakeHeight = 5f;
    [SerializeField] private float sleepRange = 20f;
    [SerializeField] private float emergeTime = 0.35f;

    // It never leaves this much ground either side of where it was placed.
    [SerializeField] private float roam = 9f;

    [Header("Leap")]
    [SerializeField] private float leapWindup = 0.7f;
    [SerializeField] private float leapTime = 0.75f;
    [SerializeField] private float maxLeap = 11f;
    [SerializeField] private float leapRecovery = 0.85f;
    [SerializeField] private float throatIntensity = 3f;

    [Header("Lash")]
    [SerializeField] private float lashRange = 5f;
    [SerializeField] private float lashWindup = 0.55f;
    [SerializeField] private float lashActive = 0.16f;
    [SerializeField] private float lashRecovery = 0.7f;

    [Header("Between attacks")]
    [SerializeField] private float beat = 0.45f;

    private Transform player;
    private Vector2 home;
    private float tongueX;
    private int lashesInARow;

    private void Awake() {
        home = transform.position;
        tongueX = Mathf.Abs(tongue.transform.localPosition.x);
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        SetTongue(false);
        throat.intensity = 0f;
        lashesInARow = 0;
        StartCoroutine(Live());
    }

    private bool Near(float range, float height) =>
        player != null && Mathf.Abs(player.position.x - transform.position.x) < range
                       && Mathf.Abs(player.position.y - transform.position.y) < height;

    private IEnumerator Live() {
        while (true) {
            // Asleep it cannot hurt you: stepping on something unseen is not a fair hit.
            contact.gameObject.SetActive(false);
            clips.Play("hide");
            while (!Near(wakeRange, wakeHeight)) yield return null;

            Face();
            clips.Play("emerge", emergeTime);
            yield return new WaitForSeconds(emergeTime);
            contact.gameObject.SetActive(true);

            while (Near(sleepRange, 14f)) {
                clips.Play("idle");
                yield return new WaitForSeconds(beat);
                if (state.IsKnocked) { yield return null; continue; }

                Face();
                // Two lashes at most, or standing still in front of it becomes the answer.
                if (Near(lashRange, 2.5f) && lashesInARow < 2) { lashesInARow++; yield return Lash(); }
                else { lashesInARow = 0; yield return Leap(); }
            }
        }
    }

    private IEnumerator Leap() {
        clips.Play("puff", leapWindup);
        for (float t = 0f; t < leapWindup; t += Time.deltaTime) {
            throat.intensity = throatIntensity * t / leapWindup;
            yield return null;
        }

        // Aimed when it jumps, not when it lands: moving during the arc is the whole answer.
        float target = Mathf.Clamp(player.position.x, home.x - roam, home.x + roam);
        float dx = Mathf.Clamp(target - transform.position.x, -maxLeap, maxLeap);
        sprite.flipX = dx < 0f;

        float gravity = -Physics2D.gravity.y * body.gravityScale;
        body.linearVelocity = new Vector2(dx / leapTime, gravity * leapTime * 0.5f);
        throat.intensity = 0f;
        clips.Play("leap", leapTime);
        SoundManager.PlayFrom(SoundId.GulperLeap, transform.position);

        float left = Time.time;
        while (Time.time < left + 0.12f || !Grounded()) {
            if (Time.time > left + 3f) break;
            yield return null;
        }

        body.linearVelocity = Vector2.zero;
        clips.Play("land", 0.3f);
        SoundManager.PlayFrom(SoundId.Land, transform.position);
        if (CameraShakeManager.Instance != null && Near(14f, 10f)) CameraShakeManager.Instance.Shake(0.15f, 0.8f, 2f);
        yield return new WaitForSeconds(leapRecovery);
    }

    private IEnumerator Lash() {
        clips.Play("gape", lashWindup);
        yield return new WaitForSeconds(lashWindup);

        clips.Play("lash", lashActive + 0.18f);
        SetTongue(true);
        SoundManager.PlayFrom(SoundId.GulperSnap, transform.position);
        yield return new WaitForSeconds(lashActive);
        SetTongue(false);

        yield return new WaitForSeconds(0.18f);
        clips.Play("idle");
        yield return new WaitForSeconds(lashRecovery);
    }

    private bool Grounded() {
        if (body.linearVelocity.y > 0.05f) return false;
        Bounds b = solid.bounds;
        return Physics2D.OverlapBox(new Vector2(b.center.x, b.min.y), new Vector2(b.size.x * 0.8f, 0.12f), 0f, groundLayers);
    }

    private void Face() {
        if (player != null) sprite.flipX = player.position.x < transform.position.x;
    }

    private void SetTongue(bool on) {
        Vector3 p = tongue.transform.localPosition;
        p.x = sprite.flipX ? -tongueX : tongueX;
        tongue.transform.localPosition = p;
        tongue.gameObject.SetActive(on);
    }

    private void OnDrawGizmosSelected() {
        Vector2 c = Application.isPlaying ? home : (Vector2)transform.position;
        Gizmos.color = Color.yellow;
        Gizmos.DrawLine(c + Vector2.left * roam, c + Vector2.right * roam);
        Gizmos.color = Color.magenta;
        Gizmos.DrawWireCube(transform.position, new Vector3(wakeRange, wakeHeight, 0f) * 2f);
    }
}

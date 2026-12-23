using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The Bellows Golem holds a corridor with its breath. Walking into the wind goes nowhere, and only a
// dash cuts through it. Whoever waits it out finds it empty, folded up, and twice as easy to hurt.
//   Blow: it fills, pulling a little, then pushes everything in front of it away.
//   Slam: stand under its nose and the hammer comes up. The way out is behind it, not away.
public class BellowsGolemAI : MonoBehaviour, IRespawnReset, IArmoured {
    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Rigidbody2D body;
    [SerializeField] private EnemyHitbox hammer;
    [SerializeField] private Light2D belly;
    [SerializeField] private ParticleSystem wind;
    [SerializeField] private LayerMask groundLayers;

    [Header("Guard")]
    [SerializeField] private float sight = 13f;
    [SerializeField] private float speed = 1.5f;
    [SerializeField] private float roam = 5f;
    [SerializeField] private float beat = 0.6f;

    [Header("Blow")]
    [SerializeField] private float inhaleTime = 0.9f;
    [SerializeField] private float blowTime = 1.6f;
    [SerializeField] private float windReach = 12f;
    [SerializeField] private float windHeight = 4.4f;
    [SerializeField] private float push = 330f;
    [SerializeField] private float pull = 25f;
    [SerializeField] private float emptyTime = 1.7f;
    [SerializeField] private int emptyDamage = 2;

    [Header("Slam")]
    [SerializeField] private float slamRange = 3.6f;
    [SerializeField] private float raiseTime = 0.65f;
    [SerializeField] private float slamTime = 0.14f;
    [SerializeField] private float slamRecovery = 0.8f;

    private Transform player;
    private Rigidbody2D playerBody;
    private PlayerState playerState;
    private Vector2 home;
    private float hammerX;
    private int facing = 1, slams;
    private bool empty;
    private float force;

    private void Awake() {
        home = transform.position;
        hammerX = Mathf.Abs(hammer.transform.localPosition.x);
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) {
            player = p.transform;
            playerBody = p.GetComponentInParent<Rigidbody2D>();
            playerState = p.GetComponentInParent<PlayerState>();
        }
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        empty = false;
        force = 0f;
        slams = 0;
        wind.Stop();
        hammer.gameObject.SetActive(false);
        belly.intensity = 0.8f;
        StartCoroutine(Live());
    }

    public int Soak(int damage, Vector2 attackerPos) => empty ? damage * emptyDamage : damage;

    private bool Near(float range) => player != null && Mathf.Abs(player.position.x - transform.position.x) < range
                                      && Mathf.Abs(player.position.y - transform.position.y - 1.2f) < 4f;

    private IEnumerator Live() {
        while (true) {
            clips.Play("idle");
            Move(0f);
            while (!Near(sight)) yield return new WaitForFixedUpdate();

            Face();
            yield return new WaitForSeconds(beat);

            // One slam, then wind whatever happens, or hugging it would be the whole fight.
            if (Near(slamRange) && slams < 1) { slams++; yield return Slam(); }
            else if (Near(windReach)) { slams = 0; yield return Blow(); }
            else yield return Walk();
        }
    }

    private IEnumerator Walk() {
        Face();
        clips.Play("walk");
        for (float t = 0f; t < 1.2f && !Near(windReach - 2f); t += Time.fixedDeltaTime) {
            bool end = (transform.position.x - home.x) * facing > roam
                       || !Physics2D.Raycast((Vector2)transform.position + new Vector2(1.7f * facing, 0.8f), Vector2.down, 1.5f, groundLayers);
            Move(end ? 0f : speed);
            yield return new WaitForFixedUpdate();
        }
        Move(0f);
    }

    private IEnumerator Blow() {
        Face();
        clips.Play("inhale", inhaleTime);
        force = -pull;
        for (float t = 0f; t < inhaleTime; t += Time.deltaTime) {
            belly.intensity = Mathf.Lerp(0.8f, 4.5f, t / inhaleTime);
            yield return null;
        }

        clips.Play("blow", blowTime);
        wind.Play();
        SoundManager.PlayFrom(SoundId.GolemBreath, transform.position);
        force = push;
        for (float t = 0f; t < blowTime; t += Time.deltaTime) {
            belly.intensity = Mathf.Lerp(4.5f, 0.3f, t / blowTime);
            yield return null;
        }
        force = 0f;
        wind.Stop();

        clips.Play("empty", 0.25f);
        empty = true;
        belly.intensity = 0.1f;
        yield return new WaitForSeconds(emptyTime);
        empty = false;
        belly.intensity = 0.8f;
    }

    private IEnumerator Slam() {
        clips.Play("raise", raiseTime * 0.6f);
        yield return new WaitForSeconds(raiseTime);
        clips.Play("slam", slamTime + slamRecovery);
        hammer.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.GolemSlam, transform.position);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.18f, 1f, 2f);
        yield return new WaitForSeconds(slamTime);
        hammer.gameObject.SetActive(false);
        yield return new WaitForSeconds(slamRecovery);
    }

    private void FixedUpdate() {
        if (force == 0f || playerBody == null) return;
        // A dash is the answer to the wind, so the wind must not touch it.
        if (playerState != null && playerState.IsDashing) return;
        float ahead = (playerBody.position.x - transform.position.x) * facing;
        float up = playerBody.position.y - transform.position.y;
        if (ahead < 0f || ahead > windReach || up < -0.5f || up > windHeight) return;
        // Walls stop wind.
        Vector2 mouth = (Vector2)transform.position + Vector2.up * 1.6f;
        if (Physics2D.Linecast(mouth, playerBody.position, groundLayers)) return;
        // Full strength near the mouth, fading at the end of its reach.
        playerBody.AddForce(Vector2.right * (facing * force * Mathf.Clamp01((windReach - ahead) / 4f)));
    }

    private void Move(float v) => body.linearVelocity = new Vector2(v * facing, body.linearVelocity.y);

    private void Face() {
        if (player == null) return;
        facing = player.position.x < transform.position.x ? -1 : 1;
        sprite.flipX = facing < 0;
        Vector3 p = hammer.transform.localPosition;
        p.x = hammerX * facing;
        hammer.transform.localPosition = p;
        wind.transform.localPosition = new Vector3(1.7f * facing, wind.transform.localPosition.y, 0f);
        wind.transform.localRotation = Quaternion.Euler(0f, 90f * facing, 0f);
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.cyan;
        Gizmos.DrawWireCube(transform.position + Vector3.up * windHeight * 0.5f, new Vector3(windReach * 2f, windHeight, 0f));
    }
}

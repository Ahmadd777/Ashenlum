using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The Furnace Grub is a slow wall with a mouth. Its visor turns every blow from the front, so the
// player who only swings at what is ahead gets nowhere. Two answers: get behind it, or stand your
// ground while it lifts the visor to breathe fire, hit the open mouth, and leave in time.
public class FurnaceGrubAI : MonoBehaviour, IRespawnReset, IArmoured {
    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Rigidbody2D body;
    [SerializeField] private EnemyHitbox flame;
    [SerializeField] private Light2D furnace;
    [SerializeField] private LayerMask groundLayers;

    [Header("Crawl")]
    [SerializeField] private float speed = 1.7f;
    [SerializeField] private float huntSpeed = 2.6f;
    [SerializeField] private float roam = 7f;
    [SerializeField] private float turnTime = 0.55f;
    [SerializeField] private float halfLength = 2.4f;

    [Header("Fire")]
    [SerializeField] private float sight = 10f;
    [SerializeField] private float fireRange = 6f;
    [SerializeField] private float windup = 0.85f;
    [SerializeField] private float fireTime = 0.7f;
    [SerializeField] private float pantTime = 1.1f;
    [SerializeField] private float cooldown = 1f;

    // A blow from this far above its middle lands on its back, where there is no iron.
    [SerializeField] private float overHead = 1.7f;

    private Transform player;
    private Vector2 home;
    private float flameX, furnaceX, nextFire;
    private int facing = 1;
    private bool open;

    private void Awake() {
        home = transform.position;
        flameX = Mathf.Abs(flame.transform.localPosition.x);
        furnaceX = Mathf.Abs(furnace.transform.localPosition.x);
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        open = false;
        flame.gameObject.SetActive(false);
        Face(facing);
        StartCoroutine(Live());
    }

    public int Soak(int damage, Vector2 attackerPos) {
        bool front = (attackerPos.x - transform.position.x) * facing > 0f;
        if (open || !front || attackerPos.y - transform.position.y > overHead) return damage;
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.08f, 0.5f, 3f);
        return 0;
    }

    private bool Sees => player != null && Mathf.Abs(player.position.x - transform.position.x) < sight
                         && Mathf.Abs(player.position.y - transform.position.y - 1f) < 3.5f;

    private IEnumerator Live() {
        clips.Play("walk");
        while (true) {
            bool hunting = Sees && Mathf.Abs(player.position.x - home.x) < roam + fireRange;
            float dx = hunting ? player.position.x - transform.position.x : 0f;

            // It must finish turning before it can do anything about you: that is your time behind it.
            bool wrongWay = hunting ? dx * facing < -0.6f : Blocked() || (transform.position.x - home.x) * facing > roam;
            if (wrongWay) { yield return Turn(); continue; }

            if (hunting && dx * facing < fireRange && Time.time >= nextFire) { yield return Fire(); continue; }

            bool stop = Blocked() || (hunting && (dx * facing < halfLength + 0.8f || (transform.position.x - home.x) * facing > roam));
            Move(stop ? 0f : hunting ? huntSpeed : speed);
            furnace.intensity = 1.1f + Mathf.Sin(Time.time * 5f) * 0.25f;
            yield return new WaitForFixedUpdate();
        }
    }

    private IEnumerator Turn() {
        SoundManager.PlayFrom(SoundId.GrubRoll, transform.position);
        Move(0f);
        clips.Play("turn", turnTime * 0.5f);
        yield return new WaitForSeconds(turnTime * 0.5f);
        Face(-facing);
        clips.Play("turn", turnTime * 0.5f, true);
        yield return new WaitForSeconds(turnTime * 0.5f);
        clips.Play("walk");
    }

    private IEnumerator Fire() {
        Move(0f);
        clips.Play("open", windup);
        open = true;
        for (float t = 0f; t < windup; t += Time.deltaTime) {
            furnace.intensity = Mathf.Lerp(1.1f, 5f, t / windup);
            yield return null;
        }

        clips.Play("fire");
        flame.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.GrubFire, transform.position);
        yield return new WaitForSeconds(fireTime);
        flame.gameObject.SetActive(false);

        // Burnt out: dark, open, and in no state to argue.
        clips.Play("pant");
        furnace.intensity = 0.2f;
        yield return new WaitForSeconds(pantTime);
        open = false;
        nextFire = Time.time + cooldown;
        clips.Play("walk");
    }

    private void Move(float v) => body.linearVelocity = new Vector2(v * facing, body.linearVelocity.y);

    private bool Blocked() {
        Vector2 nose = (Vector2)transform.position + new Vector2(halfLength * facing, 0.9f);
        return Physics2D.Raycast(nose, Vector2.right * facing, 0.5f, groundLayers)
               || !Physics2D.Raycast(nose, Vector2.down, 1.6f, groundLayers);
    }

    private void Face(int way) {
        facing = way;
        sprite.flipX = way < 0;
        Place(flame.transform, flameX * way);
        Place(furnace.transform, -furnaceX * way);
    }

    private static void Place(Transform t, float x) {
        Vector3 p = t.localPosition;
        p.x = x;
        t.localPosition = p;
    }

    private void OnDrawGizmosSelected() {
        Vector2 c = Application.isPlaying ? home : (Vector2)transform.position;
        Gizmos.color = Color.yellow;
        Gizmos.DrawLine(c + Vector2.left * roam, c + Vector2.right * roam);
    }
}

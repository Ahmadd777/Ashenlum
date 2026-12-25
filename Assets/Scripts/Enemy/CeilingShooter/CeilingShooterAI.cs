using System.Collections;
using UnityEngine;

// Hangs from the ceiling and fires the slow-then-fast shot at the player. One hit kills it.
public class CeilingShooterAI : MonoBehaviour, IRespawnReset {
    [Header("Shot")]
    [SerializeField] private CeilingShot projectilePrefab;
    [SerializeField] private Transform muzzle;
    [SerializeField] private float shotSpeed = 7f;
    [SerializeField] private int shotDamage = 15;

    // The Harpy's eye glow, held for the windup.
    [Header("Telegraph")]
    [SerializeField] private GameObject telegraphPrefab;
    [SerializeField] private Transform telegraphPoint;

    // Random tilt either way from the point's own angle, so no two flashes match.
    [SerializeField] private float telegraphTilt = 20f;

    [Header("Rhythm")]
    [SerializeField] private float range = 12f;
    [SerializeField] private float windup = 0.5f;
    [SerializeField] private float cooldown = 2.5f;

    // Walls between it and the player block its sight.
    [SerializeField] private LayerMask groundLayers;

    private Transform player;
    private SpriteClips clips;
    private Coroutine loop;
    private GameObject telegraph;

    private void Awake() {
        clips = GetComponent<SpriteClips>();
    }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;

        ResetForRespawn();
    }

    public void ResetForRespawn() {
        if (loop != null) StopCoroutine(loop);
        if (telegraph != null) Destroy(telegraph);

        if (clips != null) clips.Play("idle");
        loop = StartCoroutine(Shoot());
    }

    private void OnDisable() => loop = null;

    private IEnumerator Shoot() {
        while (true) {
            while (!CanSee()) yield return null;

            if (clips != null) clips.Play("shoot");
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            telegraph = Instantiate(telegraphPrefab, telegraphPoint);
            telegraph.transform.localRotation = Quaternion.Euler(0f, 0f, Random.Range(-telegraphTilt, telegraphTilt));
            yield return new WaitForSeconds(windup);

            // The eye usually times itself out first.
            if (telegraph != null) Destroy(telegraph);

            CeilingShot shot = Instantiate(projectilePrefab, muzzle.position, Quaternion.identity);
            SoundManager.PlayFrom(SoundId.EnemyShot, transform.position);
            shot.Launch(player, shotSpeed, shotDamage);
            if (clips != null) clips.Play("idle");

            yield return new WaitForSeconds(cooldown);
        }
    }

    private bool CanSee() {
        if (player == null) return false;
        if (Vector2.Distance(muzzle.position, player.position) > range) return false;

        return !Physics2D.Linecast(muzzle.position, player.position, groundLayers);
    }

    private void OnDrawGizmosSelected() {
        Gizmos.color = Color.yellow;
        Gizmos.DrawWireSphere(muzzle != null ? muzzle.position : transform.position, range);
    }
}

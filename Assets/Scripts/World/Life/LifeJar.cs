using UnityEngine;

// A clay jar. One hit, a few lumens, and it stands again after a rest, like the enemies.
[RequireComponent(typeof(SpriteRenderer))]
public class LifeJar : MonoBehaviour, IDamageable {
    [SerializeField] private Sprite shard;
    [SerializeField] private LumenDropper lumens;

    private bool broken;

    private void Start() {
        var id = GetComponent<PersistentObject>();
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        if (id != null && run != null && run.temporaryRemoved.Contains(id.Id)) Destroy(gameObject);
    }

    // Never says it was killed: that is the sound and the reward of an enemy.
    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (broken) return false;
        broken = true;

        var id = GetComponent<PersistentObject>();
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        if (id != null && run != null) run.temporaryRemoved.Add(id.Id);

        var sprite = GetComponent<SpriteRenderer>();
        LifeScrap.Burst(sprite, sprite.bounds.center, 6, 1f, shard);
        SoundManager.PlayFrom(SoundId.Break, transform.position);
        if (lumens != null) lumens.Drop();
        Destroy(gameObject);
        return false;
    }
}

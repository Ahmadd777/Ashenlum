using UnityEngine;

// Where the cord of a kite ends.
public class KitePeg : MonoBehaviour, IDamageable {
    [SerializeField] private KiteAI kite;
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite shut, open;

    public void Show(bool tied) => picture.sprite = tied ? shut : open;

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (!kite.Release()) return false;
        PixelSpark.Show(transform.position + Vector3.up * 0.4f, attackerPos.x < transform.position.x, false);
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        return true;
    }

    public bool TakeBurn(int amount, Vector2 attackerPos) => TakeDamage(amount, attackerPos);
}

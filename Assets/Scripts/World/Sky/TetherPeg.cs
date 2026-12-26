using UnityEngine;

// The peg a chain hangs on. A blow opens it.
public class TetherPeg : MonoBehaviour, IDamageable {
    [SerializeField] private TiedStone stone;
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite shut, open;

    public void Show(bool tied) => picture.sprite = tied ? shut : open;

    public bool TakeDamage(int amount, Vector2 attackerPos) {
        if (!stone.Cut()) return false;
        PixelSpark.Show(transform.position + Vector3.up * 0.5f, attackerPos.x < transform.position.x, false);
        return true;
    }

    public bool TakeBurn(int amount, Vector2 attackerPos) => TakeDamage(amount, attackerPos);
}

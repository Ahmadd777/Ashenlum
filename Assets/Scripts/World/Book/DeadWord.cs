using UnityEngine;

// The one word in this book he may not let stand. A blow knocks the last letter off it.
public class DeadWord : MonoBehaviour, IDamageable {
    [SerializeField] private BoxCollider2D box;

    public System.Action Struck;

    public void Lie(Vector2 at, Vector2 size) {
        transform.position = at;
        box.size = size;
        gameObject.SetActive(true);
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        SoundManager.PlayFrom(SoundId.Break, transform.position);
        Struck?.Invoke();
        return true;
    }
}

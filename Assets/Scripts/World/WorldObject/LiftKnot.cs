using UnityEngine;

// The rope of a BasketLift is tied here. Cut it and the jar on the other end falls into the empty basket: he goes up.
public class LiftKnot : MonoBehaviour, IDamageable {
    [SerializeField] private BasketLift lift;
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite tied;
    [SerializeField] private Sprite loose;

    private const float SwingTime = 0.5f, SwingWidth = 14f;
    private float swing;

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        swing = SwingTime;
        if (!lift.Cut()) return false;
        picture.sprite = loose;
        SoundManager.PlayFrom(SoundId.WeaponPull, transform.position);
        return true;
    }

    // The jar hangs again.
    public void Tie() => picture.sprite = tied;

    private void Update() {
        if (swing <= 0f) return;
        swing = Mathf.Max(0f, swing - Time.deltaTime);
        float share = swing / SwingTime;
        transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Sin(share * 12f) * SwingWidth * share);
    }
}

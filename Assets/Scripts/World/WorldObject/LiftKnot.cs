using UnityEngine;

// The rope of a BasketLift is tied here. Cut it and the jar on the other end falls into the empty basket: he goes up.
public class LiftKnot : MonoBehaviour, IDamageable {
    [SerializeField] private BasketLift lift;
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite tied;
    [SerializeField] private Sprite loose;

    [Header("The rope from it down to the net: it stays there")]
    [SerializeField] private SpriteRenderer hold;
    [SerializeField] private Sprite tight;
    [SerializeField] private Sprite slack;

    private const float SwingTime = 0.5f, SwingWidth = 14f;
    private float swing;

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        swing = SwingTime;
        if (!lift.Cut()) return false;
        Show(true);
        SoundManager.PlayFrom(SoundId.WeaponPull, transform.position);
        return true;
    }

    // He stands beside it and does not see it.
    public void Nudge() => swing = SwingTime;

    // The jar hangs again.
    public void Tie() => Show(false);

    private void Show(bool cut) {
        picture.sprite = cut ? loose : tied;
        if (hold != null) hold.sprite = cut ? slack : tight;
    }

    private void Update() {
        if (swing <= 0f) return;
        swing = Mathf.Max(0f, swing - Time.deltaTime);
        float share = swing / SwingTime;
        transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(share * 12f) * SwingWidth * share);
    }
}

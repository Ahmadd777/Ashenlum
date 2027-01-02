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

    [Header("While he stands in the basket: in, then after each pull one more thread is gone, and the last two shiver")]
    [SerializeField] private Sprite[] strains;
    [SerializeField] private Sprite[] shakes;
    [SerializeField] private Sprite[] fibres;
    [Tooltip("The key he strikes with. Never again once he has cut it")] [SerializeField] private InteractPrompt sign;
    [SerializeField] private float signAfter = 2f;

    private const string Known = "lift_cut";
    private const float Shakes = 0.6f;
    private static readonly Vector2[] From = { new(0.062f, -0.875f), new(1.25f, -1.062f), new(0.562f, -1f) };
    private static readonly Vector2[] Speed = { new(-2.12f, 3.75f), new(-1.25f, 5.31f), new(-3f, 1.88f), new(2.5f, 3.88f), new(-2.25f, 3.12f), new(1.38f, 5f), new(-2.75f, 3.62f), new(2.25f, 4.62f), new(-0.88f, 5.94f) };
    private float pulled = -9f;
    private int pulls;
    private bool asks, isCut;
    private PlayerInput input;

    private const float SwingTime = 0.5f, SwingWidth = 14f;
    private float swing;

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        swing = SwingTime;
        if (!lift.Cut()) return false;
        Show(true);
        if (GameManager.Instance != null) GameManager.Instance.RegisterEvent(Known);
        SoundManager.PlayFrom(SoundId.WeaponPull, transform.position);
        return true;
    }

    // He stands beside it and does not see it.
    public void Nudge() => swing = SwingTime;

    // The basket pulls: threads fly off.
    public void Pull() {
        pulled = Time.time;
        int kind = pulls++ % 3;
        for (int i = 0; i < 3 && fibres.Length == 3; i++) {
            var bit = new GameObject("Fibre").AddComponent<SpriteRenderer>();
            bit.sprite = fibres[i];
            bit.sharedMaterial = picture.sharedMaterial;
            bit.sortingOrder = 5;
            bit.transform.position = transform.position + (Vector3)From[i] - new Vector3(0.75f, 0f, 0f);
            var rb = bit.gameObject.AddComponent<Rigidbody2D>();
            rb.gravityScale = 16.25f / Mathf.Abs(Physics2D.gravity.y);
            rb.linearVelocity = Speed[kind * 3 + i];
            Destroy(bit.gameObject, 0.55f);
        }
    }

    // stood: how long he has been in the basket, 0 when he is not.
    public void Hold(float stood) {
        if (isCut || strains.Length < 5) return;
        bool shakesNow = stood > 0f && Time.time < pulled + Shakes;
        int n = stood <= 0f ? -1 : stood < 0.5f ? 0 : stood < 2f ? 1 : stood < 3.5f ? 2 : (int)(Time.time / (shakesNow ? 0.05f : 0.15f)) % 2 + 3;
        picture.sprite = n < 0 ? tied : strains[n];
        if (hold != null) hold.sprite = shakesNow ? shakes[(int)(Time.time / 0.05f) % 2] : tight;
        if (stood <= 0f) asks = false;
        else if (stood >= signAfter) asks = true;
        if (stood <= 0f) return;
        if (input == null) input = FindFirstObjectByType<PlayerInput>();
    }

    // The jar hangs again.
    public void Tie() => Show(false);

    private void Show(bool cut) {
        isCut = cut;
        if (cut) asks = false;
        picture.sprite = cut ? loose : tied;
        if (hold != null) hold.sprite = cut ? slack : tight;
    }

    private void Update() {
        // Two players in three pressed E here before anything else. It answers with the right key and does nothing more.
        if (!isCut && input != null && input.InteractPressed && lift.Waits) asks = true;
        if (sign != null) {
            if (asks && !UIState.Busy && GameManager.Instance != null && !GameManager.Instance.HasSeenEvent(Known)) sign.Show("");
            else sign.Hide();
        }
        if (swing <= 0f) return;
        swing = Mathf.Max(0f, swing - Time.deltaTime);
        float share = swing / SwingTime;
        transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(share * 12f) * SwingWidth * share);
    }
}

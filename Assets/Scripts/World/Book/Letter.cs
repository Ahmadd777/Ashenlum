using UnityEngine;

// One of the four. It has no will of its own: LettersAI moves it. One blow, and it is a stain.
public class Letter : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private EnemyHitbox bite;
    [SerializeField] private Collider2D body;
    [SerializeField] private LumenDropper lumens;

    public bool Alive { get; private set; } = true;
    public SpriteRenderer Look => sprite;
    // In units from the ground he stands on.
    [System.NonSerialized] public float x, up, clock;
    [System.NonSerialized] public char sign;
    private float gone;

    public void Rise(char c) {
        Alive = true;
        sign = c;
        up = gone = 0f;
        sprite.enabled = body.enabled = true;
        sprite.color = Color.white;
        Bites(false);
    }

    public void Gone() {
        Alive = false;
        sprite.enabled = body.enabled = false;
        Bites(false);
    }

    public void Bites(bool on) => bite.gameObject.SetActive(on && Alive);

    // Under the line it cannot be hit.
    public void Under(bool on) { if (Alive) sprite.enabled = body.enabled = !on; }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (!Alive) return false;
        Alive = false;
        Bites(false);
        body.enabled = false;
        sprite.enabled = true;
        gone = 0.6f;
        SoundManager.PlayFrom(SoundId.Kill, transform.position);
        lumens.Drop();
        return true;
    }

    private void Update() {
        if (Alive || gone <= 0f) return;
        gone -= Time.deltaTime;
        up = Mathf.Max(0f, up - 14f * Time.deltaTime);
        sprite.color = new Color(1f, 1f, 1f, Mathf.Clamp01(gone / 0.4f));
        if (gone <= 0f) sprite.enabled = false;
    }
}

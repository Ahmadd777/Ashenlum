using UnityEngine;

// The Mire's bog. It does not strike, it drinks: a gulp of health at a time while you stand in it,
// and low health is power. Wading in is a choice, so it never takes the last point by itself.
// Every gulp is seen and heard: a leak nobody notices reads as a bog that does nothing.
[RequireComponent(typeof(Collider2D))]
public class PoisonWater : MonoBehaviour {
    [SerializeField] private int gulp = 5;
    [SerializeField] private float gulpEvery = 0.6f;
    // Long enough to jump straight out of a pool you only brushed.
    [SerializeField] private float firstGulpAfter = 0.2f;
    [SerializeField] private Color color = new Color(0.72f, 0.96f, 0.35f);
    [SerializeField] private string firstTimeMessage = "The bog drinks your light";

    // Shared by every pool: the lesson is about the bog, not about one of them.
    private const string SeenEvent = "poison_water";
    // Shared too, so stepping from pool to pool or hopping in one does not reset the count.
    private static float lastTouch = -10f, nextGulp;

    private Collider2D area;

    private void Awake() => area = GetComponent<Collider2D>();

    // Asked every step instead of remembered from the way in: a missed exit or entry left pools dead.
    private void OnTriggerStay2D(Collider2D other) {
        if (!other.CompareTag("Player")) return;
        // The clock starts again with the scene; the statics do not.
        if (Time.time - lastTouch > 0.5f || Time.time < lastTouch || nextGulp > Time.time + gulpEvery) nextGulp = Time.time + firstGulpAfter;
        lastTouch = Time.time;
        if (Time.time < nextGulp) return;
        nextGulp = Time.time + gulpEvery;

        PlayerHealth player = other.GetComponentInParent<PlayerHealth>();
        if (player == null) return;
        player.Drain(gulp);
        Show(other.bounds);

        if (GameManager.Instance == null || GameManager.Instance.HasSeenEvent(SeenEvent)) return;
        GameManager.Instance.RegisterEvent(SeenEvent);
        Toast.Show(firstTimeMessage, 3f, color);
    }

    private void Show(Bounds body) {
        SoundManager.Play(SoundId.HitTaken);
        float top = area.bounds.max.y + 0.4f;
        LightFlash.Ring(body.center, 1.3f, 0.22f, color);
        for (int i = -1; i <= 1; i++) {
            var from = new Vector2(body.center.x + i * 0.6f, top);
            LightFlash.Streak(from, from + new Vector2(i * 0.7f, 1.5f - Mathf.Abs(i) * 0.5f), 0.16f, color);
        }
    }
}

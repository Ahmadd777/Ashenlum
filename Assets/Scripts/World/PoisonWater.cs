using UnityEngine;

// The Mire's bog. It does not strike, it drinks: health runs out slowly while you stand in it, and
// low health is power. Wading in is a choice, so it never takes the last point by itself.
[RequireComponent(typeof(Collider2D))]
public class PoisonWater : MonoBehaviour {
    [SerializeField] private float healthPerSecond = 1f;
    [SerializeField] private string firstTimeMessage = "The bog drinks your light";

    // Shared by every pool: the lesson is about the bog, not about one of them.
    private const string SeenEvent = "poison_water";

    private PlayerHealth player;
    private float owed;

    private void OnTriggerEnter2D(Collider2D other) {
        if (!other.CompareTag("Player")) return;
        player = other.GetComponentInParent<PlayerHealth>();
        owed = 0f;

        if (GameManager.Instance == null || GameManager.Instance.HasSeenEvent(SeenEvent)) return;
        GameManager.Instance.RegisterEvent(SeenEvent);
        Toast.Show(firstTimeMessage, 3f, new Color(0.85f, 0.96f, 0.42f));
    }

    private void OnTriggerExit2D(Collider2D other) {
        if (other.CompareTag("Player")) player = null;
    }

    private void Update() {
        if (player == null) return;

        owed += healthPerSecond * Time.deltaTime;
        if (owed < 1f) return;

        int whole = Mathf.FloorToInt(owed);
        owed -= whole;
        player.Drain(whole);
    }
}

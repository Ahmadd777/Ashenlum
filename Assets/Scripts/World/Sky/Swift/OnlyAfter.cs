using UnityEngine;

// A way that is only there once a boss is beaten. In the middle of the fight nobody may fall out through it.
public class OnlyAfter : MonoBehaviour {
    [SerializeField] private string bossId;
    [SerializeField] private Collider2D way;
    [SerializeField] private SpriteRenderer picture;
    private float look;

    private void Awake() => Show(false);

    private void Update() {
        if ((look -= Time.deltaTime) > 0f) return;
        look = 0.4f;
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        Show(run != null && run.defeatedBosses.Contains(bossId));
    }

    private void Show(bool on) {
        if (way != null) way.enabled = on;
        if (picture != null) picture.enabled = on;
    }
}

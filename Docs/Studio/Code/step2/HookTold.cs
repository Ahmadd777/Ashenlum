using UnityEngine;

// The bird behind the roots is the same one he met at the start, and this time it falls in one opening. Then, and only then, it is said why.
public class HookTold : MonoBehaviour {
    [SerializeField] private EnemyState bird;
    [SerializeField] private string eventId = "hook_seen";
    [SerializeField] private string line = "Less life. Harder blows.";
    [SerializeField] private float wait = 1f, stays = 4f, height = 5f;
    [Tooltip("Who is right of this has left it behind")] [SerializeField] private float past = 175f;

    private Transform hero;
    private bool seen;
    private float since;

    private void Update() {
        if (GameManager.Instance == null || GameManager.Instance.activeRun == null || GameManager.Instance.HasSeenEvent(eventId)) return;
        if (hero == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            hero = p.transform;
        }
        if (bird != null && !bird.IsDead) seen = true;
        // A fallen bird may be taken out of the scene, so a missing one counts once it has been seen alive.
        bool fell = seen && (bird == null || bird.IsDead || !bird.gameObject.activeInHierarchy);
        if (fell) {
            since += Time.deltaTime;
            if (since < wait) return;
            Lessons.Say(line, (Vector2)hero.position + Vector2.up * height, stays);
            GameManager.Instance.RegisterEvent(eventId);
        } else if (hero.position.x > past && hero.position.y < 10f) GameManager.Instance.RegisterEvent(eventId);
    }
}

using UnityEngine;

// The room around the Mire Mother: walking in closes it, beating her opens it and pays.
// BossEncounter does the same job for the Secretary Bird, but is wired to his own classes.
[RequireComponent(typeof(Collider2D))]
public class MireEncounter : MonoBehaviour {
    [SerializeField] private string bossId = "MireMother";
    [SerializeField] private MireMother boss;
    [SerializeField] private GameObject[] gates;
    [SerializeField] private ActiveAbility reward;

    private bool started;

    private GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;

    private void Awake() {
        SetGates(false);
        if (boss != null) boss.OnDied += Won;
    }

    private void Start() {
        if (Run == null || !Run.defeatedBosses.Contains(bossId)) return;
        started = true;
        if (boss != null) Destroy(boss.gameObject);
    }

    private void OnDestroy() {
        if (boss != null) boss.OnDied -= Won;
    }

    private void OnTriggerEnter2D(Collider2D other) {
        if (started || boss == null || !other.CompareTag("Player")) return;
        started = true;
        SetGates(true);
        SoundManager.Play(SoundId.GateShut);
        MusicDirector.Fight("BossMother");
        boss.Begin();
    }

    private void Won() {
        MusicDirector.FightOver();
        SetGates(false);
        if (Run != null) Run.defeatedBosses.Add(bossId);
        if (GameManager.Instance == null) return;

        GameManager.Instance.GrantAbility(reward);
        // A boss kill is the worst thing to lose to a crash.
        GameManager.Instance.SaveNow();
    }

    private void SetGates(bool closed) {
        foreach (GameObject g in gates)
            if (g != null) g.SetActive(closed);
    }
}

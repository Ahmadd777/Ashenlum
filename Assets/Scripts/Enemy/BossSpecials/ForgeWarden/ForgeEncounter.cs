using UnityEngine;

// The room around the Forge Warden: walking in closes it, beating him opens it and pays.
[RequireComponent(typeof(Collider2D))]
public class ForgeEncounter : MonoBehaviour {
    [SerializeField] private string bossId = "ForgeWarden";
    [SerializeField] private ForgeWarden boss;
    [SerializeField] private GameObject[] gates;
    [SerializeField] private AbilityType reward = AbilityType.WallJump;

    private bool started;

    private GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;

    private void Awake() {
        SetGates(false);
        // The way on is behind him, so it stays shut until he is beaten.
        if (gates.Length > 1) gates[1].SetActive(true);
        if (boss != null) boss.OnDied += Won;
    }

    private void Start() {
        if (Run == null || !Run.defeatedBosses.Contains(bossId)) return;
        started = true;
        SetGates(false);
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
        MusicDirector.Fight("BossWarden");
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

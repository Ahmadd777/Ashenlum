using UnityEngine;

// A boss's room: walking in closes it, winning opens it and pays. The gifts are ability cards or
// shop goods; one he already has is skipped, so a gift is never a repeat.
[RequireComponent(typeof(Collider2D))]
public class RegionEncounter : MonoBehaviour {
    [SerializeField] private string bossId;
    [SerializeField] private RegionBoss boss;
    [SerializeField] private GameObject[] gates;
    [SerializeField] private string music;
    [SerializeField] private Object[] gifts;
    [Tooltip("The whole place fits into one picture: the camera stands still at this point while they fight")]
    [SerializeField] private bool stillPicture;
    [SerializeField] private Vector2 middle;

    private bool started;

    private GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;

    private void Awake() {
        SetGates(false);
        // The way on is behind the boss, so it stays shut until the fight is won.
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
        if (stillPicture) PixelFrame.LetGo();
        if (boss != null) boss.OnDied -= Won;
    }

    private void OnTriggerEnter2D(Collider2D other) {
        if (started || boss == null || !other.CompareTag("Player")) return;
        started = true;
        SetGates(true);
        if (stillPicture) PixelFrame.HoldStill(middle);
        SoundManager.Play(SoundId.GateShut);
        MusicDirector.Fight(music);
        boss.Begin();
    }

    private void Won() {
        MusicDirector.FightOver();
        if (stillPicture) PixelFrame.LetGo();
        SetGates(false);
        if (Run == null) return;
        Run.defeatedBosses.Add(bossId);
        foreach (Object gift in gifts) {
            if (gift is CoreAbilityInfo info) GameManager.Instance.GrantAbility(info.ability);
            else if (gift is ShopGood good && !good.SoldOut(Run)) good.Purchase(Run);
        }
        // A boss kill is the worst thing to lose to a crash.
        GameManager.Instance.SaveNow();
    }

    private void SetGates(bool closed) {
        foreach (GameObject g in gates) if (g != null) g.SetActive(closed);
    }
}

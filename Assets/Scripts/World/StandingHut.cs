using System.Collections;
using UnityEngine;

// The witch's hut sits on the road to the Mire Mother. Every great lamp lights one of its windows;
// when all of them burn and the player is there to see it, it stands up and the road is open.
[RequireComponent(typeof(Rigidbody2D))]
public class StandingHut : MonoBehaviour {
    [SerializeField] private string[] lampIds;
    [SerializeField] private string standEvent = "mire_hut_up";
    // An old save that already beat her must never find the road shut.
    [SerializeField] private string alsoStandsAfter = "MireMother";

    [SerializeField] private float rise = 6f;
    [SerializeField] private float riseTime = 3f;
    [SerializeField] private float shakeTime = 0.7f;
    [SerializeField] private float wakeDistance = 24f;

    [SerializeField] private Transform body;
    [SerializeField] private GameObject[] windows;
    // Behind its door, and only once the door is off the ground.
    [SerializeField] private GameObject inside;
    [SerializeField] private string standMessage = "The house gets up";

    private Rigidbody2D rb;
    private Transform player;
    private Vector2 down;
    private bool standing;

    private void Awake() {
        rb = GetComponent<Rigidbody2D>();
        down = transform.position;
    }

    private void OnEnable() => HungryLamp.Fed += OnFed;
    private void OnDisable() => HungryLamp.Fed -= OnFed;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;

        GameManager gm = GameManager.Instance;
        standing = gm != null && (gm.HasSeenEvent(standEvent) || (gm.activeRun != null && gm.activeRun.defeatedBosses.Contains(alsoStandsAfter)));
        if (standing) {
            transform.position = down + Vector2.up * rise;
            rb.position = transform.position;
        }
        if (inside != null) inside.SetActive(standing);
        ShowWindows();
    }

    private void OnFed(string _) => ShowWindows();

    private int LampsLit() {
        int n = 0;
        foreach (string id in lampIds) if (HungryLamp.IsLit(id)) n++;
        return n;
    }

    private void ShowWindows() {
        int lit = standing ? windows.Length : LampsLit();
        for (int i = 0; i < windows.Length; i++) windows[i].SetActive(i < lit);
    }

    private void Update() {
        if (standing || player == null || UIState.Busy) return;
        if (Vector2.Distance(player.position, down) > wakeDistance || LampsLit() < lampIds.Length) return;

        standing = true;
        // Saved first: closing the game halfway up must not cost anybody the road.
        GameManager.Instance.RegisterEvent(standEvent);
        ShowWindows();
        StartCoroutine(Stand());
    }

    private IEnumerator Stand() {
        Toast.Show(standMessage, 3f, new Color(0.85f, 0.96f, 0.42f));
        SoundManager.Play(SoundId.Rest);

        Vector3 rest = body.localPosition;
        for (float t = 0f; t < shakeTime; t += Time.deltaTime) {
            body.localPosition = rest + (Vector3)(Random.insideUnitCircle * 0.12f);
            yield return null;
        }
        body.localPosition = rest;

        // Moved by physics, so whoever is on the porch goes up with it.
        var step = new WaitForFixedUpdate();
        for (float t = 0f; t < riseTime; t += Time.fixedDeltaTime) {
            rb.MovePosition(down + Vector2.up * (rise * Mathf.SmoothStep(0f, 1f, t / riseTime)));
            yield return step;
        }
        rb.MovePosition(down + Vector2.up * rise);
        SoundManager.Play(SoundId.BossSlam);
        if (inside != null) inside.SetActive(true);
    }
}

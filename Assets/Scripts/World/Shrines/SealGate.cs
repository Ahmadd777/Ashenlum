using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The way to the King. Every boss of the five regions holds a seal, and each lights one eye of the
// door. It counts what has been beaten, so it needs nothing of its own in the save but "opened".
public class SealGate : MonoBehaviour {
    private const string OpenedEvent = "seal_gate_open";
    public static readonly string[] Holders = { "MireMother", "ForgeWarden", "HarpyMatriarch", "HollowLibrarian", "MirrorKnight" };

    [SerializeField] private SpriteRenderer door;
    [Tooltip("The picture is cut off at the ground as it sinks, for ground that would not hide it")] [SerializeField] private bool cutAtGround;
    [SerializeField] private Collider2D blocker;
    [SerializeField] private SpriteRenderer[] seals;
    [SerializeField] private Light2D glow;
    [SerializeField] private float opensAt = 9f;
    [SerializeField] private float sinkTime = 3.4f;

    private Transform player;
    private bool busy;

    public static int Count(GameRunProfile run) {
        int n = 0;
        foreach (string id in Holders) if (run.defeatedBosses.Contains(id)) n++;
        return n;
    }

    private void Start() {
        GameManager game = GameManager.Instance;
        if (game == null) return;
        // A save that has already met the King does not get a door shut in its face.
        if (game.HasSeenEvent(OpenedEvent) || game.activeRun.defeatedBosses.Contains("KingOfLum")) { Destroy(gameObject); return; }
        for (int i = 0; i < seals.Length; i++) seals[i].enabled = game.activeRun.defeatedBosses.Contains(Holders[i]);
        glow.intensity = 0.25f * Count(game.activeRun);
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
    }

    private void Update() {
        if (busy || player == null || Vector2.Distance(player.position, transform.position) > opensAt) return;
        busy = true;
        int n = Count(GameManager.Instance.activeRun);
        if (n >= Holders.Length) StartCoroutine(Open());
        else {
            Toast.Show(n == 0 ? "Five seals. All of them dark." : $"{n} of 5 seals burn", 3.5f, new Color(1f, 0.72f, 0.4f));
            StartCoroutine(Again());
        }
    }

    // It speaks again only after he has gone and come back.
    private IEnumerator Again() {
        while (player != null && Vector2.Distance(player.position, transform.position) < opensAt + 5f) yield return new WaitForSeconds(0.3f);
        busy = false;
    }

    private IEnumerator Open() {
        foreach (SpriteRenderer s in seals) {
            LightFlash.Ring(s.transform.position, 1.6f, 0.3f, new Color(1f, 0.72f, 0.4f));
            SoundManager.PlayFrom(SoundId.SealLit, s.transform.position);
            glow.intensity += 0.6f;
            yield return new WaitForSeconds(0.45f);
        }
        SoundManager.Play(SoundId.SealOpen);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(sinkTime, 1.8f, 2f);
        Vector3 from = transform.position;
        float tall = door.bounds.size.y + 1f, last = 0f;
        Sprite all = door.sprite;
        float whole = all.rect.height / all.pixelsPerUnit;
        for (float t = 0f; t < sinkTime; t += Time.deltaTime) {
            float k = t / sinkTime;
            // Cut off at the ground, where there is nothing under it to hide it.
            if (cutAtGround) {
                float gone = Mathf.Min(all.rect.height - 1f, Mathf.Round(all.rect.height * k * k));
                Rect r = all.rect;
                if (door.sprite != all) Destroy(door.sprite);
                door.sprite = Sprite.Create(all.texture, new Rect(r.x, r.y + gone, r.width, r.height - gone), new Vector2(0.5f, 1f), all.pixelsPerUnit, 0, SpriteMeshType.FullRect);
                door.transform.localPosition = new Vector3(door.transform.localPosition.x, whole - gone / all.pixelsPerUnit, 0f);
                foreach (SpriteRenderer s in seals) {
                    s.transform.localPosition += Vector3.down * (whole * (k * k - last * last));
                    if (s.transform.localPosition.y < 0.4f) s.enabled = false;
                }
                last = k;
            } else transform.position = from + Vector3.down * tall * k * k;
            yield return null;
        }
        GameManager.Instance.RegisterEvent(OpenedEvent);
        GameManager.Instance.SaveNow();
        Destroy(gameObject);
    }
}

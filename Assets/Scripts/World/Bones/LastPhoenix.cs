using System.Collections;
using UnityEngine;

// The Last Phoenix. He does not fight it: he puts out its four joints, so that it does not burn up with him on its back.
// This leads the whole of it: it gets up, the bar with four marks, and how it lies down again.
public class LastPhoenix : MonoBehaviour {
    [SerializeField] private string bossId = "LastPhoenix", title = "The Last Phoenix", music = "BossBird";
    [SerializeField] private TurningBone[] neck;
    [SerializeField] private BirdWing wing, crest;
    [SerializeField] private BirdThroat throat;
    [SerializeField] private GameObject after, shut;
    [SerializeField] private GameObject[] floors;
    [SerializeField] private SpriteRenderer eyelid, young;
    [SerializeField] private Sprite[] asleep;
    [Tooltip("The middle of the ground it gets up from, and where the camera looks at the end")] [SerializeField] private Vector2 brow, look;
    [Tooltip("So near to the middle he has to come")] [SerializeField] private float near = 5f, getsUp = 2.2f;

    public bool Up { get; private set; }
    public bool Over { get; private set; }

    private GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;

    private Marrow[] knots;
    private Rigidbody2D body;
    private CheckPoint[] hearths;
    private bool begun;
    private float away;

    private IEnumerator Start() {
        after.SetActive(false);
        knots = System.Array.ConvertAll(neck, n => n.GetComponentInChildren<Marrow>());
        foreach (TurningBone n in neck) n.Lie(true);
        // The wing, the throat and the crest put themselves away in their own Start.
        yield return null;
        if (Run != null && Run.defeatedBosses.Contains(bossId)) {
            begun = Over = true;
            foreach (Marrow k in knots) if (k != null) k.gameObject.SetActive(false);
            eyelid.sprite = asleep[asleep.Length - 1];
            eyelid.enabled = young.enabled = true;
            Free();
        }
    }

    private void OnDestroy() { if (begun && !Over) BossBar.Hide(); PixelFrame.LetGo(); }

    private void Update() {
        if (begun) return;
        if (body == null) {
            var p = FindFirstObjectByType<PlayerMovement>();
            if (p == null) return;
            body = p.GetComponent<Rigidbody2D>();
        }
        bool close = body.position.y > brow.y && (Mathf.Abs(body.position.x - brow.x) < near || body.position.y > brow.y + 4f);
        // Waking at the hearth must not wake the bird: first he has to have stood away from it for a moment.
        if (GameManager.Instance.IsLoading || CheckPoint.Resting || UIState.Busy) { away = 0f; return; }
        if (!close) away += Time.deltaTime;
        else if (away > 0.5f) StartCoroutine(Fight());
    }

    // Four parts, and the neck counts knot by knot.
    private float Left() {
        int all = 0, done = 0;
        foreach (Marrow k in knots) if (k != null) { all++; if (k.Woken) done++; }
        float put = (float)done / all + (wing.Out ? 1f : 0f) + (throat.Out ? 1f : 0f) + (crest.Out ? 1f : 0f);
        return 1f - put / 4f;
    }

    private IEnumerator Fight() {
        begun = true;
        // Nobody rests on something that is getting up.
        hearths = System.Array.FindAll(FindObjectsByType<CheckPoint>(FindObjectsSortMode.None), h => h.transform.position.y > brow.y - 2f);
        foreach (CheckPoint h in hearths) foreach (Collider2D c in h.GetComponentsInChildren<Collider2D>()) c.enabled = false;
        // The ground breathes in, and the bones go behind the neck.
        foreach (TurningBone n in neck) n.Lie(false);
        MusicDirector.Fight("");
        SoundManager.Play(SoundId.MatriarchGust);
        Shake(getsUp, 1.2f);
        for (float t = 0f; t < getsUp; t += Time.deltaTime) {
            if (Random.value < Time.deltaTime * 14f) IceBits.At(brow + new Vector2(Random.Range(-19f, 19f), 0.2f), 3, 0.5f, 6f, IceBits.Hot);
            yield return null;
        }
        SoundManager.Play(SoundId.MatriarchCry);
        Shake(0.7f, 3f);
        MusicDirector.Fight(music);
        BossBar.Show(title, Left, 0.25f, 0.5f, 0.75f);
        foreach (TurningBone n in neck) n.enabled = true;
        Up = true;
        while (!crest.Out) yield return null;
        yield return LiesDown();
    }

    private IEnumerator LiesDown() {
        Over = true;
        // Saved before the picture: a crash must not take it from him.
        if (Run != null) { Run.defeatedBosses.Add(bossId); GameManager.Instance.SaveNow(); }
        MusicDirector.FightOver();
        BossBar.Hide();
        PixelFrame.HoldStill(look);
        Shake(2.4f, 0.8f);
        eyelid.enabled = true;
        crest.Clear();
        for (int i = 0; i < asleep.Length; i++) {
            eyelid.sprite = asleep[i];
            // The fire goes home, into it.
            for (int k = 0; k < 6; k++) IceBits.At(look + new Vector2(Random.Range(-16f, 16f), -13f), 4, 0.8f, 11f, IceBits.Hot);
            yield return new WaitForSeconds(0.8f);
        }
        yield return new WaitForSeconds(0.5f);
        SoundManager.PlayFrom(SoundId.Ignite, young.transform.position);
        LightFlash.Ring(young.transform.position + Vector3.up * 2f, 5f, 0.8f, new Color(1f, 0.7f, 0.3f));
        young.enabled = true;
        const float Grows = 1.4f;
        for (float t = 0f; t < Grows; t += Time.deltaTime) {
            float k = 1f - Mathf.Pow(1f - t / Grows, 3f);
            young.transform.localScale = new Vector3(Mathf.Lerp(0.4f, 1f, k), k, 1f);
            yield return null;
        }
        young.transform.localScale = Vector3.one;
        yield return new WaitForSeconds(1.2f);
        if (body != null && body.TryGetComponent(out PlayerHealth life)) life.Heal(life.MaxHP);
        PixelFrame.LetGo();
        Free();
        Debug.Log("[PHOENIX] it sleeps");
    }

    private void Free() {
        // Asleep they would otherwise put their floors back.
        wing.Sleep(); throat.Sleep(); crest.Sleep();
        foreach (TurningBone n in neck) n.Lie(true);
        foreach (GameObject f in floors) f.SetActive(false);
        after.SetActive(true);
        shut.SetActive(false);
        if (hearths == null) return;
        foreach (CheckPoint h in hearths) if (h != null) foreach (Collider2D c in h.GetComponentsInChildren<Collider2D>()) c.enabled = true;
    }

    private static void Shake(float seconds, float force) { if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(seconds, force, 2f); }
}

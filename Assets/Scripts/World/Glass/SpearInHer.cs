using System.Collections;
using UnityEngine;

// A black spear in the sleeper's back. It is what keeps her asleep, and somebody sees to it that it stays there. He pulls, it does not
// give, and the heap of feathers beside it gets up. When she has been laid down it comes out by itself.
public class SpearInHer : Interactable {
    [SerializeField] private Weapon weapon;
    [SerializeField] private RegionEncounter encounter;
    [SerializeField] private FirstGardener keeper;
    [SerializeField] private SpriteRenderer spear;
    [Tooltip("What is left of her")] [SerializeField] private GameObject grave;
    [SerializeField] private float pulls = 0.9f;

    private bool busy;

    private GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;
    private bool Mine => Run != null && Run.OwnsWeapon(weapon);

    protected override string PromptVerb => encounter.Beaten ? "Take it" : "Pull it out";
    protected override bool CanInteract => !busy && !Mine;

    private void Start() {
        spear.enabled = !Mine;
        if (encounter.Beaten) { grave.SetActive(true); return; }
        grave.SetActive(false);
        keeper.Buried += Bury;
        encounter.OnWon += Free;
    }

    private void OnDestroy() {
        if (keeper != null) keeper.Buried -= Bury;
        encounter.OnWon -= Free;
    }

    private void Free() => busy = false;

    private void Bury(float x, int way) {
        grave.GetComponent<OnSleeper>().Put(x);
        grave.GetComponent<SpriteRenderer>().flipX = way < 0;
        grave.SetActive(true);
    }

    protected override void Interact() {
        if (Run == null || busy) return;
        busy = true;
        StartCoroutine(encounter.Beaten ? Take() : Pull());
    }

    private IEnumerator Pull() {
        Vector3 at = spear.transform.localPosition;
        SoundManager.Play(SoundId.WeaponPull);
        for (float t = 0f; t < pulls; t += Time.deltaTime) {
            spear.transform.localPosition = at + new Vector3(Mathf.Repeat(t, 0.1f) < 0.05f ? 0.0625f : -0.0625f, 0f, 0f);
            yield return null;
        }
        spear.transform.localPosition = at;
        Sleeper.Flinch();
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.6f, 2.4f, 2f);
        StartCoroutine(keeper.Wake());
        encounter.Begin();
    }

    private IEnumerator Take() {
        SoundManager.Play(SoundId.WeaponPull);
        Vector3 at = spear.transform.localPosition;
        for (float t = 0f; t < 0.5f; t += Time.deltaTime) {
            spear.transform.localPosition = at + Vector3.up * (Mathf.Round(t * t * 6f * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit);
            yield return null;
        }
        spear.enabled = false;
        Run.AddWeapon(weapon);
        Sleeper.Flinch();
        SoundManager.Play(SoundId.Ability);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(1.2f, 2f, 2f);
        GameManager.Instance.SaveNow();
    }
}

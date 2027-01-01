using System.Collections;
using UnityEngine;

// Sits frozen beside the first fire. It catches, she thaws, sees the light the King took away, and says why he has to go on.
// Who runs past without lighting it is told all the same, from under the frost.
public class OldBird : Interactable {
    [SerializeField] private TimedClips clips;
    [SerializeField] private string fireId = "ember_checkpoint";
    [SerializeField] private string toldId = "told_goal";
    [Tooltip("Right of this he has gone past her")] [SerializeField] private float past = 70f;
    [SerializeField] private float pastReach = 8f;
    [Tooltip("Seconds of thawing before she speaks")] [SerializeField] private float thaw = 2.1f;
    [SerializeField] private Conversation words;

    private bool busy;
    private Transform hero;

    private bool Lit => GameManager.Instance.activeRun.openedCheckpoints.Contains(fireId);
    private bool Told => GameManager.Instance.HasSeenEvent(toldId);

    protected override bool CanInteract => !busy && Told && !DialogueManager.IsDialogueActive;
    protected override string PromptVerb => "Talk";

    private void Start() => clips.Play(Lit && Told ? "warm_habit" : "habit");

    // Interactable keeps Update for itself.
    private void LateUpdate() {
        if (busy || GameManager.Instance == null || GameManager.Instance.activeRun == null || UIState.Busy) return;
        bool warm = clips.Playing.StartsWith("warm_");
        if (Lit && !warm) { StartCoroutine(Speak(true, !Told)); return; }
        if (Told) return;
        if (hero == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            hero = p.transform;
        }
        // Only when he walks by on her floor, not when he falls in or is put down somewhere beyond.
        if (hero.position.x > past && hero.position.x < past + pastReach && Mathf.Abs(hero.position.y - transform.position.y) < 4f) StartCoroutine(Speak(false, true));
    }

    protected override void Interact() => StartCoroutine(Speak(false, true));

    private IEnumerator Speak(bool thaws, bool says) {
        busy = true;
        bool warm = clips.Playing.StartsWith("warm_");
        if (thaws) {
            clips.Play("thaw");
            SoundManager.PlayFrom(SoundId.BirdFeathers, transform.position);
            yield return new WaitForSeconds(thaw);
        }
        string told = warm ? "warm_" : Lit ? "told_" : "";
        if (says) {
            // Something else may have taken the screen while she thawed.
            while (UIState.Busy) yield return null;
            bool open = true;
            clips.Play(told + "talk");
            DialogueManager.Instance.StartDialogue(words, () => open = false);
            GameManager.Instance.RegisterEvent(toldId);
            while (open) yield return null;
        }
        if (warm) clips.Play("warm_habit");
        else if (Lit) {
            clips.Play("to_warm");
            while (!clips.Done) yield return null;
            clips.Play("warm_habit");
        } else clips.Play("habit");
        busy = false;
    }
}

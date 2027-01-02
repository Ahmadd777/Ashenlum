using System.Collections;
using TMPro;
using UnityEngine;

// onFinished fires after the box closes - that is the boss's and the shop's cue.
public class DialogueManager : MonoBehaviour {
    public static DialogueManager Instance { get; private set; }

    // Static so gameplay scripts can gate on it with no reference and no null check.
    public static bool IsDialogueActive { get; private set; }
    public static float LastTalk { get; private set; } = -10f;

    [Header("UI")]
    [SerializeField] private GameObject dialoguePanel;
    [SerializeField] private TMP_Text   dialogueText;
    [SerializeField] private TMP_Text   nameText;

    [Tooltip("How far up the box goes when he stands where it would be")] [SerializeField] private float toTop = 725f;

    [Tooltip("Who is still striking when it opens would press it away unread")] [SerializeField] private float deafFor = 0.4f;

    [Header("Typewriter")]
    [SerializeField] private float typeSpeed = 0.03f;

    // A sound for every letter is a rattle; one for every few is speech.
    [SerializeField] private int lettersToSyllable = 3;

    private Vector3   home;
    private SoundId   voice;
    private string[]  sentences;
    private int       index;
    private bool      isTyping;
    private Coroutine typingRoutine;
    private Coroutine closeRoutine;
    private int       lastInputFrame = -1;
    private float     shownAt;
    private System.Action finished;

    private void Awake() {
        if (Instance != null && Instance != this) {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        IsDialogueActive = false;
        LastTalk = -10f;

        dialoguePanel.SetActive(false);
        // Whole sentences are read as sentences.
        dialogueText.fontStyle &= ~FontStyles.LowerCase;
        home = dialoguePanel.transform.localPosition;
    }

    // Who speaks and who listens mostly stand in the lower half, exactly where the box was: then it goes to the top.
    private void Place() {
        GameObject hero = GameObject.FindGameObjectWithTag("Player");
        Camera eye = FindFirstObjectByType<Camera>();
        bool low = hero != null && eye != null && eye.WorldToViewportPoint(hero.transform.position).y < 0.5f;
        dialoguePanel.transform.localPosition = home + (low ? Vector3.up * toTop : Vector3.zero);
    }

    // A static "frozen" flag must never outlive this object, or the player is locked out.
    private void OnDisable() {
        if (Instance != this) return;

        closeRoutine  = null;
        typingRoutine = null;
        isTyping      = false;
        IsDialogueActive = false;
        finished = null;
    }

    private void OnDestroy() {
        if (Instance == this) Instance = null;
    }

    private void Update() {
        if (!IsDialogueActive) return;

        // Ignore the press that opened the box, forwarded by the NPC earlier this frame.
        if (lastInputFrame == Time.frameCount) return;
        if (closeRoutine != null) return;
        if (PauseManager.Instance != null && PauseManager.Instance.IsPaused) return;

        // Speedrun mode: Cancel skips the whole conversation. The finished callback still
        // runs, so bosses and the shop carry on exactly as if every line had been read.
        if (GameSettings.SpeedrunMode && GameInput.CancelPressed) {
            lastInputFrame = Time.frameCount;
            EndDialogue();
            return;
        }

        if (UIInput.AdvancePressed && Time.unscaledTime - shownAt >= deafFor)
            HandleAdvance();
    }

    public void StartDialogue(Conversation conversation, System.Action onFinished = null) {
        if (conversation == null || conversation.sentences == null || conversation.sentences.Length == 0) {
            Debug.LogWarning("[DialogueManager] Empty Conversation asset.", this);
            onFinished?.Invoke();
            return;
        }
        if (IsDialogueActive || closeRoutine != null) return;

        finished = onFinished;

        sentences        = conversation.sentences;
        voice            = conversation.voice;
        index            = 0;
        IsDialogueActive = true;
        lastInputFrame   = Time.frameCount;

        Place();
        dialoguePanel.SetActive(true);

        bool hasName = !string.IsNullOrEmpty(conversation.speakerName);
        nameText.gameObject.SetActive(hasName);
        nameText.text = hasName ? conversation.speakerName : string.Empty;

        ShowSentence(sentences[index]);
    }

    private void HandleAdvance() {
        lastInputFrame = Time.frameCount;

        if (isTyping)                      CompleteSentence();
        else if (++index < sentences.Length) ShowSentence(sentences[index]);
        else                                 EndDialogue();
    }

    private void ShowSentence(string sentence) {
        shownAt = Time.unscaledTime;
        if (typingRoutine != null) StopCoroutine(typingRoutine);
        typingRoutine = StartCoroutine(TypeRoutine(sentence));
    }

    private IEnumerator TypeRoutine(string sentence) {
        isTyping = true;

        // Set once and revealed by character: no per-character allocations, tags stay intact.
        dialogueText.text = sentence;
        dialogueText.ForceMeshUpdate();
        int total = dialogueText.textInfo.characterCount;
        dialogueText.maxVisibleCharacters = 0;

        var wait = new WaitForSeconds(typeSpeed);
        var breath = new WaitForSeconds(typeSpeed * 5f);
        int spoken = 0;
        for (int shown = 1; shown <= total; shown++) {
            dialogueText.maxVisibleCharacters = shown;

            char letter = dialogueText.textInfo.characterInfo[shown - 1].character;
            if (char.IsLetterOrDigit(letter)) {
                if (spoken++ % lettersToSyllable == 0) SoundManager.Play(voice);
            }
            // A breath at the end of a phrase, and the next word starts on a syllable.
            else if (letter == '.' || letter == ',' || letter == '?' || letter == '!') {
                spoken = 0;
                if (shown < total) yield return breath;
            }
            yield return wait;
        }

        isTyping      = false;
        typingRoutine = null;
    }

    private void CompleteSentence() {
        if (typingRoutine != null) StopCoroutine(typingRoutine);
        typingRoutine = null;
        dialogueText.maxVisibleCharacters = int.MaxValue;
        isTyping = false;
    }

    private void EndDialogue() {
        if (typingRoutine != null) StopCoroutine(typingRoutine);
        typingRoutine = null;
        isTyping      = false;
        sentences     = null;
        index         = 0;

        dialoguePanel.SetActive(false);

        closeRoutine = StartCoroutine(ReleaseActiveFlag());
    }

    // Hold the flag one extra frame so the closing keypress cannot reopen a conversation.
    private IEnumerator ReleaseActiveFlag() {
        yield return null;

        IsDialogueActive = false;
        LastTalk         = Time.time;
        closeRoutine     = null;

        System.Action callback = finished;
        finished = null;
        callback?.Invoke();
    }
}

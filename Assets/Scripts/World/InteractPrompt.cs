using TMPro;
using UnityEngine;

// Owns only its own visibility and text - Interactable drives it.
public class InteractPrompt : MonoBehaviour {
    [SerializeField] private GameObject visual;
    [SerializeField] private TMP_Text label;
    [SerializeField] private string keyName = "E";

    private void Awake() {
        WorldWords.LiftOverInk(gameObject);
        // A line to be read, not a name: the plain letters.
        label.fontStyle = FontStyles.Normal;
        DotLetters.Cut(label, 0);
        visual.SetActive(false);
    }

    public void Show(string verb) {
        string words = $"{(GameInput.UsingGamepad && keyName == "E" ? "RB" : keyName)} - {verb}";
        if (visual.activeSelf && label.text == words) return;
        label.text = words;
        if (!visual.activeSelf) visual.SetActive(true);
        DotLetters.Settle(label);
    }

    public void Hide() {
        if (visual.activeSelf) visual.SetActive(false);
    }
}

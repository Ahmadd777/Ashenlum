using TMPro;
using UnityEngine;

// Owns only its own visibility and text - Interactable drives it.
public class InteractPrompt : MonoBehaviour {
    [SerializeField] private GameObject visual;
    [SerializeField] private TMP_Text label;
    [SerializeField] private string keyName = "E";

    private KeyRow row;
    private string said;
    private bool pad;
    private Vector3 home;

    private void Awake() {
        // A line to be read, not a name: the plain letters.
        label.fontStyle = FontStyles.Normal;
        home = label.transform.localPosition;
        row = new KeyRow(visual.transform, label, 1);
        row.Fade(1f);
        visual.SetActive(false);
    }

    // Dark scrap and a real key: white letters alone were lost on the pale sky, and nobody woke the bird.
    public void Show(string verb) {
        if (visual.activeSelf && said == verb && pad == GameInput.UsingGamepad) return;
        said = verb;
        pad = GameInput.UsingGamepad;
        visual.SetActive(true);
        row.Lay(keyName, verb, label.transform.parent.TransformPoint(home), pad);
    }

    public void Hide() {
        if (visual.activeSelf) visual.SetActive(false);
    }
}

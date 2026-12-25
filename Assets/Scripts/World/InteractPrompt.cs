using TMPro;
using UnityEngine;

// Owns only its own visibility and text - Interactable drives it.
public class InteractPrompt : MonoBehaviour {
    [SerializeField] private GameObject visual;
    [SerializeField] private TMP_Text label;
    [SerializeField] private string keyName = "E";

    private SpriteRenderer plate;

    private void Awake() {
        WorldWords.LiftOverInk(gameObject);
        visual.SetActive(false);
    }

    public void Show(string verb) {
        string words = $"{keyName} - {verb}";
        if (visual.activeSelf && label.text == words) return;
        label.text = words;
        if (!visual.activeSelf) visual.SetActive(true);

        label.ForceMeshUpdate();
        Bounds b = label.textBounds;
        if (plate == null) plate = WorldWords.Plate(label.transform, label.GetComponent<Renderer>().sortingOrder - 5);
        WorldWords.Fit(plate, b.center, (Vector2)b.size + Vector2.one * b.size.y * 2.2f);
    }

    public void Hide() {
        if (visual.activeSelf) visual.SetActive(false);
    }
}

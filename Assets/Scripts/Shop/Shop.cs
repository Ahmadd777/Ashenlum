using UnityEngine;

public class Shop : Interactable {
    // Keys the per-shop sale counts, so two shops can stock the same good independently.
    [SerializeField] private string shopId;

    [Header("What he says")]
    [SerializeField] private Conversation greeting;
    [Tooltip("Only once, before the two have met")] [SerializeField] private Conversation first;
    [Tooltip("To somebody who is near death")] [SerializeField] private Conversation burning;
    [SerializeField] private string metEvent;

    [SerializeField] private ShopEntry[] stock;

    protected override void Awake() {
        base.Awake();

        if (string.IsNullOrEmpty(shopId))
            Debug.LogError($"[Shop] '{name}' has no Shop Id, so its stock cannot be saved.", this);
    }

    protected override string PromptVerb => "Trade";

    protected override bool CanInteract => !DialogueManager.IsDialogueActive && !ShopUI.IsOpen;

    protected override void Interact() {
        Conversation words = Words();
        if (words == null || DialogueManager.Instance == null) { OpenShop(); return; }
        // Known only once he has been heard to the end.
        bool meets = words == first;
        DialogueManager.Instance.StartDialogue(words, () => {
            if (meets && GameManager.Instance != null) GameManager.Instance.RegisterEvent(metEvent);
            OpenShop();
        });
    }

    private Conversation Words() {
        if (first != null && GameManager.Instance != null && !string.IsNullOrEmpty(metEvent) && !GameManager.Instance.HasSeenEvent(metEvent)) return first;
        GameObject hero = GameObject.FindGameObjectWithTag("Player");
        if (burning != null && hero != null && hero.TryGetComponent(out PlayerCombat he) && he.CurrentStability == PlayerHealth.StabilityState.Low) return burning;
        return greeting;
    }

    private void OpenShop() {
        if (stock != null)
            foreach (ShopEntry entry in stock)
                if (entry != null) entry.shopId = shopId;

        if (ShopUI.Instance == null) {
            Debug.LogError($"[Shop] '{name}' pressed with no ShopUI in the scene. " +
                           "The UI Canvas prefab is missing from this scene.", this);
            return;
        }

        ShopUI.Instance.Open(stock);
    }
}

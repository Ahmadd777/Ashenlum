using UnityEngine;

// Presentation only. The unlock itself is a bool on GameRunProfile, so this is never saved
// and needs no id.
[CreateAssetMenu(fileName = "Core Ability", menuName = "Ashenlum/Core Ability")]
public class CoreAbilityInfo : ScriptableObject {
    public AbilityType ability;

    public string displayName;

    [TextArea(2, 4)]
    public string description;

    public Sprite icon;

    // {dash} and {jump} stand for the key or the button: a card that does not say which one teaches nothing.
    public string Description => GameInput.WithKeys(description);

    public string DisplayName => string.IsNullOrEmpty(displayName) ? name : displayName;
}

using System;
using UnityEngine;

// The only way to end it: some of his own light. It never takes the last of it.
public class OtherSelfGift : Interactable {
    [SerializeField] private int price = 20;

    public event Action Given;

    protected override string PromptVerb => "Give light";

    protected override void Interact() {
        PlayerHealth health = Player.GetComponentInParent<PlayerHealth>();
        if (health == null) return;
        health.Drain(price);
        SoundManager.Play(SoundId.LampFeed);
        Given?.Invoke();
    }
}

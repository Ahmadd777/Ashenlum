using System;
using UnityEngine;

// Giving at the end of the game. Everywhere else the last point of life is kept back; here, for once, it may go too.
public class LastGift : Interactable {
    [SerializeField] private float perSecond = 22f;
    [Tooltip("So much goes with every single press, for whoever does not think of holding on")] [SerializeField] private int perPress = 8;
    [SerializeField] private float last = 0.8f;

    public event Action Given;

    private PlayerHealth he;
    private float owed, empty;

    protected override string PromptVerb => "Hold to give";

    protected override void Interact() {
        he = Player.GetComponentInParent<PlayerHealth>();
        Give(perPress);
        if (he != null && he.CurrentHP <= 1) empty += last * 0.5f;
    }

    private void Give(int n) {
        if (he == null) return;
        he.Drain(n);
        SoundManager.Play(SoundId.LampFeed);
    }

    private void LateUpdate() {
        if (he == null || !PlayerInRange) return;
        bool holds = !UIState.Busy && (Input.GetKey(KeyCode.E) || Input.GetKey(GameInput.PadRB));
        if (he.CurrentHP <= 1) {
            if (holds) empty += Time.deltaTime;
            if (empty >= last) { Given?.Invoke(); enabled = false; }
            return;
        }
        if (!holds) return;
        owed += perSecond * Time.deltaTime;
        if (owed < 4f) return;
        Give((int)owed);
        owed = 0f;
    }
}

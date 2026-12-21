using UnityEngine;

// Every key the game listens to, read once a frame. Nothing else touches the input system,
// so rebinding or pausing is one change in one place.
public class PlayerInput : MonoBehaviour {
    public bool IsPaused => PauseManager.Instance != null && PauseManager.Instance.IsPaused; 
    
    public Vector2 Movement { get; private set; }

    public bool JumpPressed { get; private set; }
    public bool JumpReleased { get; private set; }

    public bool DashPressed { get; private set; }

    public bool AttackPressed { get; private set; }
    public bool AbilityPressed { get; private set; }
    public bool HealAbilityHeld { get; private set; }

    public bool HealPressed { get; private set; }
    public bool InteractPressed { get; private set; }

    public bool LookUpHeld { get; private set; }
    public bool LookDownHeld { get; private set; }

    // The frame a menu closes, the press that closed it (B, A, Escape) must not also
    // dash or jump. One frame of silence after any panel is enough.
    private bool busyLastFrame;

    private void Update() {
        // One gate, shared with Interactable and PauseManager. Keeping a private list
        // here is how the rest menu, the rest wave and the credits all ended up able
        // to flip the player and buffer a jump while he was meant to be frozen.
        bool busy = UIState.Busy;
        bool justFreed = !busy && busyLastFrame;
        busyLastFrame = busy;

        if (busy || justFreed) {
            Movement = Vector2.zero;

            JumpPressed = false;
            JumpReleased = false;

            DashPressed = false;

            AttackPressed = false;
            AbilityPressed = false;
            HealAbilityHeld = false;

            HealPressed = false;
            InteractPressed = false;

            LookUpHeld = false;
            LookDownHeld = false;

            return;
        }

        ReadInput();
    }


    private void ReadInput() {
        // Keyboard and mouse first, then the pad (layout in GameInput).
        Movement = GameInput.Move();

        JumpPressed  = Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(GameInput.PadA);
        JumpReleased = Input.GetKeyUp(KeyCode.Space)   || Input.GetKeyUp(GameInput.PadA);

        DashPressed = Input.GetKeyDown(KeyCode.LeftShift) || Input.GetKeyDown(GameInput.PadB);

        AttackPressed   = Input.GetMouseButtonDown(0) || Input.GetKeyDown(GameInput.PadX);
        AbilityPressed  = Input.GetMouseButtonDown(1) || Input.GetKeyDown(GameInput.PadY);
        HealAbilityHeld = Input.GetKey(KeyCode.F)     || Input.GetKey(GameInput.PadLB);

        HealPressed     = Input.GetKeyDown(KeyCode.R);
        InteractPressed = Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(GameInput.PadRB);

        LookUpHeld   = GameInput.LookUpHeld;
        LookDownHeld = GameInput.LookDownHeld;
    }
}
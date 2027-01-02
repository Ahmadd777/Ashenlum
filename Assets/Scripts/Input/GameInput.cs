using UnityEngine;

// Keyboard, mouse and gamepad, read through Unity's old Input Manager.
//
// Pad buttons use the Xbox layout as Windows reports it. A PlayStation or Switch pad
// played through Steam Input arrives with the same numbers, so one table covers them:
//   A = 0, B = 1, X = 2, Y = 3, LB = 4, RB = 5, View = 6, Menu = 7
//
// Default pad layout (close to other metroidvanias, so players do not have to relearn):
//   A jump, X attack, B dash, Y ability, LB heal (hold), RB interact,
//   View inventory (tap) or map (hold), Menu pause, left stick or D-pad move.
public static class GameInput {
    public const KeyCode PadA    = KeyCode.JoystickButton0;
    public const KeyCode PadB    = KeyCode.JoystickButton1;
    public const KeyCode PadX    = KeyCode.JoystickButton2;
    public const KeyCode PadY    = KeyCode.JoystickButton3;
    public const KeyCode PadLB   = KeyCode.JoystickButton4;
    public const KeyCode PadRB   = KeyCode.JoystickButton5;
    public const KeyCode PadView = KeyCode.JoystickButton6;
    public const KeyCode PadMenu = KeyCode.JoystickButton7;

    // A platformer wants digital movement: a stick leaning past this counts as a full press.
    private const float MoveThreshold = 0.35f;

    // Looking up or down needs a clear push, so walking on a slightly tilted stick does not pan the camera.
    private const float LookThreshold = 0.6f;

    // The D-pad axes are added to ProjectSettings/InputManager.asset. If that file is ever
    // reverted, reading them throws every frame; this remembers the first failure instead.
    private static bool dpadMissing;

    // Set by GamepadSupport from whatever the player touched last. Menus and button hints use it.
    public static bool UsingGamepad { get; internal set; }

    // MENUS

#if UNITY_EDITOR
    // A real key cannot be faked, so the test player's hands (Assets/Editor/Hands.cs) press menu keys here.
    private static KeyCode handKey;
    private static int handFrame = -1;
    public static void PressNextFrame(KeyCode key) { handKey = key; handFrame = Time.frameCount + 1; }
    private static bool Down(KeyCode key) => Input.GetKeyDown(key) || (handFrame == Time.frameCount && handKey == key);
#else
    private static bool Down(KeyCode key) => Input.GetKeyDown(key);
#endif

    public static bool CancelPressed =>
        Down(KeyCode.Escape) || Input.GetKeyDown(PadB);

    public static bool PausePressed =>
        Down(KeyCode.Escape) || Input.GetKeyDown(PadMenu);

    public static bool InventoryPressed(KeyCode keyboardKey) =>
        Down(keyboardKey) || ViewTapped();

    public static bool MapPressed => Down(KeyCode.M) || ViewHeld();

    // One button, two screens: let go early for the inventory, keep holding for the map.
    private const float HoldTime = 0.3f;
    private static int viewFrame = -1;
    private static float viewDownAt;
    private static bool viewSpent = true, viewTap, viewHold;

    private static bool ViewTapped() { ReadView(); return viewTap; }
    private static bool ViewHeld()   { ReadView(); return viewHold; }

    // Once a frame, however many panels ask. Unscaled, because an open panel stops time.
    private static void ReadView() {
        if (viewFrame == Time.frameCount) return;
        viewFrame = Time.frameCount;
        viewTap = viewHold = false;

        if (Input.GetKeyDown(PadView)) { viewDownAt = Time.unscaledTime; viewSpent = false; }
        if (viewSpent) return;
        if (Input.GetKey(PadView)) viewHold = Time.unscaledTime - viewDownAt >= HoldTime;
        else                       viewTap = true;
        viewSpent = viewHold || viewTap;
    }

    public static bool DashKeyPressed => Down(KeyCode.LeftShift) || Input.GetKeyDown(PadB);

    public static string WithKeys(string text) => string.IsNullOrEmpty(text) ? text :
        text.Replace("{dash}", UsingGamepad ? "B" : "SHIFT").Replace("{jump}", UsingGamepad ? "A" : "SPACE");

    public static bool ConfirmPadPressed => Input.GetKeyDown(PadA);

    // MOVEMENT

    // Keyboard, left stick and D-pad together, snapped to -1, 0 or 1 on each axis.
    public static Vector2 Move() {
        // "Horizontal" and "Vertical" each have a keyboard entry and a stick entry;
        // Unity returns whichever is pushed further.
        float x = Input.GetAxisRaw("Horizontal") + DPad("DPad Horizontal");
        float y = Input.GetAxisRaw("Vertical")   + DPad("DPad Vertical");

        return new Vector2(Digital(x, MoveThreshold), Digital(y, MoveThreshold));
    }

    // Keyboard keeps its old rule (W and S only, not the arrows); the pad uses stick or D-pad.
    public static bool LookUpHeld   => Input.GetKey(KeyCode.W) || PadVertical() >  LookThreshold;
    public static bool LookDownHeld => Input.GetKey(KeyCode.S) || PadVertical() < -LookThreshold;

    // HELPERS

    private static float Digital(float value, float threshold) {
        if (value >  threshold) return  1f;
        if (value < -threshold) return -1f;
        return 0f;
    }

    // Vertical from the pad only. While a vertical key is held the shared axis is the
    // keyboard's, so it is ignored here rather than read twice.
    private static float PadVertical() {
        bool keyboardVertical =
            Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.S) ||
            Input.GetKey(KeyCode.UpArrow) || Input.GetKey(KeyCode.DownArrow);

        float dpad = DPad("DPad Vertical");
        if (Mathf.Abs(dpad) > 0.5f) return dpad;

        return keyboardVertical ? 0f : Input.GetAxisRaw("Vertical");
    }

    private static float DPad(string axis) {
        if (dpadMissing) return 0f;

        try {
            return Input.GetAxisRaw(axis);
        }
        catch (System.ArgumentException) {
            dpadMissing = true;
            Debug.LogWarning($"[GameInput] Axis '{axis}' is missing from the Input Manager - the D-pad is off, the stick still works.");
            return 0f;
        }
    }
}

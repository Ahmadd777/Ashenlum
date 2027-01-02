using UnityEngine;

public static class UIInput {
#if UNITY_EDITOR || DEVELOPMENT_BUILD
    // For test players, who have no keyboard: the frame in which they turn the page.
    public static int AdvanceFrame = -1;
#else
    private const int AdvanceFrame = -1;
#endif

    public static bool AdvancePressed =>
        AdvanceFrame == Time.frameCount ||
        Input.GetKeyDown(KeyCode.E) ||
        Input.GetKeyDown(KeyCode.Space) ||
        Input.GetKeyDown(KeyCode.Return) ||
        Input.GetKeyDown(KeyCode.KeypadEnter) ||
        Input.GetMouseButtonDown(0) ||
        GameInput.ConfirmPadPressed;
}

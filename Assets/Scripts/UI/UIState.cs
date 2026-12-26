// One gate for "is something already in control of the screen".
public static class UIState {
    public static bool PanelOpen =>
        InventoryUI.IsOpen ||
        MapUI.IsOpen ||
        RestPointUI.IsOpen ||
        ShopUI.IsOpen ||
        ConfirmModal.IsOpen ||
        SettingsPanel.IsOpen ||
        AbilityGetUI.IsOpen ||
        DialogueManager.IsDialogueActive ||
        (PauseManager.Instance != null && PauseManager.Instance.IsPaused);

    // Set by cutscenes and credits, which are not panels.
    public static bool CutsceneActive;

    public static bool Busy => HandsTied || Transitioning;

    // What takes the controls away. Running through a Throat is a change of scene that nobody is told about, so his hands stay his own.
    public static bool HandsTied =>
        PanelOpen || CutsceneActive || CheckPoint.Resting || CheatMenu.OverviewActive || (Transitioning && !GameManager.Instance.Crossing);

    private static bool Transitioning =>
        GameManager.Instance != null &&
        GameManager.Instance.activeRun.isTransitioningScenes;
}

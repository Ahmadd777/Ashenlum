using UnityEngine;

public class PauseManager : MonoBehaviour {
    public static PauseManager Instance;

    private LumenUI lumenUI;
    private GameObject pausePanel;

    private bool paused;
    public bool IsPaused => paused;

    private void Awake() {
        if (Instance == null) {
            Instance = this;
            DontDestroyOnLoad(transform.root.gameObject);
        }
        else {
            Destroy(gameObject);
        }
    }

    public void RegisterMenu(GameObject menu) {
        pausePanel = menu;
        pausePanel.SetActive(false);
        paused = false;
        TimeManager.Release(this);
    }

    public void RegisterLumenUI(LumenUI ui) {
        lumenUI = ui;
    }

    private void Update() {
        // Settings closes itself on Escape; without this the same press also resumes.
        if (SettingsPanel.IsOpen)
            return;

        // Only when closed - being paused makes UIState.Busy true by itself.
        if (!paused && UIState.Busy)
            return;

        // Escape or the pad's Menu button toggles; B also backs out of the pause menu.
        if (paused) {
            if (GameInput.PausePressed || GameInput.CancelPressed)
                Resume();
        }
        // Not while he dies: quitting then let the waking up load the game behind the menu, where nothing is saved any more.
        else if (GameInput.PausePressed && !(FindFirstObjectByType<PlayerHealth>() is PlayerHealth hero && hero.CurrentHP <= 0)) {
            Pause();
        }
    }

    public void Pause() {
        if (pausePanel == null)
            return;

        paused = true;
        pausePanel.SetActive(true);

        lumenUI?.Show();

        TimeManager.Freeze(this);
    }

    public void Resume() {
        paused = false;

        if (pausePanel != null)
            pausePanel.SetActive(false);

        lumenUI?.Hide();
        TimeManager.Release(this);
    }

    public void ExitToMenu() {
        TimeManager.ReleaseAll();
        GameManager.Instance.GoToScene("MainMenu", "");
    }
}
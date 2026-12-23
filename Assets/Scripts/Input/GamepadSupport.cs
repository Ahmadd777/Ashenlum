using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

// Two jobs a pad needs that the keyboard and mouse never did:
//   1. Know which device the player touched last (for menus, hints and the cursor).
//   2. Give menus a selected button, because a pad cannot click. With one selected, the
//      StandaloneInputModule in Managers moves between buttons with the stick and presses with A.
// Spawns itself before the first scene, so no scene or prefab has to change.
public class GamepadSupport : MonoBehaviour {
    private const int PadButtonCount = 10;
    private const float StickWake = 0.5f;

    private Vector3 lastMousePosition;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Spawn() {
        if (FindFirstObjectByType<GamepadSupport>() != null) return;

        var go = new GameObject("[GamepadSupport]");
        DontDestroyOnLoad(go);
        go.AddComponent<GamepadSupport>();
        go.AddComponent<RunTimerUI>();
        go.AddComponent<MapUI>();
        go.AddComponent<RegionCard>();
    }

    private void Start() {
        lastMousePosition = Input.mousePosition;
    }

    private void Update() {
        TrackDevice();

        if (GameInput.UsingGamepad && UIState.PanelOpen)
            EnsureSelection();
    }

    private void TrackDevice() {
        if (PadTouched()) {
            GameInput.UsingGamepad = true;
            return;
        }

        bool mouseMoved = (Input.mousePosition - lastMousePosition).sqrMagnitude > 4f;
        lastMousePosition = Input.mousePosition;

        // anyKeyDown is also true for pad buttons, but those returned above.
        if (mouseMoved || Input.anyKeyDown)
            GameInput.UsingGamepad = false;
    }

    private static bool PadTouched() {
        for (int i = 0; i < PadButtonCount; i++)
            if (Input.GetKeyDown(KeyCode.JoystickButton0 + i)) return true;

        // The stick shares its axis name with the keyboard, so only count it when no key is held.
        if (Input.anyKey) return false;

        return Mathf.Abs(Input.GetAxisRaw("Horizontal")) > StickWake ||
               Mathf.Abs(Input.GetAxisRaw("Vertical"))   > StickWake;
    }

    // A panel opened by a pad player has nothing selected, so A would do nothing.
    // Pick the button nearest the top-left of the screen, the way people read a menu.
    private static void EnsureSelection() {
        EventSystem events = EventSystem.current;
        if (events == null) return;

        GameObject current = events.currentSelectedGameObject;
        if (current != null && current.activeInHierarchy) return;

        Selectable best = null;
        float bestScore = float.MaxValue;

        foreach (Selectable s in Selectable.allSelectablesArray) {
            if (s == null || !s.IsInteractable() || !s.gameObject.activeInHierarchy) continue;

            Vector3 p = s.transform.position;
            // Higher on screen wins; among buttons on one row, the leftmost.
            float score = -p.y * 10f + p.x;
            if (score < bestScore) {
                bestScore = score;
                best = s;
            }
        }

        if (best != null) events.SetSelectedGameObject(best.gameObject);
    }
}

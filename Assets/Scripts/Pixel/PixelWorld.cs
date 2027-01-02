using UnityEngine;
using UnityEngine.Rendering.Universal;

// Stands in a scene that is drawn in dots (Docs/study/pixel.md). While there are scenes of both kinds, this is how the
// hero knows which of his two bodies to wear. It goes away when the last painted scene is gone.
public class PixelWorld : MonoBehaviour {
    public const float DotsPerUnit = 16f;

    private static readonly int Room = Shader.PropertyToID("_PixelRoom");

    // The ash over the painted rooms (Ash.shader) would mix colours that nobody chose.
    private void OnEnable() {
        Shader.SetGlobalFloat(Room, 1f);
        InvokeRepeating(nameof(Lamps), 0f, 0.25f);
    }

    private void OnDisable() {
        Shader.SetGlobalFloat(Room, 0f);
        CancelInvoke();
    }

    // Many things make their lamp only when they need it, so new ones are looked for all the time. His own lamp stays out of it:
    // it would lay a haze over him wherever he goes.
    private void Lamps() {
        foreach (Light2D lamp in FindObjectsByType<Light2D>(FindObjectsSortMode.None)) {
            if (lamp.GetComponentInParent<PlayerState>() != null) lamp.targetSortingLayers = System.Array.Empty<int>();
            else PixelLamp.Over(lamp);
        }
        // The same for everything that lives: some come into the room only later.
        foreach (EnemyHealth foe in FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) PixelShadow.Under(foe.gameObject, foe.GetComponentInChildren<SpriteRenderer>());
    }

#if UNITY_EDITOR
    // Played straight from the editor there is no save slot, and nobody has given him anything yet. Here every move can be tried.
    private void Start() {
        if (GameManager.Instance == null || GameManager.Instance.CurrentProfileId >= 0) return;
        GameManager.Instance.activeRun.isDashUnlocked = GameManager.Instance.activeRun.isWallJumpUnlocked = true;
    }
#endif

    // Shows a picture as it was drawn, with no lamp on it.
    private static Material plain;
    public static Material Plain => plain != null ? plain : plain = new Material(Shader.Find("Sprites/Default"));

    // His own: the same, and it can show that he was struck. A build takes it along because it lies in Resources.
    public static Material Hero() {
        Shader own = Resources.Load<Shader>("Pixel/HeroMark");
        return own != null ? new Material(own) : Plain;
    }

    // Asked once, when he wakes up in a scene.
    public static bool Here => FindFirstObjectByType<PixelWorld>() != null;
}

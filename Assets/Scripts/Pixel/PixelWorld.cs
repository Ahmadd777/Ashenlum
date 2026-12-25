using UnityEngine;

// Stands in a scene that is drawn in dots (Docs/study/pixel.md). While there are scenes of both kinds, this is how the
// hero knows which of his two bodies to wear. It goes away when the last painted scene is gone.
public class PixelWorld : MonoBehaviour {
    public const float DotsPerUnit = 16f;

    private static readonly int Room = Shader.PropertyToID("_PixelRoom");

    // The ash over the painted rooms (Ash.shader) would mix colours that nobody chose.
    private void OnEnable() => Shader.SetGlobalFloat(Room, 1f);
    private void OnDisable() => Shader.SetGlobalFloat(Room, 0f);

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

    // Asked once, when he wakes up in a scene.
    public static bool Here => FindFirstObjectByType<PixelWorld>() != null;
}

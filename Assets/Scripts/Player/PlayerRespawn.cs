using UnityEngine;

public class PlayerRespawn : MonoBehaviour {
    private void Start() {
        // traveling through a door, or in a scene that is gone again in a moment
        if (GameManager.Instance.activeRun.isTransitioningScenes || GameManager.Instance.Passing != null) {
            return;
        }

        // loading a save file or dying
        if (GameManager.Instance.HasCheckpoint()) {
            GameManager.Instance.GoToCheckpoint();
        }
    }
}
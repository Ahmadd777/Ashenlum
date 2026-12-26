using UnityEngine;
using Cinemachine;
using System.Collections;

public class SceneEntrance : MonoBehaviour {
    [Header("Entrance Settings")]
    [SerializeField] private string entranceId;

    private void Start() {

        var run = GameManager.Instance.activeRun;

        // A scene that is only let in to get it out of the way may not take him for its own.
        if (!run.isTransitioningScenes || GameManager.Instance.Passing != null)
            return;


        GameObject player = GameObject.FindGameObjectWithTag("Player");
        if (player == null) return;

        SceneEntrance[] entrances = FindObjectsByType<SceneEntrance>(FindObjectsSortMode.None);
        foreach (var entrance in entrances) {
            if (entrance.entranceId == run.targetEntranceId) {
                player.transform.position = entrance.transform.position;
                break;
            }
        }

        run.isTransitioningScenes = false;
    }
}
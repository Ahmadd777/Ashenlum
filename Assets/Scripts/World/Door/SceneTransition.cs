using UnityEngine;
using UnityEngine.SceneManagement;
using System.Collections;

public class SceneTransition : MonoBehaviour {
    [SerializeField] private string sceneToLoad;
    [SerializeField] private string targetEntranceId;

    private bool loading;

    public string SceneToLoad => sceneToLoad;

    private void Start() => gameObject.AddComponent<DoorSign>().Build(sceneToLoad);

    private void OnTriggerEnter2D(Collider2D other) {
        if (!other.CompareTag("Player") || loading) return;
        loading = true;
        RegionCard.Expect(sceneToLoad);

        GameManager.Instance.GoToScene(sceneToLoad, targetEntranceId);
    }
}
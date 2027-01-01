using UnityEngine;

// What the bird that is given life does with it: it wakes once and stays awake.
public class SleepingBird : MonoBehaviour {
    [SerializeField] private TimedClips clips;
    [SerializeField] private string lampId = "ember_bird";

    private void OnEnable() => HungryLamp.Fed += OnFed;
    private void OnDisable() => HungryLamp.Fed -= OnFed;
    private void Start() => clips.Play(HungryLamp.IsLit(lampId) ? "awake" : "sleep");

    private void OnFed(string id) {
        if (id == lampId) clips.Play("wake");
    }

    private void Update() {
        if (clips.Playing == "wake" && clips.Done) clips.Play("awake");
    }
}

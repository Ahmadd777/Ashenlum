using UnityEngine;

// A rope that somebody has to let down from the other side. Until he has come up it once, there is nothing here to press E on.
public class RopeWay : SceneDoor {
    [Tooltip("The entrance he stands at when he comes up")] [SerializeField] private string id;
    [SerializeField] private string remembers;
    [SerializeField] private SpriteRenderer rope;

    public string Remembers => remembers;

    private bool Down => GameManager.Instance != null && GameManager.Instance.HasSeenEvent(remembers);

    protected override void Awake() {
        base.Awake();
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        if (run != null && run.isTransitioningScenes && run.targetEntranceId == id) GameManager.Instance.RegisterEvent(remembers);
        rope.enabled = Down;
    }

    protected override bool CanInteract => base.CanInteract && Down;
}

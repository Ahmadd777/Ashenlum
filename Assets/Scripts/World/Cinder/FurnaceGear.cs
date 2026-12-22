using UnityEngine;

// Turns once its igniters burn, slowly at first.
public class FurnaceGear : MonoBehaviour {
    [SerializeField] private string igniters;
    [SerializeField] private float speed = 15f;
    [SerializeField] private float gather = 0.4f;

    private bool awake;
    private float now;

    private void OnEnable() => Igniter.Lit += Check;
    private void OnDisable() => Igniter.Lit -= Check;

    // Start, not Awake, so GameManager is up.
    private void Start() {
        Check();
        now = awake ? 1f : 0f;
    }

    private void Check() => awake = Igniter.AllLit(igniters);

    private void Update() {
        if (!awake) return;
        now = Mathf.MoveTowards(now, 1f, gather * Time.deltaTime);
        transform.Rotate(0f, 0f, speed * now * Time.deltaTime);
    }
}

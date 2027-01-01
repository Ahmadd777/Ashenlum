using System.Collections;
using UnityEngine;

// A beak that hits nobody stays in the floor for a while, and every blow on it then counts double. So standing there and striking is the worst
// way to fight it, and letting it miss the best.
public class StuckBeak : MonoBehaviour, IArmoured {
    [SerializeField] private float stuckTime = 1.17f;
    [Tooltip("Seconds until it may warn again")] [SerializeField] private float afterMiss = 0.3f;
    [SerializeField] private float afterHit = 0.6f;
    [SerializeField] private int worth = 2;
    [Tooltip("The end of its picture: the head comes up again")] [SerializeField] private float lift = 0.7f;
    [SerializeField] private Animator animator;

    public bool Stuck { get; private set; }

    private void Awake() { if (animator == null) animator = GetComponentInChildren<Animator>(); }

    public float Rest(bool hit) => hit ? afterHit : afterMiss;

    public IEnumerator Stick() {
        Stuck = true;
        // The picture with the beak on the floor is held, or it would stand there upright and still be open.
        if (animator != null) animator.speed = 0f;
        yield return new WaitForSeconds(Mathf.Max(0f, stuckTime - lift));
        if (animator != null) animator.speed = 1f;
        yield return new WaitForSeconds(Mathf.Min(lift, stuckTime));
        Stuck = false;
    }

    public void Free() {
        Stuck = false;
        if (animator != null) animator.speed = 1f;
    }

    public int Soak(int damage, Vector2 attackerPos) {
        if (!Stuck) return damage;
        SoundManager.PlayFrom(SoundId.Break, transform.position);
        return damage * worth;
    }
}

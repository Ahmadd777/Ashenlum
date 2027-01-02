using System.Collections;
using UnityEngine;

// Its back to him and its beak in something dead: it notices nothing until it is struck, or until he stands right before its eyes.
// The same bird stands where he burns and where he is whole, so that he sees what the fire is worth (Docs/Studio/Design/04_hook.md, j).
[RequireComponent(typeof(BasicEnemyAI))]
public class Feeding : MonoBehaviour, IRespawnReset {
    [SerializeField] private bool looksRight = true;
    [Tooltip("So far before it he is seen")] [SerializeField] private float before = 1.5f;
    [Tooltip("Its head comes up for so long before it does anything")] [SerializeField] private float rises = 0.5f;

    private BasicEnemyAI brain;
    private EnemyState state;
    private SpriteRenderer picture;
    private Animator animator;
    private Rigidbody2D body;
    private Transform him;
    private bool feeds;

    private void Awake() {
        brain = GetComponent<BasicEnemyAI>();
        state = GetComponent<EnemyState>();
        picture = GetComponent<SpriteRenderer>();
        animator = GetComponent<Animator>();
        body = GetComponent<Rigidbody2D>();
    }

    private void Start() => Feed();

    public void ResetForRespawn() {
        StopAllCoroutines();
        Feed();
    }

    private void Feed() {
        feeds = true;
        brain.enabled = false;
        state.CurrentState = EnemyState.EnemyStateType.Idle;
        state.IsFacingRight = looksRight;
        picture.flipX = !looksRight;
        animator.Play("Feed", 0, 0f);
    }

    private void Update() {
        if (!feeds || state.IsDead) return;
        if (him == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            him = p.transform;
        }
        bool struck = state.IsKnocked || state.CurrentState == EnemyState.EnemyStateType.Hit;
        Vector2 off = him.position - transform.position;
        if (struck || off.x * (looksRight ? 1f : -1f) is var ahead && ahead > 0f && ahead < before && Mathf.Abs(off.y) < 2f) StartCoroutine(Notice(struck));
    }

    private IEnumerator Notice(bool struck) {
        feeds = false;
        // Struck, it has felt it already, and turns at once.
        if (!struck) {
            animator.Play("Notice", 0, 0f);
            for (float t = 0f; t < rises && !state.IsKnocked; t += Time.deltaTime) yield return null;
        }
        while (state.IsKnocked) yield return null;
        if (body != null) body.linearVelocity = new Vector2(0f, body.linearVelocity.y);
        state.CurrentState = EnemyState.EnemyStateType.Patrol;
        brain.enabled = true;
    }
}

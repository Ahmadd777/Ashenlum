using UnityEngine;

// The dark ones that stand under the kneeling birds. Those above have looked down for a hundred years. These look at him.
public class LakeWatcher : MonoBehaviour {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private float far = 14f;
    private Transform hero;

    private void Start() => hero = GameObject.FindGameObjectWithTag("Player")?.transform;

    private void Update() {
        if (hero == null) return;
        float x = hero.position.x - transform.position.x;
        if (Mathf.Abs(x) < far && Mathf.Abs(x) > 0.6f) picture.flipX = x < 0f;
    }
}

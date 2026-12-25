using UnityEngine;

// Turns what hangs on it to the side the picture looks to: a long neck has to be hit where one sees it.
public class FollowsFacing : MonoBehaviour {
    [SerializeField] private SpriteRenderer sprite;

    private void LateUpdate() => transform.localScale = new Vector3(sprite.flipX ? -1f : 1f, 1f, 1f);
}

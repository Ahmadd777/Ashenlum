using System.Collections;
using UnityEngine;

// A slab that has been falling for a hundred years and only needed somebody to stand on it.
public class Crumble : MonoBehaviour {
    [SerializeField] private float holds = 0.6f;
    [SerializeField] private float gone = 2.4f;

    private SpriteRenderer sprite;
    private Collider2D ground;
    private Vector3 home;
    private bool falling;

    private void Awake() {
        sprite = GetComponent<SpriteRenderer>();
        ground = GetComponent<Collider2D>();
        home = transform.localPosition;
    }

    private void OnCollisionStay2D(Collision2D c) {
        // From above only: a head against its underside is not weight.
        if (!falling && c.collider.CompareTag("Player") && c.collider.bounds.min.y > ground.bounds.max.y - 0.25f) StartCoroutine(Fall());
    }

    private IEnumerator Fall() {
        falling = true;
        SoundManager.PlayFrom(SoundId.Break, transform.position);
        for (float t = 0f; t < holds; t += Time.deltaTime) {
            transform.localPosition = home + (Vector3)Random.insideUnitCircle * 0.07f;
            yield return null;
        }
        ground.enabled = false;
        for (float t = 0f; t < 0.5f; t += Time.deltaTime) {
            transform.localPosition = home + Vector3.down * (14f * t * t);
            sprite.color = new Color(1f, 1f, 1f, 1f - t * 2f);
            yield return null;
        }
        yield return new WaitForSeconds(gone);
        transform.localPosition = home;
        for (float t = 0f; t < 0.3f; t += Time.deltaTime) { sprite.color = new Color(1f, 1f, 1f, t / 0.3f); yield return null; }
        sprite.color = Color.white;
        ground.enabled = true;
        falling = false;
    }
}

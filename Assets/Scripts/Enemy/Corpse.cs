using UnityEngine;

// Death leaves a scatter of particles where the body used to be. Still a Corpse: WorldReset
// sweeps this type on a rest, so the remains clear exactly when everything else does.
public class Corpse : MonoBehaviour {
    [SerializeField] private ParticleSystem particles;

    // Degrees the spray leans away from whatever landed the killing blow.
    [SerializeField] private float tilt = 25f;

    // Paused rather than left to expire: a paused system holds its particles forever, so the
    // lifetime does not have to be set to some absurd number to make them stay put.
    [SerializeField] private float freezeAfter = 2.5f;

    private float freezeAt;
    private bool frozen;

    private void Awake() {
        if (particles == null) particles = GetComponentInChildren<ParticleSystem>();

        if (particles == null)
            Debug.LogError($"[Corpse] '{name}' has no Particle System, so death leaves nothing.", this);

        freezeAt = Time.time + freezeAfter;
    }

    public void Pop(Vector2 direction) {
        float sign = direction.x >= 0f ? 1f : -1f;

        // World space and on the root only, so the child keeps whatever rotation aims its cone.
        transform.Rotate(0f, 0f, -sign * tilt, Space.World);

        if (particles != null) particles.Play();
    }

    // The body itself falls over and stays until the room is left. What simply vanishes was never alive.
    public void Leave(SpriteRenderer was, Vector2 direction, Sprite dead = null) {
        if (was == null || was.sprite == null) return;

        float side = direction.x >= 0f ? 1f : -1f;
        Vector2 size = was.bounds.size;

        body = new GameObject("Body") { layer = gameObject.layer }.AddComponent<Rigidbody2D>();
        body.transform.SetParent(transform);
        body.transform.SetPositionAndRotation(was.bounds.center, Quaternion.identity);
        body.gravityScale = 5f;
        body.freezeRotation = true;
        body.linearVelocity = new Vector2(side * 7f, 6f);

        // Turns with the body, so it is measured standing.
        var box = body.gameObject.AddComponent<BoxCollider2D>();
        box.size = new Vector2(size.x * 0.62f, size.y * 0.6f);
        box.excludeLayers = ~LayerMask.GetMask("Ground");

        look = new GameObject("Look").AddComponent<SpriteRenderer>();
        look.transform.SetParent(body.transform, false);
        look.transform.localScale = was.transform.lossyScale;
        look.transform.position += was.transform.position - was.bounds.center;
        look.sprite = was.sprite;
        look.flipX = was.flipX;
        look.sortingLayerID = was.sortingLayerID;
        look.sortingOrder = was.sortingOrder - 1;
        // Something small rolls onto its back, legs up. Something big falls on its side.
        fallTo = -side * (size.y < 1.9f ? 168f : 84f);

        // Drawn lying dead: it only drops, and nothing has to turn.
        if (dead == null) return;
        Bounds lies = dead.bounds;
        body.transform.position = was.transform.position;
        body.linearVelocity = new Vector2(side * 3f, 1f);
        look.transform.localPosition = Vector3.zero;
        look.sprite = dead;
        box.size = new Vector2(lies.size.x * 0.5f, lies.size.y * 0.8f);
        box.offset = new Vector2(was.flipX ? -lies.center.x : lies.center.x, lies.min.y + 0.06f + box.size.y * 0.5f);
        fallTo = 0f;
    }

    private Sprite[] shown;
    private float[] shownAt;
    private float shownFor;

    // It has pictures of its own for going down: they run on the body, the last one stays.
    public void Show(Sprite[] pictures, float[] at, bool thrown) {
        if (look == null || pictures == null || pictures.Length == 0) return;
        shown = pictures;
        shownAt = at;
        look.sprite = pictures[0];
        if (!thrown) body.linearVelocity = Vector2.zero;
    }

    private Rigidbody2D body;
    private SpriteRenderer look;
    private float fallTo, fallen;

    // Over in a third of a second, and the light goes out of it more slowly.
    private void Fall() {
        if (look == null || fallen >= 1f) return;
        fallen = Mathf.Min(1f, fallen + Time.deltaTime / 0.9f);
        float over = Mathf.Clamp01(fallen * 2.7f);
        body.transform.rotation = Quaternion.Euler(0f, 0f, fallTo * over * over);
        look.color = Color.Lerp(Color.white, new Color(0.42f, 0.42f, 0.46f), fallen);
    }

    private void Update() {
        Fall();
        if (shown != null) {
            shownFor += Time.deltaTime;
            int i = 0;
            while (i + 1 < shown.Length && shownFor >= shownAt[i + 1]) i++;
            look.sprite = shown[i];
        }
        if (frozen || Time.time < freezeAt) return;

        frozen = true;
        if (particles != null) particles.Pause();
    }
}

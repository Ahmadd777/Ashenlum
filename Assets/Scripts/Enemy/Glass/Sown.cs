using UnityEngine;

// A seed in the air, and whatever comes of it where it falls on the sleeper's back. The root stays where it took root: only the picture goes up and down with her.
public abstract class Sown : MonoBehaviour {
    [SerializeField] protected SpriteRenderer look;
    [SerializeField] private Sprite seed;
    [SerializeField] private float pull = 38f;

    private Vector2 at, speed;
    private float left;

    public float X { get; private set; }
    protected bool Down { get; private set; }
    protected float Ground => Mathf.Round(Sleeper.GroundAt(X) * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;

    public void Launch(Vector2 from, float x, float time) {
        at = from;
        X = x;
        left = time;
        speed = new Vector2((x - from.x) / time, (Sleeper.GroundAt(x) - from.y) / time + 0.5f * pull * time);
        look.sprite = seed;
        look.transform.position = from;
        transform.position = new Vector3(x, Sleeper.GroundAt(x), 0f);
    }

    // Without having flown: it was there already, only nobody saw it.
    public void Root(float x) {
        X = x;
        transform.position = new Vector3(x, Sleeper.GroundAt(x), 0f);
        Lands();
    }

    protected abstract void Landed();

    private void Lands() {
        Down = true;
        Landed();
    }

    protected virtual void Update() {
        if (Down) return;
        left -= Time.deltaTime;
        speed.y -= pull * Time.deltaTime;
        at += speed * Time.deltaTime;
        look.transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);
        if (left <= 0f) Lands();
    }

    protected virtual void LateUpdate() {
        if (Down) look.transform.position = new Vector3(X, Ground, 0f);
    }
}

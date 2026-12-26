using UnityEngine;

// A wave that runs along the water. It is over when it reaches the wall, or when there is no more water to run on.
public class Swell : MonoBehaviour {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private float speed = 13f;

    private float end;
    private int way;

    public void Run(float to) {
        end = to;
        way = to > transform.position.x ? 1 : -1;
        look.flipX = way < 0;
    }

    private void Update() {
        Vector3 p = transform.position;
        p.x += way * speed * Time.deltaTime;
        p.y = Mathf.Round((Tide.Level - 0.15f) * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit;
        transform.position = p;
        if ((p.x - end) * way < 0f && !Tide.Out) return;
        Splash.At(p.x, Tide.Level, 0.8f);
        Destroy(gameObject);
    }
}

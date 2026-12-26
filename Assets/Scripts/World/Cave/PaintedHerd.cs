using UnityEngine;

// Birds on the wall that run while he runs. They have no time of their own: every one of them stands in the picture that belongs to the place he is at.
// They jump before he has to, so they also tell him where the ground ends.
public class PaintedHerd : MonoBehaviour {
    [SerializeField] private SpriteRenderer[] birds;
    [Tooltip("Twelve pictures for each bird, one bird after the other")]
    [SerializeField] private Sprite[] frames;
    [Tooltip("How far each runs ahead of him, how high above the ground, and how long its stride is")]
    [SerializeField] private Vector3[] ways;
    [Tooltip("Left end, right end, height, for every piece of ground")]
    [SerializeField] private Vector3[] grounds;
    [SerializeField] private float from = 44f, to = 124f;
    [SerializeField] private float leap = 2.4f;

    private const int Pictures = 12;

    private Transform hero;
    private float facing = 1f, ahead = 1f;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) hero = p.transform;
    }

    private void Update() {
        if (hero == null) return;
        float pace = hero.GetComponent<Rigidbody2D>().linearVelocity.x;
        if (Mathf.Abs(pace) > 2f) facing = Mathf.Sign(pace);
        ahead = Mathf.MoveTowards(ahead, facing, 2.4f * Time.deltaTime);
        float x = hero.position.x;
        for (int i = 0; i < birds.Length; i++) {
            float at = x + ways[i].x * ahead + Mathf.Sin(x * 0.11f + i * 2f) * 0.8f;
            SpriteRenderer b = birds[i];
            b.enabled = at > from && at < to;
            if (!b.enabled) continue;
            float air = Ground(at, out float ground);
            int f = air > 0f ? 9 : Mathf.FloorToInt(Mathf.Repeat(at * facing / ways[i].z + i * 0.31f, 1f) * Pictures) % Pictures;
            b.sprite = frames[i * Pictures + f];
            b.flipX = facing < 0f;
            // Whole dots: it is paint, it does not glide.
            b.transform.position = new Vector3(Mathf.Round(at * 16f) / 16f, Mathf.Round((ground + ways[i].y + air) * 16f) / 16f, 0f);
        }
    }

    // How high above the ground it is, 0 while it runs.
    private float Ground(float x, out float y) {
        for (int i = 0; i < grounds.Length; i++) {
            Vector3 g = grounds[i];
            if (x >= g.x && x <= g.y) { y = g.z; return 0f; }
            if (i + 1 < grounds.Length && x > g.y && x < grounds[i + 1].x) {
                float t = Mathf.InverseLerp(g.y, grounds[i + 1].x, x);
                y = Mathf.Lerp(g.z, grounds[i + 1].z, t);
                return leap * 4f * t * (1f - t) + 0.01f;
            }
        }
        y = grounds[0].z;
        return 0f;
    }
}

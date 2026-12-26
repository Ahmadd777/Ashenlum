using UnityEngine;

// The bird that was the sun, painted on the end wall. It opens its wings as far as he feeds it by running below. Once it is wide open it stays, it
// lights the whole hall, and everything that was painted here flies.
public class PaintedSun : MonoBehaviour {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private SpriteRenderer[] flock;
    [SerializeField] private Sprite[] flight;
    [SerializeField] private float reach = 17f;
    [SerializeField] private float opens = 0.34f, shuts = 0.16f;
    [SerializeField] private float light = 34f;

    private Transform hero;
    private float open, since = -1f;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) hero = p.transform;
        foreach (SpriteRenderer f in flock) f.enabled = false;
    }

    private void Update() {
        if (hero == null) return;
        Vector2 heart = (Vector2)transform.position + new Vector2(0f, 7f);
        if (since < 0f) {
            bool near = Mathf.Abs(hero.position.x - transform.position.x) < reach;
            open = Mathf.Clamp01(open + (near && CaveFire.Blaze > 0.55f ? opens : -shuts) * Time.deltaTime);
            picture.sprite = frames[Mathf.FloorToInt(open * (frames.Length - 1))];
            // Its own light comes up with its wings.
            CaveFire.SunLight = new Vector3(heart.x, heart.y, open < 0.05f ? 0f : 2f + 7f * open);
            if (open >= 1f) {
                since = 0f;
                if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.5f, 1.2f, 2f);
                SoundManager.Play(SoundId.Arrive);
            }
            return;
        }
        since += Time.deltaTime;
        CaveFire.SunLight = new Vector3(heart.x, heart.y, Mathf.Lerp(9f, light, 1f - Mathf.Pow(1f - Mathf.Clamp01(since / 1.4f), 3f)));
        picture.sprite = frames[frames.Length - 1 - (Mathf.FloorToInt(since * 5f) % 4 == 3 ? 1 : 0)];
        for (int i = 0; i < flock.Length; i++) {
            float t = since - 0.5f - i * 0.045f;
            SpriteRenderer f = flock[i];
            f.enabled = t > 0f;
            if (t <= 0f) continue;
            // Out of its feathers in long bows, round and round the hall.
            float turn = i * 2.399f + t * (0.42f + 0.05f * (i % 5)), far = 8f + 14f * (1f - Mathf.Exp(-t * 0.7f)) * (0.35f + 0.65f * ((i * 37) % 100) / 100f);
            Vector2 at = heart + new Vector2(Mathf.Cos(turn) * far, Mathf.Sin(turn) * far * 0.42f);
            float side = -Mathf.Sin(turn);
            f.flipX = side < 0f;
            f.sprite = flight[Mathf.FloorToInt(t * 9f + i) % flight.Length];
            f.transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);
        }
    }
}

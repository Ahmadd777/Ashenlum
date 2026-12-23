using UnityEngine;

// A piece of something that broke: flies, falls, fades. No physics, it is only a picture.
public class LifeScrap : MonoBehaviour {
    private const float Life = 0.7f;

    private SpriteRenderer sprite;
    private Vector2 velocity;
    private float spin, age;
    private Color color;

    public static void Burst(SpriteRenderer from, Vector2 at, int count, float scale, Sprite piece = null) {
        for (int i = 0; i < count; i++) {
            var s = new GameObject("Scrap").AddComponent<LifeScrap>();
            s.transform.position = at + Random.insideUnitCircle * 0.4f;
            s.transform.localScale = Vector3.one * (scale * Random.Range(0.7f, 1.3f));
            s.sprite = s.gameObject.AddComponent<SpriteRenderer>();
            s.sprite.sprite = piece != null ? piece : from.sprite;
            s.sprite.sharedMaterial = from.sharedMaterial;
            s.sprite.sortingLayerID = from.sortingLayerID;
            s.sprite.sortingOrder = 6;
            s.color = from.color;
            s.velocity = new Vector2(Random.Range(-5f, 5f), Random.Range(3f, 8f));
            s.spin = Random.Range(-500f, 500f);
        }
    }

    private void Update() {
        age += Time.deltaTime;
        if (age >= Life) { Destroy(gameObject); return; }
        velocity += Vector2.down * (22f * Time.deltaTime);
        transform.position += (Vector3)(velocity * Time.deltaTime);
        transform.Rotate(0f, 0f, spin * Time.deltaTime);
        sprite.color = new Color(color.r, color.g, color.b, color.a * (1f - age / Life));
    }
}

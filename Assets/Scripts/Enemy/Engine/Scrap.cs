using UnityEngine;

// A plate of iron that was struck off somebody. It flies, rings once on the floor, and lies there for a while.
public class Scrap : MonoBehaviour {
    private const float Weight = 38f, Stays = 7f;

    private Sprite[] turns;
    private SpriteRenderer look;
    private Vector2 way;
    private float floor, age, lay;
    private bool rang;

    public static void Throw(Sprite[] turns, Vector2 from, Vector2 way, float floor) {
        if (turns == null || turns.Length == 0) return;
        var s = new GameObject("Scrap").AddComponent<Scrap>();
        s.transform.position = from;
        s.turns = turns;
        s.way = way;
        s.floor = floor;
        s.look = s.gameObject.AddComponent<SpriteRenderer>();
        s.look.sharedMaterial = PixelWorld.Plain;
        s.look.sortingOrder = 3;
        s.look.sprite = turns[0];
    }

    private void Update() {
        age += Time.deltaTime;
        if (lay > 0f) {
            lay -= Time.deltaTime;
            if (lay < 0.5f) look.enabled = Mathf.Repeat(lay * 16f, 2f) < 1f;
            if (lay <= 0f) Destroy(gameObject);
            return;
        }
        way += Vector2.down * (Weight * Time.deltaTime);
        Vector2 at = (Vector2)transform.position + way * Time.deltaTime;
        look.sprite = turns[(int)(age / 0.08f) % turns.Length];
        if (way.y < 0f && at.y <= floor) {
            at.y = floor;
            if (!rang) { rang = true; way = new Vector2(way.x * 0.4f, -way.y * 0.3f); SoundManager.PlayFrom(SoundId.Clang, at); }
            else { lay = Stays; look.sprite = turns[0]; }
        }
        transform.position = at;
    }
}

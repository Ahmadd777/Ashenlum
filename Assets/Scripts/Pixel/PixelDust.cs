using UnityEngine;

// A few pictures once, then gone: dust where a blow did nothing.
public class PixelDust : MonoBehaviour {
    private Sprite[] frames;
    private SpriteRenderer picture;
    private float each, clock;

    public static void Puff(Sprite[] frames, float each, Vector2 at, int order) {
        if (frames == null || frames.Length == 0) return;
        var puff = new GameObject("Dust").AddComponent<PixelDust>();
        puff.transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);
        puff.frames = frames;
        puff.each = each;
        puff.picture = puff.gameObject.AddComponent<SpriteRenderer>();
        puff.picture.sharedMaterial = PixelWorld.Plain;
        puff.picture.sortingOrder = order;
        puff.picture.sprite = frames[0];
    }

    private void Update() {
        clock += Time.deltaTime;
        int n = (int)(clock / each);
        if (n >= frames.Length) Destroy(gameObject);
        else picture.sprite = frames[n];
    }
}

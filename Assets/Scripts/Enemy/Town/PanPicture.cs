using UnityEngine;

// A few pictures once, each as long as it was drawn for, on something that moves: splinters on a pan that goes up and down.
public class PanPicture : MonoBehaviour {
    private Sprite[] frames;
    private float[] times;
    private SpriteRenderer picture;
    private float clock;
    private int n;

    public static void Show(Sprite[] frames, float[] times, Vector2 at, Transform on, int way, int order) {
        if (frames == null || frames.Length == 0) return;
        var go = new GameObject("Splinters");
        go.transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, at.y, 0f);
        go.transform.SetParent(on, true);
        var p = go.AddComponent<PanPicture>();
        p.frames = frames;
        p.times = times;
        p.picture = go.AddComponent<SpriteRenderer>();
        p.picture.sharedMaterial = PixelWorld.Plain;
        p.picture.sortingOrder = order;
        p.picture.flipX = way < 0;
        p.picture.sprite = frames[0];
    }

    private void Update() {
        clock += Time.deltaTime;
        while (n < frames.Length && clock >= times[Mathf.Min(n, times.Length - 1)]) clock -= times[Mathf.Min(n++, times.Length - 1)];
        if (n >= frames.Length) Destroy(gameObject);
        else picture.sprite = frames[n];
    }
}

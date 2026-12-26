using UnityEngine;

// Water thrown up. Whoever falls into it or comes out of it asks for one.
public class Splash : MonoBehaviour {
    private const float FrameTime = 0.07f;
    private static Sprite[] frames;

    private SpriteRenderer look;
    private float age;

    public static void At(float x, float y, float size = 1f) {
        if (frames == null || frames[0] == null) {
            frames = new Sprite[5];
            for (int i = 0; i < frames.Length; i++) frames[i] = Resources.Load<Sprite>("Pixel/Splash_" + i);
        }
        var s = new GameObject("Splash").AddComponent<Splash>();
        s.transform.position = new Vector3(x, y - 0.25f, 0f);
        s.transform.localScale = new Vector3(size, size, 1f);
        s.look = s.gameObject.AddComponent<SpriteRenderer>();
        s.look.sprite = frames[0];
        // Over the water and what shines in it.
        s.look.sortingOrder = 44;
        if (Resources.Load<Material>("Pixel/Plain") is Material m) s.look.sharedMaterial = m;
    }

    private void Update() {
        age += Time.deltaTime;
        int i = (int)(age / FrameTime);
        if (i >= frames.Length) Destroy(gameObject);
        else look.sprite = frames[i];
    }
}

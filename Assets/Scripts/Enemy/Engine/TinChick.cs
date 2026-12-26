using UnityEngine;

// Somebody made a small one as well. It walks to where it was always wound up to walk to, and there the hammer is.
public class TinChick : MonoBehaviour {
    private const float Pace = 3.4f, Step = 0.11f, Wide = 2.4f;

    private Sprite[] walks, lies;
    private SpriteRenderer look;
    private float to, age;

    public bool There { get; private set; }
    public bool Broken { get; private set; }

    public static TinChick Walk(Sprite[] walks, Sprite[] lies, Vector3 from, float to) {
        TinChick c = Make(from);
        c.walks = walks;
        c.lies = lies;
        c.to = to;
        return c;
    }

    // The second time: only what is left of it.
    public static TinChick Lie(Sprite[] lies, Vector3 at) {
        TinChick c = Make(at);
        c.lies = lies;
        c.There = c.Broken = true;
        return c;
    }

    private static TinChick Make(Vector3 at) {
        var c = new GameObject("Tin chick").AddComponent<TinChick>();
        c.transform.position = at;
        c.look = c.gameObject.AddComponent<SpriteRenderer>();
        c.look.sharedMaterial = PixelWorld.Plain;
        // Before the anvil and before him: it is what one should look at.
        c.look.sortingOrder = 3;
        return c;
    }

    public void Under(float hammer) {
        if (Broken || Mathf.Abs(transform.position.x - hammer) > Wide) return;
        There = Broken = true;
        IceBits.At(transform.position + Vector3.up * 0.4f, 16, 1.2f, 14f, IceBits.Hot);
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
    }

    private void Update() {
        age += Time.deltaTime;
        if (Broken) { look.sprite = lies[(int)(age / 0.2f) % lies.Length]; return; }
        float x = Mathf.MoveTowards(transform.position.x, to, Pace * Time.deltaTime);
        There = Mathf.Approximately(x, to);
        transform.position = new Vector3(x, transform.position.y, 0f);
        look.sprite = There ? walks[0] : walks[(int)(age / Step) % walks.Length];
    }
}

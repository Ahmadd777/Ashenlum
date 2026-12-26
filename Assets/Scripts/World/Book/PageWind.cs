using UnityEngine;

// WIND. It blows over the whole page and takes along whoever stands on it, not only open wings: he can run against it, but slowly.
public class PageWind : MonoBehaviour {
    [SerializeField] private Sprite streak;
    [SerializeField] private Material material;
    [SerializeField] private int count = 16;

    private Rigidbody2D body;
    private SpriteRenderer[] shown;
    private float[] pace;
    private Rect over;
    private float push, now;

    // To the left is less than 0.
    public void Blow(float strength, Rect page) {
        push = strength;
        over = page;
        if (shown == null) Make();
        gameObject.SetActive(true);
        for (int i = 0; i < count; i++) Send(i, Random.Range(page.xMin, page.xMax));
    }

    public void Lull() => push = 0f;

    private void Make() {
        shown = new SpriteRenderer[count];
        pace = new float[count];
        for (int i = 0; i < count; i++) {
            var go = new GameObject("Streak");
            go.transform.SetParent(transform, false);
            shown[i] = go.AddComponent<SpriteRenderer>();
            shown[i].sprite = streak;
            shown[i].sharedMaterial = material;
            shown[i].sortingOrder = i % 3 == 0 ? 44 : -2;
        }
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) body = p.GetComponentInParent<Rigidbody2D>();
    }

    private void Send(int i, float x) {
        pace[i] = Random.Range(26f, 44f);
        shown[i].transform.position = new Vector3(x, Mathf.Round(Random.Range(over.yMin + 0.5f, over.yMax) * 16f) / 16f, 0f);
    }

    private void Update() {
        now = Mathf.MoveTowards(now, push, 9f * Time.deltaTime);
        if (Mathf.Abs(now) < 0.05f && push == 0f) { gameObject.SetActive(false); return; }
        float way = Mathf.Sign(now), strong = Mathf.Clamp01(Mathf.Abs(now) / 5f);
        for (int i = 0; i < count; i++) {
            Vector3 p = shown[i].transform.position + Vector3.right * (way * pace[i] * Time.deltaTime);
            shown[i].transform.position = p;
            shown[i].flipX = way > 0f;
            shown[i].color = new Color(1f, 1f, 1f, 0.75f * strong);
            if (way < 0f && p.x < over.xMin || way > 0f && p.x > over.xMax) Send(i, way < 0f ? over.xMax : over.xMin);
        }
    }

    private void FixedUpdate() {
        if (body != null && Mathf.Abs(now) > 0.05f) body.position += Vector2.right * (now * Time.fixedDeltaTime);
    }
}

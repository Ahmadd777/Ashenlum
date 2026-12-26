using UnityEngine;

// NIGHT. All light on the page is his own flame. The nearer he is to going out, the further it reaches: whoever is hurt sees more.
public class PageNight : MonoBehaviour {
    [SerializeField] private SpriteRenderer dark;
    [SerializeField] private SpriteMask flame;
    [SerializeField, Range(0f, 1f)] private float black = 0.94f;
    [SerializeField] private float reach = 1f, nearDeath = 0.6f;

    private Transform hero;
    private PlayerHealth health;
    private float now, to;

    public void Falls(bool yes) {
        to = yes ? black : 0f;
        if (yes) gameObject.SetActive(true);
    }

    private void OnEnable() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) { hero = p.transform; health = p.GetComponentInParent<PlayerHealth>(); }
        Show();
    }

    private void Update() {
        now = Mathf.MoveTowards(now, to, Time.deltaTime * (to > 0f ? 1.6f : 3f));
        Show();
        if (now <= 0f && to <= 0f) gameObject.SetActive(false);
    }

    private void Show() {
        // In steps, like everything here that comes and goes.
        dark.color = new Color(dark.color.r, dark.color.g, dark.color.b, Mathf.Round(now * 12f) / 12f);
        if (hero == null) return;
        float hurt = health == null ? 0f : 1f - Mathf.Clamp01((float)health.CurrentHP / Mathf.Max(1, health.MaxHP));
        float size = reach + nearDeath * hurt + 0.05f * Mathf.Sign(Mathf.Sin(Time.time * 9f));
        flame.transform.position = new Vector3(Mathf.Round(hero.position.x * 16f) / 16f, Mathf.Round((hero.position.y + 0.4f) * 16f) / 16f, 0f);
        flame.transform.localScale = new Vector3(size, size, 1f);
    }
}

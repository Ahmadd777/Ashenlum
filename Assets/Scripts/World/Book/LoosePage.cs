using System.Collections;
using UnityEngine;

// A loose page across a way. A blade only makes it rustle. Fire opens it for good: his light, or himself when he is close enough to death
// to be a flame. So the book has more doors for somebody who dares to stay hurt.
public class LoosePage : MonoBehaviour, IBurnable, IDamageable {
    [SerializeField] private string pageId;
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Collider2D blocker;
    [Tooltip("The first one is whole, the others burn from below")] [SerializeField] private Sprite[] frames;
    [SerializeField] private float burns = 0.9f;
    [Tooltip("The page is gone before the dash would stop at it")] [SerializeField] private float reach = 1.4f;

    private EmberForm flame;
    private Collider2D hero;
    private bool burnt;
    private float shakes;

    private void Start() {
        if (string.IsNullOrEmpty(pageId)) Debug.LogError($"[LoosePage] '{name}' has no Page Id, so it cannot be saved.", this);
        if (GameManager.Instance != null && GameManager.Instance.HasSeenEvent(pageId)) { gameObject.SetActive(false); return; }
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        // PlayerMovement may only have given it to him this moment, so it is asked for again below.
        flame = p.GetComponentInParent<EmberForm>();
        hero = p.GetComponentInParent<Rigidbody2D>().GetComponentInChildren<Collider2D>();
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (burnt || shakes > 0f) return false;
        shakes = 0.3f;
        SoundManager.Play(SoundId.Paper);
        return false;
    }

    // Every fire counts: the burning ground under his swing near death does it too.
    public bool TakeBurn(int damage, Vector2 attackerPos) {
        Burn();
        return true;
    }

    public void Burn() {
        if (burnt) return;
        burnt = true;
        if (GameManager.Instance != null) GameManager.Instance.RegisterEvent(pageId);
        StartCoroutine(BurnAway());
    }

    private void FixedUpdate() {
        if (burnt || hero == null) return;
        if (flame == null) flame = hero.GetComponentInParent<EmberForm>();
        if (flame == null || !flame.IsFlaring) return;
        Bounds b = blocker.bounds;
        b.Expand(new Vector3(reach * 2f, 0.5f, 10f));
        if (b.Intersects(hero.bounds)) Burn();
    }

    private void Update() {
        if (shakes <= 0f) return;
        shakes -= Time.deltaTime;
        picture.transform.localPosition = new Vector3(shakes > 0f ? Mathf.Round(Mathf.Sin(Time.time * 70f)) / 16f : 0f, 0f, 0f);
    }

    private IEnumerator BurnAway() {
        blocker.enabled = false;
        SoundManager.Play(SoundId.Ignite);
        for (float t = 0f; t < burns; t += Time.deltaTime) {
            picture.sprite = frames[Mathf.Min(1 + (int)(t / burns * (frames.Length - 1)), frames.Length - 1)];
            yield return null;
        }
        gameObject.SetActive(false);
    }
}

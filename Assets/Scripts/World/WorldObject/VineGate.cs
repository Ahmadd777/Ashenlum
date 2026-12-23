using System.Collections;
using UnityEngine;

// Thorns across a passage. The Light Bolt burns them away for good.
public class VineGate : MonoBehaviour, IBurnable {
    [SerializeField] private string gateId;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Collider2D blocker;
    [SerializeField] private float burnTime = 0.7f;
    [SerializeField] private Color ember = new Color(0.95f, 1f, 0.6f);

    private bool burnt;

    private void Start() {
        if (string.IsNullOrEmpty(gateId)) Debug.LogError($"[VineGate] '{name}' has no Gate Id, so it cannot be saved.", this);
        if (GameManager.Instance != null && GameManager.Instance.HasSeenEvent(gateId)) gameObject.SetActive(false);
    }

    public void Burn() {
        if (burnt) return;
        burnt = true;
        if (GameManager.Instance != null) GameManager.Instance.RegisterEvent(gateId);
        StartCoroutine(BurnAway());
    }

    private IEnumerator BurnAway() {
        SoundManager.Play(SoundId.Break);
        Vector3 size = sprite.transform.localScale;
        for (float t = 0f; t < burnTime; t += Time.deltaTime) {
            float k = t / burnTime;
            sprite.color = Color.Lerp(ember, new Color(ember.r, ember.g, ember.b, 0f), k);
            sprite.transform.localScale = new Vector3(size.x * (1f + k * 0.15f), size.y * (1f - k * 0.5f), 1f);
            if (k > 0.35f) blocker.enabled = false;
            yield return null;
        }
        gameObject.SetActive(false);
    }
}

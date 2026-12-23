using System.Collections;
using UnityEngine;

// Something that comes up out of the floor where it said it would: ink, glass, thorns.
public class Upthrust : MonoBehaviour {
    [SerializeField] private SpriteRenderer mark;
    [SerializeField] private Transform column;
    [SerializeField] private Vector2 size = new Vector2(1.5f, 6f);
    [SerializeField] private int damage = 18;
    [SerializeField] private LayerMask playerLayers;
    [SerializeField] private SoundId sound = SoundId.None;

    public void Rise(float warning, float stay) => StartCoroutine(Go(warning, stay));

    private IEnumerator Go(float warning, float stay) {
        Color c = mark.color;
        float wide = mark.transform.localScale.x;
        column.localScale = new Vector3(1f, 0f, 1f);
        for (float t = 0f; t < warning; t += Time.deltaTime) {
            float k = t / warning;
            mark.color = new Color(c.r, c.g, c.b, Mathf.Lerp(0.15f, 0.9f, k));
            mark.transform.localScale = new Vector3(wide * Mathf.Lerp(0.3f, 1f, k), mark.transform.localScale.y, 1f);
            yield return null;
        }
        if (sound != SoundId.None) SoundManager.PlayFrom(sound, transform.position);
        for (float t = 0f; t < stay; t += Time.deltaTime) {
            column.localScale = new Vector3(1f, Mathf.Clamp01(t / 0.07f), 1f);
            Collider2D hit = Physics2D.OverlapBox((Vector2)transform.position + Vector2.up * size.y * 0.5f, size, 0f, playerLayers);
            PlayerHealth him = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
            if (him != null) him.TakeDamage(damage, transform.position);
            yield return null;
        }
        mark.enabled = false;
        for (float t = 0f; t < 0.25f; t += Time.deltaTime) {
            column.localScale = new Vector3(1f - t * 2f, 1f - t / 0.25f, 1f);
            yield return null;
        }
        Destroy(gameObject);
    }
}

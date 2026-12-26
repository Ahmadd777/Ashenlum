using System.Collections;
using UnityEngine;

// Strike it and the water goes. There is one on every pole of the drowned street; the greatest hangs in the tower.
public class StreetBell : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer picture;
    [Tooltip("At rest, to the left, to the right")] [SerializeField] private Sprite[] swings;
    [Tooltip("So many seconds more than a small one")] [SerializeField] private float longer;
    [SerializeField] private float again = 0.5f;

    private float struck = -9f;

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (Time.time < struck + again) return false;
        struck = Time.time;
        Tide.Ring(longer);
        SoundManager.PlayFrom(SoundId.BellToll, transform.position);
        LightFlash.Ring(transform.position, longer > 0f ? 9f : 4.5f, 0.5f, new Color(1f, 0.86f, 0.5f));
        StopAllCoroutines();
        StartCoroutine(Swing(attackerPos.x < transform.position.x ? 1 : -1));
        return false;
    }

    private IEnumerator Swing(int way) {
        for (float t = 0f; t < 3.2f; t += Time.deltaTime) {
            float far = Mathf.Sin(t * 9f) * Mathf.Exp(-t * 0.9f) * way;
            picture.sprite = far > 0.28f ? swings[2] : far < -0.28f ? swings[1] : swings[0];
            yield return null;
        }
        picture.sprite = swings[0];
    }
}

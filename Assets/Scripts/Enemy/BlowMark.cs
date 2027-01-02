using UnityEngine;

// Who hit me? The creature whose blow landed glows orange for a moment and stands in front of everybody, through the pause of the hit as well.
// White stays for its own wounds.
public class BlowMark : MonoBehaviour {
    private const float Lasts = 0.12f;
    private const int Front = 30;
    // Not whole, or the drawing is lost and only a blot is left.
    private const float Strong = 0.8f;
    private static readonly int Amount = Shader.PropertyToID("_BlowAmount");

    private SpriteRenderer picture;
    private int order;
    private float until;

    public static void On(SpriteRenderer picture) {
        if (picture == null) return;
        if (!picture.TryGetComponent(out BlowMark mark)) mark = picture.gameObject.AddComponent<BlowMark>();
        mark.picture = picture;
        // Struck again while it still glows: the order from before is already kept.
        if (!mark.enabled || mark.until <= 0f) mark.order = picture.sortingOrder;
        mark.until = Time.unscaledTime + Lasts;
        mark.enabled = true;
        picture.sortingOrder = Front;
        if (picture.material.HasProperty(Amount)) picture.material.SetFloat(Amount, Strong);
    }

    private void Update() {
        if (Time.unscaledTime >= until) enabled = false;
    }

    private void OnDisable() {
        if (picture == null || until <= 0f) return;
        until = 0f;
        picture.sortingOrder = order;
        if (picture.material.HasProperty(Amount)) picture.material.SetFloat(Amount, 0f);
    }
}

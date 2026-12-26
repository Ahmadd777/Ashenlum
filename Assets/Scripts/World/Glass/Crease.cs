using UnityEngine;

// The fold behind her shoulder. Her feathers lie over it like a floor; when she has breathed in they draw back, and whoever stands there
// falls in under her wing. From below he comes up through it at any time.
public class Crease : MonoBehaviour {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private Collider2D floor;
    [SerializeField] private Sprite shut, stirs, open;
    [Tooltip("How far she has breathed in when it stirs, opens, and shuts again")] [SerializeField] private float stirsAt = 0.12f, opensAt = 0.6f, shutsAt = 0.35f;

    private float before;
    private bool isOpen;

    private void FixedUpdate() {
        float now = Sleeper.Breath;
        bool rising = now > before;
        if (!isOpen && rising && now >= opensAt) Set(true);
        else if (isOpen && !rising && now <= shutsAt) Set(false);
        before = now;
        // It trembles before it opens: he can still walk off.
        look.sprite = isOpen ? open : rising && now > stirsAt && Mathf.Repeat(Time.time, 0.2f) < 0.12f ? stirs : shut;
    }

    private void Set(bool to) {
        isOpen = to;
        floor.enabled = !to;
    }
}

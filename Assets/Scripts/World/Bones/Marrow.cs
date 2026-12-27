using System.Collections;
using UnityEngine;

// A knot of marrow that still glows. Struck, the bone remembers how to move: a rib folds down to stand on. The big ones feed the fire as well.
public class Marrow : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite[] glows;
    [SerializeField] private Sprite dead;
    [Tooltip("The fire rises to here. 0 = it does not notice")] [SerializeField] private float feeds;
    [SerializeField] private Transform rib;
    [SerializeField] private Collider2D ribGround;
    [SerializeField] private float falls = 0.32f;

    public bool Woken => woken;

    private bool woken;

    private void Update() { if (!woken) picture.sprite = glows[(int)(Time.time * 5f) % glows.Length]; }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (woken) return false;
        woken = true;
        picture.sprite = dead;
        IceBits.At(transform.position, feeds > 0f ? 18 : 9, 0.6f, 7f, IceBits.Hot);
        SoundManager.PlayFrom(SoundId.BellToll, transform.position);
        LightFlash.Ring(transform.position, 4f, 0.4f, new Color(1f, 0.6f, 0.25f));
        if (feeds > 0f && RisingFire.Now != null) RisingFire.Now.Feed(feeds);
        if (rib != null) StartCoroutine(Fold());
        return false;
    }

    private IEnumerator Fold() {
        float from = Mathf.DeltaAngle(0f, rib.localEulerAngles.z);
        for (float t = 0f; t < falls; t += Time.deltaTime) {
            float k = t / falls;
            rib.localEulerAngles = new Vector3(0f, 0f, from * (1f - k * k));
            yield return null;
        }
        rib.localEulerAngles = Vector3.zero;
        ribGround.enabled = true;
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.15f, 1.4f, 2f);
    }
}

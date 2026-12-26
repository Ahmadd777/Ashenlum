using System.Collections;
using UnityEngine;

// The bell over the square, while she who lives there is awake: it goes up out of reach on its chain and comes down when he has lasted long enough.
public class ChainBell : MonoBehaviour {
    [SerializeField] private Transform bell;
    [SerializeField] private Collider2D sound;
    [SerializeField] private SpriteRenderer chain;
    [SerializeField] private float away = 8.5f, upTime = 1.1f, downTime = 1.3f;

    private Vector3 home;

    public bool Low { get; private set; } = true;

    private void Awake() {
        home = bell.position;
        chain.enabled = false;
    }

    public void Up() { if (Low) Go(false); }
    public void Down() { if (!Low) Go(true); }

    private void Go(bool low) {
        Low = low;
        chain.enabled = true;
        StopAllCoroutines();
        StartCoroutine(Ride(low ? home : home + Vector3.up * away, low ? downTime : upTime));
    }

    private IEnumerator Ride(Vector3 to, float time) {
        sound.enabled = false;
        Vector3 from = bell.position;
        SoundManager.PlayFrom(SoundId.Clang, home);
        for (float t = 0f; t < 1f; t += Time.deltaTime / time) {
            Vector3 p = Vector3.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t));
            // Link by link.
            p.y = Mathf.Round(p.y * 4f) / 4f;
            bell.position = p;
            yield return null;
        }
        bell.position = to;
        if (!Low) yield break;
        sound.enabled = true;
        SoundManager.PlayFrom(SoundId.Clang, home);
        // Now. Nobody should have to find out by looking up.
        for (int i = 0; i < 3 && Low; i++) {
            LightFlash.Ring(home + Vector3.down * 1.2f, 2.4f + i * 0.8f, 0.25f, new Color(1f, 0.86f, 0.5f));
            yield return new WaitForSeconds(0.25f);
        }
    }
}

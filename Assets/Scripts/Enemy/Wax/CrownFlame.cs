using System.Collections;
using UnityEngine;

// A flame out of the King's crown. He throws it and has to come and fetch it. Struck, it goes out, and that hurts him more than any blow.
public class CrownFlame : MonoBehaviour, IDamageable {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private EnemyHitbox burns;
    [SerializeField] private float flies = 0.75f, high = 5f;

    public bool Lies { get; private set; }
    public bool Out { get; private set; }

    private SinkingHall hall;

    public void Throw(Vector2 from, float x, SinkingHall on) {
        hall = on;
        StartCoroutine(Fly(from, x));
    }

    private IEnumerator Fly(Vector2 from, float x) {
        for (float t = 0f; t < flies; t += Time.deltaTime) {
            float k = t / flies;
            transform.position = new Vector3(Mathf.Lerp(from.x, x, k), Mathf.Lerp(from.y, hall.Top, k) + high * 4f * k * (1f - k), 0f);
            yield return null;
        }
        Lies = true;
        SoundManager.PlayFrom(SoundId.Ignite, transform.position);
        IceBits.At(new Vector2(x, hall.Top + 0.3f), 8, 1f, 6f, IceBits.Hot);
    }

    private void Update() {
        picture.sprite = frames[(int)(Time.time * 10f) % frames.Length];
        if (Lies) transform.position = new Vector3(transform.position.x, hall.Top, 0f);
    }

    public bool TakeDamage(int damage, Vector2 from) {
        if (!Lies || Out) return false;
        Out = true;
        SoundManager.PlayFrom(SoundId.LampOut, transform.position);
        IceBits.At((Vector2)transform.position + Vector2.up * 0.6f, 12, 0.7f, 7f, IceBits.Hot);
        picture.enabled = false;
        burns.gameObject.SetActive(false);
        return true;
    }
}

using System.Collections;
using UnityEngine;

// One letter of a word that is true. The first blow cracks it, so he sees that it can be done.
public class RedLetter : MonoBehaviour, IDamageable {
    private RedWord word;
    private Sprite broken;
    private int left, all;
    private float safe, shaken;
    private Vector3 home;
    private bool gone;

    public SpriteRenderer Look { get; private set; }
    public int Place { get; private set; }
    public char Sign { get; private set; }
    public Vector2 Middle => GetComponent<BoxCollider2D>().bounds.center;

    public void Begin(RedWord of, SpriteRenderer look, Sprite cracked, int takes, int place, char sign) {
        word = of;
        Look = look;
        broken = cracked;
        left = all = takes;
        Place = place;
        Sign = sign;
        home = transform.position;
    }

    private void Update() {
        if (gone) return;
        shaken -= Time.deltaTime;
        // Wet ink does not hold quite still, and what was struck trembles.
        float y = Mathf.Sin(Time.time * 2.4f + Place * 0.9f) * 0.09f, x = shaken > 0f ? (Mathf.Repeat(shaken, 0.08f) < 0.04f ? 0.16f : -0.16f) : 0f;
        transform.position = new Vector3(Mathf.Round((home.x + x) * 16f) / 16f, Mathf.Round((home.y + y) * 16f) / 16f, 0f);
        Look.color = shaken > 0.12f ? new Color(1f, 0.86f, 0.6f) : Color.white;
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (gone || Time.time < safe) return false;
        safe = Time.time + 0.1f;
        left -= damage;
        shaken = 0.2f;
        if (left > 0) {
            Look.sprite = broken;
            SoundManager.PlayFrom(SoundId.HitDealt, transform.position);
            return false;
        }
        word.Off(this);
        Falls();
        return true;
    }

    public void Falls() {
        if (gone) return;
        gone = true;
        GetComponent<BoxCollider2D>().enabled = false;
        StartCoroutine(Fall());
    }

    private IEnumerator Fall() {
        Look.sprite = broken;
        Look.color = Color.white;
        Vector3 at = transform.position;
        Vector2 v = new(Random.Range(-5f, 5f), Random.Range(5f, 9f));
        for (float t = 0f; t < 1f; t += Time.deltaTime) {
            v.y -= 34f * Time.deltaTime;
            at += (Vector3)v * Time.deltaTime;
            transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);
            Look.color = new Color(1f, 1f, 1f, Mathf.Clamp01((1f - t) / 0.3f));
            yield return null;
        }
        Destroy(gameObject);
    }
}

using System.Collections;
using UnityEngine;

// A feather with a wet point. Along the line it only flies past. From above it first shows where, and then it sticks there a moment and hurts nobody.
public class InkQuill : MonoBehaviour {
    [SerializeField] private SpriteRenderer look, mark;
    [SerializeField] private EnemyHitbox hit;
    [SerializeField] private LayerMask groundLayers;
    [SerializeField] private float falls = 38f, sticks = 0.55f, length = 1.6f;

    private Vector2 speed;
    private float left = -1f;

    public void Fly(Vector2 at, float across, float seconds) {
        transform.position = at;
        speed = new Vector2(across, 0f);
        left = seconds;
        look.flipX = across < 0f;
        mark.enabled = false;
        hit.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.BookThrow, at);
    }

    // The lines of this book carry it as well: under a line one is dry.
    public void Fall(float x, float from, float warns) => StartCoroutine(Falls(x, from, warns));

    private void Update() {
        if (left < 0f) return;
        left -= Time.deltaTime;
        transform.position += (Vector3)speed * Time.deltaTime;
        if (left < 0f) Destroy(gameObject);
    }

    private IEnumerator Falls(float x, float from, float warns) {
        transform.position = new Vector3(x, from, 0f);
        look.transform.localRotation = Quaternion.Euler(0f, 0f, -90f);
        look.enabled = false;
        hit.gameObject.SetActive(false);
        mark.enabled = true;
        float foot = from - 30f;
        for (float t = 0f; t < warns; t += Time.deltaTime) {
            foot = Under(x, from);
            mark.transform.position = new Vector3(x, foot, 0f);
            mark.color = new Color(1f, 1f, 1f, Mathf.Repeat(t, 0.16f) < 0.1f ? 1f : 0.35f);
            yield return null;
        }
        look.enabled = true;
        hit.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.BookThrow, new Vector2(x, foot));
        float y = from;
        while (y > foot + length) { y -= falls * Time.deltaTime; transform.position = new Vector3(x, Mathf.Max(y, foot + length), 0f); yield return null; }
        mark.enabled = false;
        hit.gameObject.SetActive(false);
        SoundManager.PlayFrom(SoundId.HitDealt, transform.position);
        for (float t = 0f; t < sticks; t += Time.deltaTime) { look.color = new Color(1f, 1f, 1f, Mathf.Clamp01((sticks - t) / 0.2f)); yield return null; }
        Destroy(gameObject);
    }

    private float Under(float x, float from) {
        RaycastHit2D g = Physics2D.Raycast(new Vector2(x, from), Vector2.down, 40f, groundLayers);
        return g ? g.point.y : from - 30f;
    }
}

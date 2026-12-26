using System.Collections;
using UnityEngine;

// A pane that lies loose in its frame, high up. It carries him for half a second, and then it does not. It is whole again when he has
// had time to walk back round, never while he is inside it.
public class LoosePane : MonoBehaviour, IRespawnReset {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private Collider2D floor;
    [SerializeField] private Sprite whole, cracked, gone, shard;
    [SerializeField] private float holds = 0.5f, away = 4f;
    [SerializeField] private int shards = 9;

    private const float Dot = 1f / PixelWorld.DotsPerUnit;

    private Vector3 home;
    private bool busy;

    private void Awake() => home = look.transform.localPosition;

    public void ResetForRespawn() {
        StopAllCoroutines();
        Mend();
    }

    private void OnCollisionStay2D(Collision2D c) {
        if (busy || !c.collider.CompareTag("Player") || c.collider.bounds.min.y < floor.bounds.max.y - 0.1f) return;
        StartCoroutine(Break());
    }

    private IEnumerator Break() {
        busy = true;
        look.sprite = cracked;
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        for (float t = 0f; t < holds; t += Time.deltaTime) {
            look.transform.localPosition = home + new Vector3(0f, Mathf.Repeat(t, 0.1f) < 0.05f ? -Dot : 0f, 0f);
            yield return null;
        }
        look.transform.localPosition = home;
        LifeScrap.Burst(look, transform.position, shards, 1f, shard);
        SoundManager.PlayFrom(SoundId.HitDealt, transform.position);
        look.sprite = gone;
        floor.enabled = false;
        yield return new WaitForSeconds(away);
        var room = new Vector2(5f, 3f);
        while (Physics2D.OverlapBox((Vector2)transform.position, room, 0f, LayerMask.GetMask("Player")) != null) yield return null;
        Mend();
    }

    private void Mend() {
        busy = false;
        floor.enabled = true;
        look.sprite = whole;
        look.transform.localPosition = home;
    }
}

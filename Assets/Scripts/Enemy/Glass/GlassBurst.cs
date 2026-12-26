using System.Collections;
using UnityEngine;

// What is left of a glass moth. It hangs there cracked, shines once, and flies apart.
public class GlassBurst : MonoBehaviour {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private Sprite[] cracks;
    [SerializeField] private Sprite shard;
    [SerializeField] private float waits = 0.42f, radius = 2.1f;
    [SerializeField] private int damage = 8, shards = 12;
    [SerializeField] private LayerMask playerLayers;

    public void Turn(int facing) => look.flipX = facing < 0;

    private IEnumerator Start() {
        Vector3 at = transform.position;
        for (float t = 0f; t < waits; t += Time.deltaTime) {
            look.sprite = cracks[t < waits * 0.55f ? 0 : 1];
            transform.position = at + new Vector3(Mathf.Repeat(t, 0.08f) < 0.04f ? 0.0625f : -0.0625f, 0f, 0f);
            yield return null;
        }
        LifeScrap.Burst(look, at, shards, 1f, shard);
        SoundManager.PlayFrom(SoundId.Clang, at);
        Collider2D hit = Physics2D.OverlapCircle(at, radius, playerLayers);
        PlayerHealth him = hit != null ? hit.GetComponentInParent<PlayerHealth>() : null;
        if (him != null) him.TakeDamage(damage, at);
        Destroy(gameObject);
    }
}

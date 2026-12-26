using System.Collections;
using UnityEngine;

// Three that were never fed. One of them swallows, swells up and sinks; then its egg comes down where he stands. An egg that is struck goes home.
public class EggNestAI : Foe {
    [SerializeField] private SkyEgg eggPrefab;
    [SerializeField] private EnemyHealth health;
    [SerializeField] private float tells = 0.8f, between = 1f, flight = 1.05f, gravity = 26f;
    [SerializeField] private float[] mouths = { -1.1f, 0.1f, 1.2f };

    protected override IEnumerator Live() {
        yield return null;
        int last = -1;
        while (true) {
            clips.Play("idle");
            while (!Sees(sight)) yield return null;
            clips.Play("wake", 0.6f);
            SoundManager.PlayFrom(SoundId.BirdScream, transform.position);
            yield return new WaitForSeconds(0.7f);
            while (Sees(sight + 3f)) {
                int i = Random.Range(0, 3);
                if (i == last) i = (i + 1) % 3;
                last = i;
                clips.Play("tell" + i, tells);
                SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
                yield return new WaitForSeconds(tells);
                clips.Play("spit" + i, 0.24f);
                SoundManager.PlayFrom(SoundId.LampSpit, transform.position);
                Spit((Vector2)transform.position + new Vector2(mouths[i], 2.6f));
                yield return new WaitForSeconds(between);
            }
        }
    }

    private void Spit(Vector2 from) {
        if (player == null) return;
        // To where he will be if he goes on like this, half of it.
        Vector2 to = (Vector2)player.position + new Vector2(player.GetComponentInParent<Rigidbody2D>().linearVelocity.x * flight * 0.5f, 0f);
        RaycastHit2D ground = Physics2D.Raycast(to + Vector2.up * 0.5f, Vector2.down, 9f, groundLayers);
        float floor = ground ? ground.point.y : to.y - 8f;
        Vector2 d = new Vector2(to.x, floor) - from;
        Instantiate(eggPrefab, from, Quaternion.identity).Launch(new Vector2(d.x / flight, (d.y + 0.5f * gravity * flight * flight) / flight), gravity, health, floor, ground, to.x);
    }
}

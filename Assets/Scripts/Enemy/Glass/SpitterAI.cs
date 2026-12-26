using System.Collections;
using UnityEngine;

// Too fat to leave the nest. Its cheeks fill, and a seed comes down where he stands: one place is never good for long. Struck in the
// air the seed goes back to where it came from.
public class SpitterAI : Foe {
    [SerializeField] private SpatSeed seedPrefab;
    [SerializeField] private Transform mouth;
    [SerializeField] private float tellTime = 0.9f, emptyTime = 1.2f, restTime = 0.7f;
    [SerializeField] private float pull = 30f, throwSpeed = 13f;

    // It hears him. A feather or a gallery between them hides nobody: the seed goes up through it.
    // But never from outside the picture: from high above him he sees it, from far below he does not.
    private bool Hears {
        get {
            if (player == null) return false;
            Vector2 to = player.position - transform.position;
            return Mathf.Abs(to.x) < sight && to.y < 6.5f && to.y > -12f;
        }
    }

    protected override IEnumerator Live() {
        yield return new WaitForSeconds(Random.Range(0.1f, 0.6f));
        while (true) {
            clips.Play("sit");
            if (!Hears) { yield return new WaitForSeconds(0.2f); continue; }
            Face();
            clips.Play("tell", tellTime);
            yield return new WaitForSeconds(tellTime);
            if (player == null) continue;
            clips.Play("spit", 0.2f);
            SoundManager.PlayFrom(SoundId.EnemyShot, transform.position);
            Vector2 way = player.position - mouth.position;
            float t = Mathf.Clamp(way.magnitude / throwSpeed, 0.6f, 1.2f);
            Instantiate(seedPrefab, mouth.position, Quaternion.identity).Launch(new Vector2(way.x / t, way.y / t + 0.5f * pull * t), pull, transform);
            yield return new WaitForSeconds(0.2f);
            clips.Play("empty");
            yield return new WaitForSeconds(emptyTime);
            clips.Play("sit");
            yield return new WaitForSeconds(restTime);
        }
    }
}

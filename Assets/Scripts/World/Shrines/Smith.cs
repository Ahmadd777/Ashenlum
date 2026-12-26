using System.Collections;
using UnityEngine;

// Breathes, and now and then remembers what the anvil is for.
public class Smith : MonoBehaviour {
    [SerializeField] private SpriteClips clips;
    [SerializeField] private Vector2 rest = new Vector2(2.5f, 5f);
    [SerializeField] private float blow = 0.72f;
    [SerializeField] private float hears = 22f;

    private IEnumerator Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        while (true) {
            clips.Play("idle");
            yield return new WaitForSeconds(Random.Range(rest.x, rest.y));
            for (int i = Random.Range(1, 4); i > 0; i--) {
                if (UIState.Busy) break;
                // In the engine even he works on the beat: up on one blow, down on the next.
                if (Beat.Runs) { yield return Beat.Wait(1); blow = Beat.Seconds * 2f; }
                clips.Play("work", blow);
                yield return new WaitForSeconds(blow * 0.5f);
                if (p != null && Vector2.Distance(p.transform.position, transform.position) < hears) SoundManager.PlayFrom(SoundId.Temper, transform.position);
                yield return new WaitForSeconds(blow * 0.5f);
            }
        }
    }
}

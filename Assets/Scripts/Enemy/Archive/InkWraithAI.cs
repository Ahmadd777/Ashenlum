using System.Collections;
using UnityEngine;

// A spill of ink that follows him in the dark. It cannot cross lamplight. Under his feet it stops,
// gathers, and reaches up; for as long as it stands there it can be cut. Light it where it lies and
// it has to stand up at once.
public class InkWraithAI : Foe {
    [Header("Ink")]
    [SerializeField] private EnemyHitbox grasp;
    [SerializeField] private Collider2D solid;
    [SerializeField] private float crawl = 8.5f;
    [SerializeField] private float gatherTime = 0.55f;
    [SerializeField] private float standTime = 1.7f;
    [SerializeField] private float burntTime = 2.8f;

    protected override void Quiet() {
        grasp.gameObject.SetActive(false);
        // Ink runs under his feet. A body that shoves him would never get there.
        solid.excludeLayers = LayerMask.GetMask("Player");
        Lie(true);
    }

    // Lying down there is nothing to hit. The body stays, or it would fall through the floor.
    private void Lie(bool down) => gameObject.layer = down ? LayerMask.NameToLayer("Ignore Raycast") : LayerMask.NameToLayer("Enemy");

    protected override IEnumerator Live() {
        var step = new WaitForFixedUpdate();
        while (true) {
            Lie(true);
            clips.Play("puddle");
            float hunting = 0f;
            bool burnt = false;
            while (true) {
                if (OilLamp.InLight(transform.position)) { burnt = true; break; }
                bool sees = Sees(sight);
                if (sees) {
                    Face();
                    hunting += Time.fixedDeltaTime;
                    if (Gap < 0.8f && hunting > 0.6f && Mathf.Abs(player.position.y - transform.position.y) < 5f) break;
                }
                else if (Mathf.Abs(home.x - transform.position.x) > 1f) Face(home.x < transform.position.x ? -1 : 1);
                bool go = (sees ? Gap > 0.4f : Mathf.Abs(home.x - transform.position.x) > 1f) && Ahead(0.8f)
                          && !OilLamp.InLight((Vector2)transform.position + Vector2.right * (facing * 0.6f));
                Slide(go ? sees ? crawl : crawl * 0.4f : 0f);
                yield return step;
            }

            Slide(0f);
            clips.Play("gather", burnt ? 0.15f : gatherTime);
            SoundManager.PlayFrom(SoundId.WraithRise, transform.position);
            yield return new WaitForSeconds(burnt ? 0.15f : gatherTime);

            Lie(false);
            clips.Play("rise", 0.12f);
            if (!burnt) {
                grasp.gameObject.SetActive(true);
                SoundManager.PlayFrom(SoundId.WraithGrasp, transform.position);
            }
            yield return new WaitForSeconds(0.22f);
            grasp.gameObject.SetActive(false);

            clips.Play("stand");
            yield return new WaitForSeconds(burnt ? burntTime : standTime);
            clips.Play("sink", 0.35f);
            yield return new WaitForSeconds(0.35f);
        }
    }
}

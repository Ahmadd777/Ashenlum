using System.Collections;
using UnityEngine;

// A knight who walked into the lake and kept walking. Nothing gets past his shield, so he has to be
// made to drop it: he does, for a moment, after every charge. He turns slowly.
public class DrownedKnightAI : Foe, IArmoured {
    [Header("Lance")]
    [SerializeField] private EnemyHitbox lance;
    [SerializeField] private float walk = 2.8f;
    [SerializeField] private float range = 8f;
    [SerializeField] private float drawTime = 0.75f;
    [SerializeField] private float chargeSpeed = 19f;
    [SerializeField] private float chargeTime = 0.5f;
    [SerializeField] private float spentTime = 1.5f;
    [SerializeField] private float turnTime = 0.55f;

    private bool guarded = true;

    protected override void Quiet() {
        guarded = true;
        lance.gameObject.SetActive(false);
    }

    public int Soak(int damage, Vector2 attackerPos) {
        bool front = (attackerPos.x - transform.position.x) * facing > 0f;
        if (!guarded || !front) return damage;
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        return 0;
    }

    protected override IEnumerator Live() {
        var step = new WaitForFixedUpdate();
        Face(facing);
        while (true) {
            guarded = true;
            clips.Play("walk");
            // Pacing his few steps while nobody is there.
            while (!Sees(sight)) {
                if ((transform.position.x - home.x) * facing > 3f || !Ahead(1.4f)) { Slide(0f); yield return new WaitForSeconds(0.6f); Face(-facing); }
                Slide(walk * 0.6f);
                yield return step;
            }

            if ((player.position.x - transform.position.x) * facing < 0f) {
                Slide(0f);
                clips.Play("turn", turnTime);
                yield return new WaitForSeconds(turnTime);
                Face();
                continue;
            }
            if (Gap > range) { Slide(Ahead(1.4f) ? walk : 0f); yield return step; continue; }

            Slide(0f);
            clips.Play("draw", drawTime * 0.7f);
            SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
            yield return new WaitForSeconds(drawTime);
            clips.Play("charge");
            lance.gameObject.SetActive(true);
            SoundManager.PlayFrom(SoundId.KnightLunge, transform.position);
            for (float t = 0f; t < chargeTime; t += Time.fixedDeltaTime) { Slide(Ahead(1.4f) ? chargeSpeed : 0f); yield return step; }
            Slide(0f);
            lance.gameObject.SetActive(false);
            guarded = false;
            clips.Play("spent", 0.3f);
            yield return new WaitForSeconds(spentTime);
        }
    }
}

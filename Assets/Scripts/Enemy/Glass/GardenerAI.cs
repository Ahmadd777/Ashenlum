using System.Collections;
using UnityEngine;

// Keeps the sleeper tidy. Whatever sticks out is cut, and he sticks out: low, long and along the ground, so the answer is a jump.
// A step grown from a seed is cut as well, and whoever stands on it comes down. After every cut the shears are jammed for a while.
public class GardenerAI : Foe {
    [Header("Shears")]
    [SerializeField] private EnemyHitbox shears;
    [SerializeField] private float reach = 6.2f;
    [SerializeField] private float tellTime = 0.8f, stuckTime = 1.3f, restTime = 0.35f;
    [SerializeField] private float lungeSpeed = 24f, lungeTime = 0.13f, cutsFor = 0.17f;

    [Header("Round")]
    [SerializeField] private float walk = 3f;
    [SerializeField] private float beat = 7f;
    [Tooltip("How far away it notices a step that was not there before")] [SerializeField] private float tidy = 11f;
    [SerializeField] private float stalkReach = 3f;

    private readonly WaitForFixedUpdate step = new();

    protected override void Quiet() => shears.gameObject.SetActive(false);

    protected override IEnumerator Live() {
        yield return null;
        while (true) {
            SeedPod weed = SeedPod.Nearest(transform.position, tidy);
            bool sees = Sees(sight);
            if (weed != null && (!sees || Gap > reach || On(weed))) yield return Tidy(weed);
            else if (sees && Gap <= reach) { Face(); yield return Cut(); }
            else if (sees) { Face(); yield return Go(walk * 1.5f); }
            else yield return Round();
        }
    }

    private bool On(SeedPod p) => Mathf.Abs(player.position.x - p.transform.position.x) < 1.6f;

    // One step of the way, and then it looks again.
    private IEnumerator Go(float speed) {
        if (!Ahead(1.3f)) { clips.Play("idle"); Slide(0f); yield return new WaitForSeconds(0.15f); yield break; }
        clips.Play("walk");
        for (float t = 0f; t < 0.12f; t += Time.fixedDeltaTime) { Slide(speed); yield return step; }
    }

    private IEnumerator Round() {
        if (!Ahead(1.3f) || (transform.position.x - home.x) * facing > beat) {
            Slide(0f);
            clips.Play("idle");
            yield return new WaitForSeconds(1.1f);
            Face(-facing);
        }
        yield return Go(walk);
    }

    private IEnumerator Tidy(SeedPod weed) {
        float off = weed.transform.position.x - transform.position.x;
        Face(off < 0f ? -1 : 1);
        if (Mathf.Abs(off) > stalkReach) { yield return Go(walk * 1.5f); yield break; }
        yield return Cut();
    }

    private IEnumerator Cut() {
        Slide(0f);
        clips.Play("tell", tellTime);
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        yield return new WaitForSeconds(tellTime);
        clips.Play("snip", 0.12f);
        shears.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.EnemyDive, transform.position);
        for (float t = 0f; t < cutsFor; t += Time.fixedDeltaTime) {
            Slide(t < lungeTime && Ahead(1f) ? lungeSpeed : 0f);
            yield return step;
        }
        Slide(0f);
        shears.gameObject.SetActive(false);
        SeedPod weed = SeedPod.Nearest(transform.position + Vector3.right * (facing * 2f), stalkReach);
        if (weed != null) weed.Cut();
        clips.Play("stuck");
        yield return new WaitForSeconds(stuckTime);
        clips.Play("idle");
        yield return new WaitForSeconds(restTime);
    }
}

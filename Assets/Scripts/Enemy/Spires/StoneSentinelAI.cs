using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A statue like all the others, until he is close. It lifts pieces of its own tower and throws them
// where he stands. Every second throw opens its chest: that is the time to be near it, and being
// near it is what makes it stamp.
public class StoneSentinelAI : Foe, IArmoured {
    [Header("Stone")]
    [SerializeField] private float wakes = 11f;
    [SerializeField] private EnemyHitbox stamp;
    [SerializeField] private WardenEmber stonePrefab;
    [SerializeField] private SpriteRenderer lifted;
    [SerializeField] private Light2D heart;

    [Header("Timing")]
    [SerializeField] private float liftTime = 0.85f;
    [SerializeField] private float flight = 0.95f;
    [SerializeField] private float stampRange = 4f;
    [SerializeField] private float stampTime = 0.6f;
    [SerializeField] private float openTime = 1.7f;

    private bool asleep = true, open;

    protected override void Quiet() {
        asleep = true;
        open = false;
        stamp.gameObject.SetActive(false);
        lifted.enabled = false;
        heart.intensity = 0f;
    }

    public int Soak(int damage, Vector2 attackerPos) {
        if (asleep) { asleep = false; return 0; }
        // Its shell takes half. Its open heart takes double.
        return open ? damage * 2 : Mathf.Max(1, damage / 2);
    }

    protected override IEnumerator Live() {
        clips.Play("sleep");
        while (asleep && !Sees(wakes)) yield return null;
        asleep = false;
        Face();
        SoundManager.PlayFrom(SoundId.SentinelWake, transform.position);
        Shake(0.4f, 1.2f);
        clips.Play("wake", 0.8f);
        for (float t = 0f; t < 0.9f; t += Time.deltaTime) { heart.intensity = t * 1.2f; yield return null; }

        int blows = 0;
        while (true) {
            clips.Play("idle");
            while (!Sees(sight)) yield return null;
            Face();
            yield return new WaitForSeconds(0.45f);
            if (Gap < stampRange) yield return Stamp();
            else yield return Throw();
            if (++blows % 2 != 0) continue;

            open = true;
            heart.intensity = 4f;
            clips.Play("open", 0.3f);
            yield return new WaitForSeconds(openTime);
            heart.intensity = 1.1f;
            open = false;
        }
    }

    private IEnumerator Throw() {
        clips.Play("lift", liftTime * 0.8f);
        lifted.enabled = true;
        for (float t = 0f; t < liftTime; t += Time.deltaTime) {
            float k = Mathf.SmoothStep(0f, 1f, t / liftTime);
            lifted.transform.localPosition = new Vector3(1.6f - 1.4f * k, 0.3f + 4.6f * k, 0f);
            lifted.transform.localRotation = Quaternion.Euler(0f, 0f, 140f * k);
            yield return null;
        }
        lifted.enabled = false;
        clips.Play("throw", 0.3f);
        SoundManager.PlayFrom(SoundId.SentinelThrow, transform.position);
        // To the floor under him, wherever that is.
        RaycastHit2D floor = Physics2D.Raycast(player.position, Vector2.down, 14f, groundLayers);
        Instantiate(stonePrefab, lifted.transform.position, Quaternion.identity).Launch(floor ? floor.point : (Vector2)player.position, flight);
        yield return new WaitForSeconds(0.7f);
    }

    private IEnumerator Stamp() {
        clips.Play("raise", stampTime * 0.7f);
        yield return new WaitForSeconds(stampTime);
        clips.Play("stamp", 0.25f);
        stamp.gameObject.SetActive(true);
        SoundManager.PlayFrom(SoundId.GolemSlam, transform.position);
        Shake(0.2f, 1.4f);
        yield return new WaitForSeconds(0.13f);
        stamp.gameObject.SetActive(false);
        yield return new WaitForSeconds(0.75f);
    }
}

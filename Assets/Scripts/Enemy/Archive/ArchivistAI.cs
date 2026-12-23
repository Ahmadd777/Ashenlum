using System.Collections;
using UnityEngine;

// The Archivist keeps the dark tidy. A lamp the player lit is a mistake to be corrected, and it goes
// to correct it before anything else. Behind its open book nothing in front can touch it.
public class ArchivistAI : Foe, IArmoured {
    [Header("Weapons")]
    [SerializeField] private Shard quillPrefab;
    [SerializeField] private Transform quillFrom;
    [SerializeField] private EnemyHitbox staff;

    [Header("Timing")]
    [SerializeField] private float walk = 4.2f;
    [SerializeField] private float lampRange = 13f;
    [SerializeField] private float readTime = 0.9f;
    [SerializeField] private float quillSpeed = 17f;
    [SerializeField] private float openTime = 1.2f;
    [SerializeField] private float staffRange = 3.4f;

    private bool reading;

    protected override void Quiet() {
        reading = false;
        staff.gameObject.SetActive(false);
    }

    public int Soak(int damage, Vector2 attackerPos) {
        bool front = (attackerPos.x - transform.position.x) * facing > 0f;
        if (!reading || !front) return damage;
        SoundManager.PlayFrom(SoundId.Clang, transform.position);
        return 0;
    }

    protected override IEnumerator Live() {
        while (true) {
            clips.Play("idle");
            Slide(0f);
            OilLamp lamp = OilLamp.Nearest(transform.position, lampRange);
            if (lamp != null && (!Sees(sight) || Gap > 5f)) { yield return PutOut(lamp); continue; }
            if (!Sees(sight)) { yield return new WaitForSeconds(0.2f); continue; }

            Face();
            yield return new WaitForSeconds(0.3f);
            if (Gap < staffRange) yield return Strike();
            else yield return Read();
        }
    }

    private IEnumerator PutOut(OilLamp lamp) {
        var step = new WaitForFixedUpdate();
        clips.Play("walk");
        for (float t = 0f; t < 5f && lamp != null && lamp.Lit && Mathf.Abs(lamp.transform.position.x - transform.position.x) > 2f; t += Time.fixedDeltaTime) {
            Face(lamp.transform.position.x < transform.position.x ? -1 : 1);
            // Standing in his way is an answer too.
            if (Sees(staffRange) || !Ahead(1.1f)) { Slide(0f); yield break; }
            Slide(walk);
            yield return step;
        }
        Slide(0f);
        if (lamp == null || !lamp.Lit || Mathf.Abs(lamp.transform.position.x - transform.position.x) > 2.4f) yield break;
        clips.Play("raise", 0.5f);
        SoundManager.PlayFrom(SoundId.ArchivistStaff, transform.position);
        yield return new WaitForSeconds(0.6f);
        clips.Play("strike", 0.2f);
        lamp.PutOut();
        yield return new WaitForSeconds(0.6f);
    }

    private IEnumerator Read() {
        reading = true;
        clips.Play("read", 0.3f);
        SoundManager.PlayFrom(SoundId.Paper, transform.position);
        yield return new WaitForSeconds(readTime);
        SoundManager.PlayFrom(SoundId.BookThrow, transform.position);
        Vector2 from = quillFrom.position, way = ((Vector2)player.position - from).normalized;
        if (way.x * facing < 0.2f) way = new Vector2(facing, 0f);
        for (int i = -1; i <= 1; i++) Instantiate(quillPrefab, from, Quaternion.identity).Launch(Quaternion.Euler(0f, 0f, i * 13f) * way * quillSpeed);
        yield return new WaitForSeconds(0.25f);
        reading = false;
        clips.Play("spent");
        yield return new WaitForSeconds(openTime);
    }

    private IEnumerator Strike() {
        clips.Play("raise", 0.4f);
        SoundManager.PlayFrom(SoundId.ArchivistStaff, transform.position);
        yield return new WaitForSeconds(0.5f);
        clips.Play("strike", 0.15f);
        staff.gameObject.SetActive(true);
        yield return new WaitForSeconds(0.13f);
        staff.gameObject.SetActive(false);
        clips.Play("spent");
        yield return new WaitForSeconds(0.9f);
    }
}

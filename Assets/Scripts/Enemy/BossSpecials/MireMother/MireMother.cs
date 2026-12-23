using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The Mire Mother: a marsh heron grown into a witch. She tests what the Mire taught.
//   Spear    neck drawn back, then the beak covers the ground ahead and sticks. Jump it, punish it.
//   Fan      one wing swept forward, five quills with gaps between them.
//   Lights   wisps leave the lantern. Strike one and it flies home and puts the lantern out:
//            she staggers, open to everything. Nothing else stops her.
//   Thorns   both wings thrown up, and the floor bubbles where it is about to bite. (phase 2)
//   Dive     she sinks, the bubbles follow you, stop, and she comes up beak first. (phase 2)
// Phase 3 takes the room's light away. What can hurt you still glows.
public class MireMother : MonoBehaviour {
    private enum Move { Spear, Fan, Lights, Thorns, Dive }

    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private Transform visual;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private MireMotherHealth health;
    [SerializeField] private BoxCollider2D hurtbox;
    [SerializeField] private EnemyHitbox contact;
    [SerializeField] private EnemyHitbox beak;
    [SerializeField] private EnemyHitbox beakUp;
    [SerializeField] private SpriteRenderer beakWarning;
    [SerializeField] private Light2D lantern;
    [SerializeField] private LumenDropper lumens;

    [Header("Arena")]
    [SerializeField] private Transform leftEdge;
    [SerializeField] private Transform rightEdge;

    [Header("What she throws")]
    [SerializeField] private MireQuill quillPrefab;
    [SerializeField] private MireReed reedPrefab;
    [SerializeField] private MireWisp wispPrefab;

    [Header("Phases (fraction of health)")]
    [SerializeField] private float phase2At = 0.66f;
    [SerializeField] private float phase3At = 0.33f;
    [SerializeField, Range(0f, 1f)] private float phase3Light = 0.3f;

    [Header("Rhythm, per phase")]
    [SerializeField] private float[] beat = { 0.7f, 0.5f, 0.35f };
    [SerializeField] private float[] windupScale = { 1f, 0.9f, 0.8f };

    [Header("Spear")]
    [SerializeField] private float coilTime = 0.85f;
    [SerializeField] private float thrustTime = 0.16f;
    [SerializeField] private float stuckTime = 1.3f;
    // Closer or further than this and she goes under to find a better place first.
    [SerializeField] private Vector2 spearDistance = new Vector2(3f, 7.5f);

    [Header("Fan")]
    [SerializeField] private float fanWindup = 0.75f;
    [SerializeField] private int quills = 5;
    [SerializeField] private float fanSpread = 58f;
    [SerializeField] private float fanRecovery = 0.9f;

    [Header("Lights")]
    [SerializeField] private float callTime = 0.9f;
    [SerializeField] private int[] wisps = { 1, 2, 2 };
    [SerializeField] private int wispDamageToHer = 6;
    [SerializeField] private float staggerTime = 2.8f;

    [Header("Thorns")]
    [SerializeField] private float thornWarning = 0.8f;
    [SerializeField] private float thornSpacing = 4.2f;
    [SerializeField] private float thornRecovery = 0.8f;

    [Header("Dive")]
    [SerializeField] private float sinkTime = 0.5f;
    [SerializeField] private float huntTime = 1.3f;
    [SerializeField] private float huntSpeed = 11f;
    [SerializeField] private float lockTime = 0.55f;
    [SerializeField] private float surgeRecovery = 1.2f;

    private static readonly Color MarshLight = new Color(0.85f, 0.96f, 0.42f);

    private readonly List<Move> bag = new();
    private Transform player;
    private Coroutine fight, act;
    private Move last;
    private bool under, staggered, struckALight;
    private int phase = 1, lightsCast, facing = 1;
    private Light2D room;
    private float roomLight, lanternLight;
    private Vector3 lanternHome;
    private MireReed trail;

    public System.Action OnDied;
    public bool Fighting => fight != null;
    public int Phase => phase;
    public string Doing { get; private set; } = "";
    public Vector2 LanternPosition => lantern.transform.position;

    private float Floor => leftEdge.position.y;
    private float Windup(float seconds) => seconds * windupScale[phase - 1];
    private float Inside(float x) => Mathf.Clamp(x, leftEdge.position.x + 3f, rightEdge.position.x - 3f);

    private void Awake() {
        lanternLight = lantern.intensity;
        lanternHome = lantern.transform.localPosition;
        health.OnDied += Die;

        foreach (Light2D l in FindObjectsByType<Light2D>(FindObjectsSortMode.None)) {
            if (l.lightType != Light2D.LightType.Global) continue;
            room = l;
            roomLight = l.intensity;
            break;
        }

        // Under the bog until somebody comes: the arena looks empty, and it is not.
        Submerge();
        Quiet();
    }

    private void OnDestroy() {
        if (health != null) health.OnDied -= Die;
        if (room != null) room.intensity = roomLight;
    }

    public void Begin() {
        if (Fighting || health.IsDead) return;
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        player = p.transform;
        fight = StartCoroutine(Fight());
    }

    // THE FIGHT

    private IEnumerator Fight() {
        yield return new WaitForSeconds(0.6f);
        yield return Rise((leftEdge.position.x + rightEdge.position.x) * 0.5f);
        clips.Play("call", 0.7f);
        Shake(0.8f, 2.2f);
        SoundManager.Play(SoundId.MotherCry);
        Toast.Show("The Mire Mother", 2.5f, MarshLight);
        yield return new WaitForSeconds(1.4f);

        while (true) {
            Quiet();
            clips.Play("idle");
            Face();

            int now = health.Normalized <= phase3At ? 3 : health.Normalized <= phase2At ? 2 : 1;
            if (now != phase) {
                phase = now;
                bag.Clear();
                yield return PhaseTurn();
            }
            yield return new WaitForSeconds(beat[phase - 1]);

            act = StartCoroutine(Do(Next()));
            while (act != null && !staggered) yield return null;
            if (!staggered) continue;

            if (act != null) StopCoroutine(act);
            act = null;
            yield return Stagger();
        }
    }

    private IEnumerator Do(Move move) {
        Doing = move.ToString();
        switch (move) {
            case Move.Spear:
                yield return Spear();
                // Later she pulls free and asks again: the second one is aimed where you fled.
                if (phase >= 2) yield return Spear();
                break;
            case Move.Fan: yield return Fan(); break;
            case Move.Lights: yield return Lights(); break;
            case Move.Thorns: yield return Thorns(); break;
            case Move.Dive:
                yield return Dive();
                if (phase == 3) yield return Thorns();
                break;
        }
        Doing = "";
        act = null;
    }

    // Every move once before any repeats, and never the same one twice running.
    private Move Next() {
        if (bag.Count == 0) {
            bag.AddRange(new[] { Move.Spear, Move.Fan, Move.Lights });
            if (phase >= 2) bag.AddRange(new[] { Move.Thorns, Move.Dive });
        }

        // The fight opens with the simplest question, and the light comes second.
        if (phase == 1 && lightsCast == 0) return Take(bag.Contains(Move.Spear) ? Move.Spear : Move.Lights);

        List<Move> choices = bag.FindAll(m => m != last && (m != Move.Lights || MireWisp.Alive == 0));
        return Take(choices.Count > 0 ? choices[Random.Range(0, choices.Count)] : Move.Spear);
    }

    private Move Take(Move move) {
        bag.Remove(move);
        last = move;
        return move;
    }

    // ATTACKS

    private IEnumerator Spear() {
        float distance = Mathf.Abs(player.position.x - transform.position.x);
        if (distance > spearDistance.y || distance < spearDistance.x) yield return Travel();
        Face();

        float coil = Windup(coilTime);
        clips.Play("coil", coil * 0.7f);
        for (float t = 0f; t < coil; t += Time.deltaTime) {
            Warn(t / coil);
            yield return null;
        }
        Warn(0f);

        clips.Play("thrust", thrustTime * 0.5f);
        beak.gameObject.SetActive(true);
        SoundManager.Play(SoundId.MotherSpear);
        yield return new WaitForSeconds(thrustTime);
        beak.gameObject.SetActive(false);
        Shake(0.2f, 1.6f);
        SoundManager.Play(SoundId.BossSlam);

        // Beak in the mud: the head is low and the whole neck can be hit.
        clips.Play("stuck");
        SetHurtbox(new Vector2(4f, 1.9f), new Vector2(8.4f, 3.8f));
        yield return new WaitForSeconds(phase >= 2 ? stuckTime * 0.75f : stuckTime);

        clips.Play("free", 0.25f);
        SetHurtbox();
        yield return new WaitForSeconds(0.25f);
        clips.Play("idle");
    }

    private IEnumerator Fan() {
        Face();
        float windup = Windup(fanWindup);
        clips.Play("fan", windup * 1.35f);
        yield return new WaitForSeconds(windup);

        SoundManager.Play(SoundId.BirdFeathers);
        Vector2 hand = (Vector2)transform.position + new Vector2(facing * 2.6f, 4.4f);
        float aim = Mathf.Atan2(player.position.y - hand.y, (player.position.x - hand.x) * facing) * Mathf.Rad2Deg;
        aim = Mathf.Clamp(aim, -50f, 10f);
        for (int i = 0; i < quills; i++) {
            float a = (aim + (i / (quills - 1f) - 0.5f) * fanSpread) * Mathf.Deg2Rad;
            Instantiate(quillPrefab, hand, Quaternion.identity).Launch(new Vector2(Mathf.Cos(a) * facing, Mathf.Sin(a)));
        }
        yield return new WaitForSeconds(0.25f);
        clips.Play("idle");
        yield return new WaitForSeconds(fanRecovery);
    }

    private IEnumerator Lights() {
        Face();
        float windup = Windup(callTime);
        clips.Play("call", windup);
        for (float t = 0f; t < windup; t += Time.deltaTime) {
            lantern.intensity = lanternLight * (1f + 2.5f * t / windup);
            yield return null;
        }

        for (int i = 0; i < wisps[phase - 1]; i++)
            Instantiate(wispPrefab, LanternPosition, Quaternion.identity)
                .Begin(this, player, new Vector2(facing * (3f + i * 2f), 5f + i * 2.5f));

        lantern.intensity = lanternLight;
        SoundManager.Play(SoundId.MotherLights);
        lightsCast++;
        // Only a player who has not found it alone is told.
        if (!struckALight && lightsCast == 2) Toast.Show("Strike her light", 3f, MarshLight);
        yield return new WaitForSeconds(0.9f);
    }

    private IEnumerator Thorns() {
        Face();
        clips.Play("call", Windup(0.6f));
        yield return new WaitForSeconds(Windup(0.45f));
        Shake(0.5f, 1f);

        // First a comb across the room with gaps to stand in, then one under your feet.
        float start = player.position.x + (Random.value < 0.5f ? 0f : thornSpacing * 0.5f);
        for (int i = -9; i <= 9; i++) Thorn(start + i * thornSpacing, Windup(thornWarning));

        int chase = phase == 3 ? 3 : 1;
        for (int i = 0; i < chase; i++) {
            yield return new WaitForSeconds(Windup(0.6f));
            Thorn(player.position.x, Windup(thornWarning * 0.85f));
        }
        yield return new WaitForSeconds(Windup(thornWarning));
        clips.Play("idle");
        yield return new WaitForSeconds(thornRecovery);
    }

    private void Thorn(float x, float warning) {
        if (x < leftEdge.position.x + 0.8f || x > rightEdge.position.x - 0.8f) return;
        Instantiate(reedPrefab, new Vector3(x, Floor, 0f), Quaternion.identity).Begin(warning);
    }

    private IEnumerator Dive() {
        yield return Sink();

        // The trail is the warning: it follows, it stops, and only then does she come.
        trail = Instantiate(reedPrefab, transform.position, Quaternion.identity);
        for (float t = 0f; t < huntTime; t += Time.deltaTime) {
            float x = Mathf.MoveTowards(transform.position.x, Inside(player.position.x), huntSpeed * Time.deltaTime);
            transform.position = trail.transform.position = new Vector3(x, Floor, 0f);
            yield return null;
        }
        Shake(lockTime, 0.7f);
        yield return new WaitForSeconds(Windup(lockTime));
        Destroy(trail.gameObject);

        Face();
        Surface();
        clips.Play("surge", 0.5f);
        beakUp.gameObject.SetActive(true);
        Shake(0.3f, 2.4f);
        SoundManager.Play(SoundId.MotherSpear);
        yield return new WaitForSeconds(0.22f);
        beakUp.gameObject.SetActive(false);
        yield return new WaitForSeconds(0.28f);
        clips.Play("idle");
        yield return new WaitForSeconds(surgeRecovery);
        contact.gameObject.SetActive(true);
    }

    // MOVING: she never walks. She goes under and comes up somewhere better.

    private IEnumerator Travel() {
        yield return Sink();
        yield return new WaitForSeconds(0.3f);
        // The side with more room, so she never pins the player against a wall.
        bool roomOnLeft = player.position.x - leftEdge.position.x > rightEdge.position.x - player.position.x;
        yield return Rise(Inside(player.position.x + (roomOnLeft ? -6f : 6f)));
    }

    private IEnumerator Sink() {
        clips.Play("sink", sinkTime);
        contact.gameObject.SetActive(false);
        SoundManager.Play(SoundId.MotherSink);
        yield return new WaitForSeconds(sinkTime);
        Submerge();
    }

    private IEnumerator Rise(float x) {
        transform.position = new Vector3(x, Floor, 0f);
        Face();
        Surface();
        clips.Play("sink", sinkTime, true);
        yield return new WaitForSeconds(sinkTime);
        contact.gameObject.SetActive(true);
    }

    private void Submerge() {
        under = true;
        sprite.enabled = false;
        lantern.enabled = false;
        hurtbox.enabled = false;
        contact.gameObject.SetActive(false);
    }

    private void Surface() {
        under = false;
        sprite.enabled = true;
        lantern.enabled = true;
        lantern.intensity = lanternLight;
        hurtbox.enabled = true;
        SetHurtbox();
    }

    // THE LANTERN

    // Called by a wisp that reached her. False while she is under: it has to wait.
    public bool LightComesHome() {
        if (under || health.IsDead || !Fighting) return false;
        struckALight = true;
        staggered = true;
        health.TakeDamage(wispDamageToHer, transform.position);
        return true;
    }

    private IEnumerator Stagger() {
        Doing = "Staggered";
        Quiet();
        health.Staggered = true;
        contact.gameObject.SetActive(false);
        lantern.enabled = false;
        SetHurtbox(new Vector2(0.9f, 2.9f), new Vector2(4.4f, 5.6f));
        clips.Play("stagger", 0.35f);
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.12f);
        Shake(0.35f, 2.4f);
        SoundManager.Play(SoundId.Break);

        yield return new WaitForSeconds(staggerTime);

        health.Staggered = false;
        staggered = false;
        lantern.enabled = true;
        clips.Play("stagger", 0.3f, true);
        yield return new WaitForSeconds(0.3f);
        contact.gameObject.SetActive(true);
        Doing = "";
    }

    private IEnumerator PhaseTurn() {
        clips.Play("call", 0.6f);
        Shake(0.9f, 1.8f);
        SoundManager.Play(SoundId.MotherCry);
        yield return FadeRoom(phase == 3 ? roomLight * phase3Light : roomLight, 1.2f);
    }

    private IEnumerator FadeRoom(float to, float time) {
        float from = room != null ? room.intensity : 1f;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            if (room != null) room.intensity = Mathf.Lerp(from, to, t / time);
            yield return null;
        }
        if (room != null) room.intensity = to;
    }

    private void Die() {
        StopAllCoroutines();
        act = null;
        StartCoroutine(Death());
    }

    private IEnumerator Death() {
        Doing = "Dead";
        Quiet();
        contact.gameObject.SetActive(false);
        hurtbox.enabled = false;
        lantern.enabled = false;
        foreach (MireReed r in FindObjectsByType<MireReed>(FindObjectsSortMode.None)) Destroy(r.gameObject);
        foreach (MireQuill q in FindObjectsByType<MireQuill>(FindObjectsSortMode.None)) Destroy(q.gameObject);
        if (GameManager.Instance != null) GameManager.Instance.CountKill();
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.35f);
        Shake(1.4f, 2.6f);

        clips.Play("stagger", 0.4f);
        yield return new WaitForSeconds(0.9f);
        clips.Play("dead", 1.1f);
        // The light she kept goes back to the room.
        yield return FadeRoom(roomLight, 1.6f);
        if (lumens != null) lumens.Drop();

        for (float t = 0f; t < 1.2f; t += Time.deltaTime) {
            sprite.color = new Color(1f, 1f, 1f, 1f - t / 1.2f);
            yield return null;
        }
        OnDied?.Invoke();
        Destroy(gameObject);
    }

    // SMALL THINGS

    // Whatever an interrupted attack left switched on.
    private void Quiet() {
        beak.gameObject.SetActive(false);
        beakUp.gameObject.SetActive(false);
        if (trail != null) Destroy(trail.gameObject);
        Warn(0f);
        if (!under) SetHurtbox();
    }

    private void Face() {
        if (player == null) return;
        facing = player.position.x >= transform.position.x ? 1 : -1;
        visual.localScale = new Vector3(facing, 1f, 1f);
        lantern.transform.localPosition = new Vector3(lanternHome.x * facing, lanternHome.y, lanternHome.z);
        SetHurtbox();
    }

    private void SetHurtbox() => SetHurtbox(new Vector2(0.2f, 3.5f), new Vector2(3.4f, 6f));

    // x is measured forward, so one number serves both sides.
    private void SetHurtbox(Vector2 centre, Vector2 size) {
        hurtbox.transform.localPosition = new Vector3(centre.x * facing, centre.y, 0f);
        hurtbox.size = size;
    }

    // A streak along the floor, exactly as long as the beak will reach.
    private void Warn(float k) {
        beakWarning.enabled = k > 0f;
        Color c = beakWarning.color;
        c.a = Mathf.Lerp(0.05f, 0.6f, k);
        beakWarning.color = c;
    }

    private static void Shake(float time, float amount) {
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(time, amount, 2f);
    }

    private void OnDrawGizmosSelected() {
        if (leftEdge == null || rightEdge == null) return;
        Gizmos.color = Color.cyan;
        Gizmos.DrawLine(leftEdge.position, rightEdge.position);
    }
}

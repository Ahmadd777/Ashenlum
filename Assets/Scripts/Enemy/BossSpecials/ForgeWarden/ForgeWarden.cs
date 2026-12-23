using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// The Forge Warden: a smith with his forge inside his breast. He tests what the Works taught.
//   Slam   the hammer goes up, comes down, and fire runs along the floor. Jump it, punish the stuck hammer.
//   Stoke  the door in his breast opens and he throws coals. Put a Light Bolt in there: the forge
//          backfires and he staggers, open to everything.
//   Leap   he crouches, the floor shows where he will land, fire runs both ways. (phase 2)
//   Belt   the floor rolls, and turns round between blows. (phase 2)
//   Heat   half the plates glow, then the other half. They spare a player near death. (phase 3)
public class ForgeWarden : MonoBehaviour, IBurnable {
    private enum Move { Slam, Stoke, Leap, Heat }

    [Header("References")]
    [SerializeField] private SpriteClips clips;
    [SerializeField] private Transform visual;
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private MireMotherHealth health;
    [SerializeField] private BoxCollider2D hurtbox;
    [SerializeField] private EnemyHitbox contact;
    [SerializeField] private EnemyHitbox hammer;
    [SerializeField] private EnemyHitbox landing;
    [SerializeField] private SpriteRenderer marker;
    [SerializeField] private Light2D forge;
    [SerializeField] private LumenDropper lumens;

    [Header("Arena")]
    [SerializeField] private Transform leftEdge;
    [SerializeField] private Transform rightEdge;
    [SerializeField] private WardenFloor ground;

    [Header("What he sends")]
    [SerializeField] private WardenShock shockPrefab;
    [SerializeField] private WardenEmber emberPrefab;

    [Header("Phases (fraction of health)")]
    [SerializeField] private float phase2At = 0.68f;
    [SerializeField] private float phase3At = 0.34f;

    [Header("Rhythm, per phase")]
    [SerializeField] private float[] beat = { 0.7f, 0.5f, 0.4f };
    [SerializeField] private float[] windupScale = { 1f, 0.92f, 0.85f };

    [Header("Slam")]
    [SerializeField] private float walkSpeed = 5.5f;
    [SerializeField] private float walkLimit = 2f;
    [SerializeField] private float reach = 5f;
    [SerializeField] private float raiseTime = 0.85f;
    [SerializeField] private float stuckTime = 1.2f;

    [Header("Stoke")]
    [SerializeField] private float stokeTime = 1.15f;
    [SerializeField] private int[] embers = { 4, 5, 6 };
    [SerializeField] private float emberSpacing = 4.5f;
    [SerializeField] private float emberFlight = 1.1f;
    [SerializeField] private float openAfter = 0.8f;
    [SerializeField] private int backfireDamage = 10;
    [SerializeField] private float staggerTime = 2.8f;

    [Header("Leap")]
    [SerializeField] private float crouchTime = 0.65f;
    [SerializeField] private float airTime = 0.85f;
    [SerializeField] private float leapHeight = 8f;
    [SerializeField] private float leapRecovery = 1.1f;

    [Header("Heat")]
    [SerializeField] private float heatWarning = 1.2f;
    [SerializeField] private float heatTime = 1.3f;

    private static readonly Color Fire = new Color(1f, 0.62f, 0.26f);

    private readonly List<Move> bag = new();
    private Transform player;
    private Coroutine fight, act;
    private Move last;
    private bool open, staggered, backfired;
    private int phase = 1, facing = -1, stokes;
    private float forgeLight;

    public System.Action OnDied;
    public bool Fighting => fight != null;
    public int Phase => phase;
    public bool DoorOpen => open;
    public string Doing { get; private set; } = "";

    private float Floor => leftEdge.position.y;
    private float Windup(float seconds) => seconds * windupScale[phase - 1];
    private float Inside(float x) => Mathf.Clamp(x, leftEdge.position.x + 3f, rightEdge.position.x - 3f);

    private void Awake() {
        forgeLight = forge.intensity;
        health.OnDied += Die;
        Quiet();
        contact.gameObject.SetActive(false);
    }

    private void OnDestroy() {
        if (health != null) health.OnDied -= Die;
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
        yield return new WaitForSeconds(0.5f);
        Face();
        Roar(0.8f);
        Toast.Show("The Forge Warden", 2.5f, Fire);
        yield return new WaitForSeconds(1.5f);
        contact.gameObject.SetActive(true);

        while (true) {
            Quiet();
            clips.Play("idle");
            Face();

            int now = health.Normalized <= phase3At ? 3 : health.Normalized <= phase2At ? 2 : 1;
            if (now != phase) {
                phase = now;
                bag.Clear();
                Roar(0.8f);
                yield return new WaitForSeconds(1.2f);
                clips.Play("idle");
            }
            // The belt turns round between blows, never in the middle of one.
            if (phase >= 2) ground.Roll(Random.value < 0.5f ? -1 : 1);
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
            case Move.Slam:
                yield return Slam(phase == 1 ? 1f : 0.5f);
                // Later he pulls the hammer free and asks again.
                if (phase >= 2) yield return Slam(1f);
                break;
            case Move.Stoke: yield return Stoke(); break;
            case Move.Leap:
                yield return Leap();
                if (phase == 3) yield return Leap();
                break;
            case Move.Heat: yield return Heat(); break;
        }
        Doing = "";
        act = null;
    }

    // Every move once before any repeats, and never the same one twice running.
    private Move Next() {
        if (bag.Count == 0) {
            bag.AddRange(new[] { Move.Slam, Move.Stoke });
            if (phase >= 2) bag.Add(Move.Leap);
            // New things first: the phase should show at once why it is a phase.
            if (phase == 3) return Take(last == Move.Heat ? Move.Leap : Move.Heat);
        }
        List<Move> choices = bag.FindAll(m => m != last);
        return Take(stokes == 0 && last != Move.Slam ? Move.Slam : choices.Count > 0 ? choices[Random.Range(0, choices.Count)] : Move.Slam);
    }

    private Move Take(Move move) {
        bag.Remove(move);
        last = move;
        return move;
    }

    // ATTACKS

    private IEnumerator Slam(float stuck) {
        clips.Play("walk");
        for (float t = 0f; t < walkLimit && Mathf.Abs(player.position.x - transform.position.x) > reach; t += Time.deltaTime) {
            Face();
            Go(transform.position.x + facing * walkSpeed * Time.deltaTime);
            yield return null;
        }
        Face();
        float raise = Windup(raiseTime);
        clips.Play("raise", raise * 0.7f);
        yield return new WaitForSeconds(raise);

        clips.Play("slam", 0.1f);
        yield return new WaitForSeconds(0.05f);
        hammer.gameObject.SetActive(true);
        Shake(0.3f, 2.4f);
        SoundManager.Play(SoundId.WardenSlam);
        Shock(facing, 5f);
        yield return new WaitForSeconds(0.14f);
        hammer.gameObject.SetActive(false);

        clips.Play("stuck");
        yield return new WaitForSeconds(stuckTime * stuck);
        clips.Play("idle");
    }

    private IEnumerator Stoke() {
        Face();
        open = true;
        stokes++;
        // Only a player who has not found it alone is told.
        if (!backfired && stokes == 2) Toast.Show("Give the forge more light than it can hold", 3.5f, Fire);
        float windup = Windup(stokeTime);
        clips.Play("stoke", windup * 0.6f);
        for (float t = 0f; t < windup; t += Time.deltaTime) {
            forge.intensity = forgeLight * (1f + 3f * t / windup);
            yield return null;
        }

        clips.Play("blast", 0.5f);
        Shake(0.25f, 1.6f);
        SoundManager.Play(SoundId.WardenStoke);
        Vector2 mouth = (Vector2)transform.position + new Vector2(facing * 0.6f, 2.4f);
        int n = embers[phase - 1];
        // A comb around the player with room to stand between the teeth, wherever he runs.
        float start = player.position.x - (n - 1) * 0.5f * emberSpacing;
        for (int i = 0; i < n; i++) {
            float x = start + i * emberSpacing;
            if (x < leftEdge.position.x + 0.5f || x > rightEdge.position.x - 0.5f) continue;
            Instantiate(emberPrefab, mouth, Quaternion.identity).Launch(new Vector2(x, Floor), emberFlight);
        }
        yield return new WaitForSeconds(openAfter);
        open = false;
        forge.intensity = forgeLight;
        clips.Play("idle");
        yield return new WaitForSeconds(0.35f);
    }

    private IEnumerator Leap() {
        Face();
        float crouch = Windup(crouchTime);
        clips.Play("crouch", crouch * 0.6f);
        float from = transform.position.x, to = from;
        marker.enabled = true;
        for (float t = 0f; t < crouch + airTime; t += Time.deltaTime) {
            // It follows until he leaves the floor. After that, the place is a promise.
            if (t < crouch) to = Inside(player.position.x);
            else {
                if (contact.gameObject.activeSelf) {
                    contact.gameObject.SetActive(false);
                    clips.Play("air");
                    SoundManager.Play(SoundId.WardenLeap);
                }
                float k = (t - crouch) / airTime;
                transform.position = new Vector3(Mathf.Lerp(from, to, k), Floor + 4f * leapHeight * k * (1f - k), 0f);
            }
            marker.transform.position = new Vector3(to, Floor + 0.1f, 0f);
            marker.color = new Color(Fire.r, Fire.g, Fire.b, Mathf.Lerp(0.15f, 0.75f, t / (crouch + airTime)));
            yield return null;
        }
        marker.enabled = false;
        Go(to);

        clips.Play("land", 0.3f);
        landing.gameObject.SetActive(true);
        Shake(0.4f, 2.8f);
        SoundManager.Play(SoundId.BossSlam);
        Shock(1, 2.4f);
        Shock(-1, 2.4f);
        yield return new WaitForSeconds(0.14f);
        landing.gameObject.SetActive(false);
        yield return new WaitForSeconds(phase == 3 ? leapRecovery * 0.75f : leapRecovery);
        contact.gameObject.SetActive(true);
        clips.Play("idle");
    }

    private IEnumerator Heat() {
        Face();
        // Rolling and burning at once would be one thing too many to read.
        ground.Roll(0);
        Roar(0.6f);
        int first = Random.Range(0, 2);
        SoundManager.Play(SoundId.WardenHeat);
        ground.Heat(first, Windup(heatWarning), heatTime);
        yield return new WaitForSeconds(Windup(heatWarning) + heatTime);
        SoundManager.Play(SoundId.WardenHeat);
        ground.Heat(1 - first, Windup(heatWarning), heatTime);
        // He does not wait for the second half: his hammer falls while it burns.
        yield return Slam(1f);
    }

    private void Shock(int dir, float ahead) => Instantiate(shockPrefab, new Vector3(transform.position.x + dir * ahead, Floor, 0f), Quaternion.identity).Run(dir, leftEdge.position.x, rightEdge.position.x);

    // THE FORGE

    // The Light Bolt asks for this on whatever it touches. A closed door shrugs it off.
    public void Burn() {
        if (!open || staggered || health.IsDead || !Fighting) return;
        backfired = true;
        staggered = true;
        health.TakeBurn(backfireDamage, transform.position);
    }

    private IEnumerator Stagger() {
        Doing = "Staggered";
        Quiet();
        ground.Roll(0);
        health.Staggered = true;
        contact.gameObject.SetActive(false);
        forge.intensity = forgeLight * 5f;
        clips.Play("stagger", 0.45f);
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.12f);
        Shake(0.4f, 2.6f);
        SoundManager.Play(SoundId.Break);
        for (float t = 0f; t < staggerTime; t += Time.deltaTime) {
            forge.intensity = forgeLight * Mathf.Lerp(5f, 0.1f, t / 0.8f);
            yield return null;
        }
        health.Staggered = false;
        staggered = false;
        contact.gameObject.SetActive(true);
        Doing = "";
    }

    private void Die() {
        StopAllCoroutines();
        act = null;
        StartCoroutine(Death());
    }

    private IEnumerator Death() {
        Doing = "Dead";
        Quiet();
        ground.Roll(0);
        ground.Cool();
        contact.gameObject.SetActive(false);
        hurtbox.enabled = false;
        Go(transform.position.x);
        foreach (WardenShock s in FindObjectsByType<WardenShock>(FindObjectsSortMode.None)) Destroy(s.gameObject);
        foreach (WardenEmber e in FindObjectsByType<WardenEmber>(FindObjectsSortMode.None)) Destroy(e.gameObject);
        if (GameManager.Instance != null) GameManager.Instance.CountKill();
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.35f);
        Shake(1.4f, 2.8f);

        clips.Play("dead", 1.8f);
        for (float t = 0f; t < 2.2f; t += Time.deltaTime) {
            forge.intensity = forgeLight * Mathf.Lerp(5f, 0f, t / 2f);
            yield return null;
        }
        if (lumens != null) lumens.Drop();
        for (float t = 0f; t < 1.2f; t += Time.deltaTime) {
            sprite.color = new Color(1f, 1f, 1f, 1f - t / 1.2f);
            yield return null;
        }
        OnDied?.Invoke();
        Destroy(gameObject);
    }

    // SMALL THINGS

    private void Go(float x) => transform.position = new Vector3(Inside(x), Floor, 0f);

    private void Roar(float time) {
        clips.Play("roar", time * 0.5f);
        Shake(time, 2.2f);
        SoundManager.Play(SoundId.WardenRoar);
    }

    // Whatever an interrupted attack left switched on.
    private void Quiet() {
        hammer.gameObject.SetActive(false);
        landing.gameObject.SetActive(false);
        marker.enabled = false;
        open = false;
        forge.intensity = forgeLight;
    }

    private void Face() {
        if (player == null) return;
        facing = player.position.x >= transform.position.x ? 1 : -1;
        visual.localScale = new Vector3(facing, 1f, 1f);
    }

    private static void Shake(float time, float amount) {
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(time, amount, 2f);
    }
}

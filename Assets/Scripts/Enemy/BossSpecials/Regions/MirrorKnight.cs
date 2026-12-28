using System.Collections;
using UnityEngine;

// The Mirror Knight fights as the player does, and by the same law: the closer to death, the faster.
//   Cut    two strokes, the second after a breath. It answers a player who only runs away.
//   Dash   straight through him, blade out. Its reflection does the same from the other side. (phase 2)
//   Leap   up, and down on him. Glass grows out of the floor both ways.
//   Glass  splinters hang in the air and come at him in turn. (phase 2)
//   Many   dash after dash after dash, and then it has to breathe. (phase 3)
public class MirrorKnight : RegionBoss {
    [Header("The blade")]
    [SerializeField] private EnemyHitbox cut;
    [SerializeField] private EnemyHitbox dash;
    [SerializeField] private EnemyHitbox landing;
    [SerializeField] private Upthrust glassPrefab;
    [SerializeField] private Shard splinterPrefab;

    [Header("The reflection")]
    [SerializeField] private SpriteRenderer other;
    [SerializeField] private EnemyHitbox otherDash;

    [Header("Timing")]
    [SerializeField] private float runSpeed = 9f;
    [SerializeField] private float cutTell = 0.55f;
    [SerializeField] private float dashTell = 0.65f;
    [SerializeField] private float dashTime = 0.42f;
    [SerializeField] private float dashLength = 15f;
    [SerializeField] private float leapTime = 0.75f;
    [SerializeField] private float spent = 1.2f;

    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Cut", "Dash", "Leap" }
        : phase == 2 ? new[] { "Cut", "Dash", "Leap", "Glass" } : new[] { "Cut", "Many", "Leap", "Glass" };
    protected override string Opener(int phase) => phase == 2 ? "Dash" : "Many";

    // The player's own law, turned against him. Never less than two thirds of the warning.
    protected override float Windup(float seconds) => seconds * Mathf.Lerp(0.66f, 1f, health.Normalized);

    protected override void Quiet() {
        cut.gameObject.SetActive(false);
        dash.gameObject.SetActive(false);
        landing.gameObject.SetActive(false);
        otherDash.gameObject.SetActive(false);
        other.enabled = false;
        glow.intensity = light0 * Mathf.Lerp(2.6f, 1f, health.Normalized);
    }

    // The reflection wears whatever the knight wears, turned round.
    protected override void LateUpdate() {
        base.LateUpdate();
        if (other.enabled) other.sprite = sprite.sprite;
    }

    protected override IEnumerator Do(string move) {
        switch (move) {
            case "Cut": yield return Cut(); break;
            case "Dash": yield return Dash(phase >= 2, spent); break;
            case "Leap": yield return Leap(); break;
            case "Glass": yield return Glass(); break;
            case "Many":
                for (int i = 0; i < 3; i++) yield return Dash(i == 1, i == 2 ? spent + 0.7f : 0.12f);
                break;
        }
    }

    private IEnumerator Close(float range, float limit) {
        clips.Play("run");
        for (float t = 0f; t < limit && Gap > range; t += Time.deltaTime) {
            Face();
            Go(transform.position.x + facing * runSpeed / Windup(1f) * Time.deltaTime, Floor);
            yield return null;
        }
    }

    private IEnumerator Cut() {
        yield return Close(3.6f, 1.4f);
        for (int i = 0; i < (phase == 1 ? 2 : 3); i++) {
            Face();
            float tell = Windup(i == 0 ? cutTell : 0.38f);
            clips.Play("draw", tell * 0.7f);
            yield return new WaitForSeconds(tell);
            clips.Play("cut", 0.1f);
            SoundManager.Play(SoundId.MirrorSlash);
            // A step into every stroke, so one step back is not enough.
            float x = transform.position.x;
            cut.gameObject.SetActive(true);
            for (float t = 0f; t < 0.14f; t += Time.deltaTime) { Go(x + facing * 2.4f * t / 0.14f, Floor); yield return null; }
            cut.gameObject.SetActive(false);
            yield return new WaitForSeconds(0.1f);
        }
        clips.Play("spent");
        yield return new WaitForSeconds(spent);
    }

    private IEnumerator Dash(bool both, float rest) {
        Face();
        float from = transform.position.x, to = Inside(from + facing * dashLength), tell = Windup(dashTell);
        // Its reflection stands as far on the other side of him, always.
        float otherFrom = Mathf.Clamp(player.position.x * 2f - from, Left + 1f, Right - 1f), otherTo = Mathf.Clamp(otherFrom - facing * dashLength, Left + 1f, Right - 1f);
        clips.Play("aim", tell * 0.6f);
        if (both) {
            other.enabled = true;
            other.transform.localScale = new Vector3(-facing, 1f, 1f);
        }
        for (float t = 0f; t < tell; t += Time.deltaTime) {
            other.transform.position = new Vector3(otherFrom, Floor, 0f);
            other.color = new Color(0.75f, 0.9f, 1f, 0.65f * t / tell);
            glow.intensity = light0 * (1f + 3f * t / tell);
            yield return null;
        }
        clips.Play("dash");
        SoundManager.Play(SoundId.MirrorDash);
        LightFlash.Streak(new Vector2(to, Floor + 1.6f), new Vector2(from, Floor + 1.6f), 0.5f, tint);
        contact.gameObject.SetActive(false);
        dash.gameObject.SetActive(true);
        otherDash.gameObject.SetActive(both);
        float time = Windup(dashTime);
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float k = Mathf.SmoothStep(0f, 1f, t / time);
            Go(Mathf.Lerp(from, to, k), Floor);
            other.transform.position = new Vector3(Mathf.Lerp(otherFrom, otherTo, k), Floor, 0f);
            yield return null;
        }
        dash.gameObject.SetActive(false);
        otherDash.gameObject.SetActive(false);
        if (both) SoundManager.Play(SoundId.GlassBreak);
        other.enabled = false;
        contact.gameObject.SetActive(true);
        glow.intensity = light0;
        clips.Play("spent");
        yield return new WaitForSeconds(rest);
    }

    private IEnumerator Leap() {
        Face();
        float crouch = Windup(0.5f), air = Windup(leapTime), from = transform.position.x, to = from;
        clips.Play("crouch", crouch * 0.6f);
        yield return new WaitForSeconds(crouch);
        clips.Play("air");
        SoundManager.Play(SoundId.WardenLeap);
        contact.gameObject.SetActive(false);
        for (float t = 0f; t < air; t += Time.deltaTime) {
            float k = t / air;
            // He may be followed for the first half. After that the place is a promise.
            if (k < 0.5f) to = Inside(player.position.x);
            Go(Mathf.Lerp(from, to, k), Floor + 28f * k * (1f - k));
            Mark(to, Mathf.Lerp(0.2f, 0.8f, k));
            yield return null;
        }
        Go(to, Floor);
        marker.enabled = false;
        clips.Play("land", 0.2f);
        Shake(0.35f, 2.6f);
        SoundManager.Play(SoundId.MirrorSlam);
        for (int i = 1; i <= 2 + phase; i++)
            for (int d = -1; d <= 1; d += 2) {
                float x = to + d * (1.4f + i * 2.2f);
                if (x > Left + 0.5f && x < Right - 0.5f) Instantiate(glassPrefab, new Vector3(x, Floor, 0f), Quaternion.identity).Rise(0.3f + i * 0.14f, 0.3f);
            }
        yield return Hit(landing, 0.13f);
        clips.Play("spent");
        yield return new WaitForSeconds(spent);
        contact.gameObject.SetActive(true);
    }

    private IEnumerator Glass() {
        Face();
        clips.Play("draw", 0.5f);
        SoundManager.Play(SoundId.Reveal);
        int n = 4 + phase;
        for (int i = 0; i < n; i++) {
            Vector3 at = new Vector3(Mathf.Lerp(Left + 3f, Right - 3f, i / (n - 1f)), Floor + 7f + i % 2 * 1.6f, 0f);
            Shard s = Instantiate(splinterPrefab, at, Quaternion.identity);
            s.LaunchAfter(Windup(1f) + i * 0.22f, () => ((Vector2)(player.position - s.transform.position)).normalized * 20f);
        }
        yield return new WaitForSeconds(Windup(1f));
        // It does not wait for its own glass.
        yield return Dash(false, spent);
    }
}

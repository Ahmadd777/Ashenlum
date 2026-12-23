using System.Collections;
using UnityEngine;

// The Harpy Matriarch. Everything she does ends with her on the ground, and that is the opening.
//   Dive   she climbs to one side, cries, and crosses the floor. Jump her, or dash through.
//   Fan    a spread of feathers from above, with the gaps between them.
//   Gust   she lands against a wall and beats her wings. The wind pushes less near death.
//   Drop   she hangs over him, stops, and falls. Feathers run both ways along the floor. (phase 2)
//   Storm  feathers fall in columns, one half of the floor and then the other. (phase 3)
public class HarpyMatriarch : RegionBoss {
    [Header("Hers")]
    [SerializeField] private EnemyHitbox talons;
    [SerializeField] private EnemyHitbox landing;
    [SerializeField] private Shard featherPrefab;
    [SerializeField] private WardenShock shockPrefab;
    [SerializeField] private ParticleSystem wind;

    [Header("Dive")]
    [SerializeField] private float height = 9f;
    [SerializeField] private float diveTell = 0.75f;
    [SerializeField] private float diveTime = 0.95f;
    [SerializeField] private float landed = 1.9f;

    [Header("Fan")]
    [SerializeField] private int[] fan = { 5, 7, 9 };
    [SerializeField] private float featherSpeed = 15f;

    [Header("Gust")]
    [SerializeField] private float gustTime = 2.2f;
    [SerializeField] private float gustPush = 150f;

    [Header("Drop")]
    [SerializeField] private float hangTime = 0.9f;

    private Rigidbody2D body;
    private PlayerHealth hp;
    private float push;

    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Dive", "Fan", "Gust" }
        : phase == 2 ? new[] { "Dive", "Fan", "Gust", "Drop" } : new[] { "Dive", "Fan", "Drop", "Storm" };
    protected override string Opener(int phase) => phase == 2 ? "Drop" : "Storm";

    protected override void Quiet() {
        talons.gameObject.SetActive(false);
        landing.gameObject.SetActive(false);
        push = 0f;
        wind.Stop();
    }

    protected override IEnumerator Do(string move) {
        switch (move) {
            case "Dive":
                yield return Dive(phase == 1 ? landed : 0.15f);
                // Later she turns at the wall and comes back once.
                if (phase >= 2) yield return Dive(landed);
                break;
            case "Fan": yield return Fan(); break;
            case "Gust": yield return Gust(); break;
            case "Drop":
                for (int i = phase; i > 1; i--) yield return Drop(i == 2 ? 1.2f : 0.35f);
                break;
            case "Storm": yield return Storm(); break;
        }
    }

    private void FixedUpdate() {
        if (push == 0f || player == null) return;
        if (body == null) { body = player.GetComponentInParent<Rigidbody2D>(); hp = player.GetComponentInParent<PlayerHealth>(); }
        var state = player.GetComponentInParent<PlayerState>();
        if (state != null && state.IsDashing) return;
        // Lighter near death: the wind has less to hold.
        float weight = Mathf.Lerp(0.45f, 1f, (float)hp.CurrentHP / hp.MaxHP);
        body.AddForce(new Vector2(push * weight, 0f));
    }

    private IEnumerator Dive(float rest) {
        int side = transform.position.x > Middle ? 1 : -1;
        float a = side > 0 ? Right : Left, b = side > 0 ? Left : Right;
        clips.Play("fly");
        yield return Glide(new Vector2(Inside(a), Floor + height), 0.55f);
        Face(-side);
        clips.Play("tell", Windup(diveTell) * 0.6f);
        SoundManager.Play(SoundId.MatriarchCry);
        yield return new WaitForSeconds(Windup(diveTell));

        clips.Play("dive");
        SoundManager.Play(SoundId.MatriarchDive);
        talons.gameObject.SetActive(true);
        contact.gameObject.SetActive(false);
        float time = phase == 1 ? diveTime : diveTime * 0.85f;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float k = t / time;
            // Down in the first third, then flat along the floor.
            float down = Mathf.Clamp01(k / 0.34f);
            Go(Mathf.Lerp(a, b, k), Floor + height * (1f - down) * (1f - down));
            yield return null;
        }
        talons.gameObject.SetActive(false);
        contact.gameObject.SetActive(true);
        Go(b, Floor);
        Face();
        clips.Play("tired");
        yield return new WaitForSeconds(rest);
    }

    private IEnumerator Fan() {
        clips.Play("fly");
        yield return Glide(new Vector2(Inside(player.position.x + (transform.position.x > player.position.x ? 5f : -5f)), Floor + height * 0.8f), 0.6f);
        for (int volley = phase == 1 ? 1 : 2; volley > 0; volley--) {
            Face();
            clips.Play("tell", Windup(0.6f) * 0.7f);
            yield return new WaitForSeconds(Windup(0.6f));
            clips.Play("throw", 0.3f);
            SoundManager.Play(SoundId.BirdFeathers);
            Vector2 from = (Vector2)transform.position + Vector2.up * 2.4f;
            Vector2 way = ((Vector2)player.position - from).normalized;
            int n = fan[phase - 1];
            for (int i = 0; i < n; i++) Instantiate(featherPrefab, from, Quaternion.identity).Launch(Quaternion.Euler(0f, 0f, (i - (n - 1) * 0.5f) * 14f) * way * featherSpeed);
            yield return new WaitForSeconds(0.45f);
        }
        clips.Play("fly");
        yield return Glide(new Vector2(transform.position.x, Floor), 0.45f);
        clips.Play("tired");
        yield return new WaitForSeconds(landed * 0.8f);
    }

    private IEnumerator Gust() {
        int side = player.position.x > Middle ? -1 : 1;
        clips.Play("fly");
        yield return Glide(new Vector2(side > 0 ? Right : Left, Floor), 0.7f);
        Face(-side);
        clips.Play("tell", Windup(0.7f) * 0.6f);
        yield return new WaitForSeconds(Windup(0.7f));
        clips.Play("beat");
        SoundManager.Play(SoundId.MatriarchGust);
        wind.transform.localRotation = Quaternion.Euler(0f, 90f, 0f);
        wind.Play();
        push = -side * gustPush;
        float next = 0.45f;
        int low = 0;
        for (float t = 0f; t < gustTime; t += Time.deltaTime) {
            if (t > next) {
                // Low, then high: jump one, stand under the other.
                next += 0.85f;
                float y = low++ % 2 == 0 ? 0.9f : 3.6f;
                Instantiate(featherPrefab, new Vector3(transform.position.x - side * 2f, Floor + y, 0f), Quaternion.identity).Launch(new Vector2(-side * featherSpeed, 0f));
            }
            yield return null;
        }
        push = 0f;
        wind.Stop();
        clips.Play("tired");
        yield return new WaitForSeconds(landed + 0.4f);
    }

    private IEnumerator Drop(float rest) {
        clips.Play("fly");
        yield return Glide(new Vector2(Inside(player.position.x), Floor + height + 1f), 0.5f);
        float hang = Windup(hangTime), x = transform.position.x;
        clips.Play("tell", hang * 0.6f);
        for (float t = 0f; t < hang; t += Time.deltaTime) {
            // She follows, then holds still for the last part. That is the time to leave.
            if (t < hang * 0.55f) x = Mathf.MoveTowards(x, Inside(player.position.x), 14f * Time.deltaTime);
            Go(x, Floor + height + 1f);
            Mark(x, Mathf.Lerp(0.15f, 0.8f, t / hang));
            yield return null;
        }
        clips.Play("fall");
        contact.gameObject.SetActive(false);
        SoundManager.Play(SoundId.MatriarchDive);
        for (float y = Floor + height + 1f; y > Floor; y -= 46f * Time.deltaTime) { Go(x, y); yield return null; }
        Go(x, Floor);
        marker.enabled = false;
        Shake(0.35f, 2.6f);
        SoundManager.Play(SoundId.BossSlam);
        for (int d = -1; d <= 1; d += 2) Instantiate(shockPrefab, new Vector3(x + d * 2f, Floor, 0f), Quaternion.identity).Run(d, Left, Right);
        clips.Play("tired");
        yield return Hit(landing, 0.13f);
        yield return new WaitForSeconds(rest);
        contact.gameObject.SetActive(true);
    }

    private IEnumerator Storm() {
        clips.Play("fly");
        yield return Glide(new Vector2(Middle, Floor + height), 0.6f);
        Cry(0.6f);
        int first = Random.Range(0, 2);
        for (int half = 0; half < 3; half++) {
            for (float x = Left + 1f + (first + half) % 2 * 2.2f; x < Right - 0.5f; x += 4.4f)
                Instantiate(featherPrefab, new Vector3(x, ceiling - 1f, 0f), Quaternion.identity).LaunchAfter(Windup(0.95f), () => Vector2.down * 24f);
            yield return new WaitForSeconds(Windup(1.15f));
            SoundManager.Play(SoundId.BirdFeathers);
        }
        yield return Drop(1.5f);
    }

}

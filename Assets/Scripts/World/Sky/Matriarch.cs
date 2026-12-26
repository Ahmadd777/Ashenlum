using System.Collections;
using UnityEngine;

// Her young flew away one after the other, so she nailed the sky down. Whatever she does is holding on:
//   Swoop    she leaves the picture, the air along the floor begins to run, and she comes through with her claws open. He jumps over her.
//   Anchor   she swings a hook on a chain and throws it where he stands. It bites into the floor, and now she is the one who is tied:
//            until she has it out again every blow counts twice.
//   Gale     from one end she blows him to the other, with stones in the wind. Whoever runs against it can reach her, and with open wings he hangs still.
//   Kites    her young come down on red threads. One that sticks in the floor can be struck loose, and that hurts her more than any blade.
//   Tear     near the end she pulls so hard that the nest itself comes off its chains. From there on everything rises, and stones come down.
public class Matriarch : RegionBoss {
    [Header("Hers")]
    [SerializeField] private EnemyHitbox claws;
    [SerializeField] private EnemyHitbox hookHit;
    [SerializeField] private Transform hook;
    [SerializeField] private Transform[] links;
    [SerializeField] private DivingKite kitePrefab;
    [SerializeField] private GaleStone stonePrefab;

    [Header("The nest")]
    [Tooltip("Wind along the floor before she comes: to the right, to the left")] [SerializeField] private WindStream[] warns;
    [Tooltip("The gale: to the right, to the left")] [SerializeField] private WindStream[] gales;
    [SerializeField] private Rising rising;

    [Header("Moves")]
    [SerializeField] private float swoopSpeed = 33f;
    [SerializeField] private float outside = 7f, bound = 2.7f, push = 7.5f, blows = 3.6f, freed = 7f;

    private PlayerMovement legs;
    private bool swings, thrown;
    private float swing;
    private Vector2 at;
    private Coroutine rain;

    protected override float Margin => 3.5f;
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Swoop", "Anchor", "Gale" } : new[] { "Swoop", "Anchor", "Gale", "Kites", "Anchor" };
    protected override string Opener(int phase) => phase == 3 ? "Tear" : "Kites";

    protected override void Quiet() {
        claws.gameObject.SetActive(false);
        hookHit.gameObject.SetActive(false);
        swings = thrown = false;
        hook.gameObject.SetActive(false);
        foreach (Transform l in links) l.gameObject.SetActive(false);
        foreach (WindStream w in warns) if (w != null) w.gameObject.SetActive(false);
        foreach (WindStream w in gales) if (w != null) w.gameObject.SetActive(false);
        health.Staggered = false;
        if (legs != null) legs.Gust = 0f;
    }

    protected override void OnDestroy() {
        if (legs != null) legs.Gust = 0f;
        base.OnDestroy();
    }

    protected override void Update() {
        string now = clips.Now;
        // Taking off she brushes past him. That is no attack.
        contact.enabled = now == "idle" || now == "crouch";
        bool low = now == "stagger", flies = now == "fly", dives = now == "swoop";
        hurtbox.offset = low ? new Vector2(1f, 2f) : dives ? new Vector2(1f, 2.6f) : flies ? new Vector2(0.4f, 3.8f) : new Vector2(0.4f, 3.2f);
        hurtbox.size = low ? new Vector2(6f, 4f) : dives ? new Vector2(7f, 3.4f) : new Vector2(4.6f, 5.4f);
    }

    protected override IEnumerator Do(string move) {
        if (legs == null) legs = player.GetComponentInParent<PlayerMovement>();
        yield return move == "Swoop" ? Swoop() : move == "Anchor" ? Anchor() : move == "Gale" ? Gale() : move == "Kites" ? Kites() : Tear();
    }

    // In the air she may leave the picture. Only on the floor the ends hold her.
    private IEnumerator Fly(Vector2 to, float time) {
        Vector2 from = transform.position;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            transform.position = Vector2.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t / time));
            yield return null;
        }
        transform.position = to;
    }

    private IEnumerator Up() {
        Face();
        clips.Play("crouch", Windup(0.6f));
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(Windup(0.6f));
        clips.Play("fly");
        SoundManager.Play(SoundId.Gust);
    }

    private IEnumerator Land(float x, float time) {
        clips.Play("fly");
        yield return Fly(new Vector2(Inside(x), Floor), time);
        Face();
        clips.Play("land", 0.4f);
        SoundManager.Play(SoundId.WardenSlam);
        Shake(0.15f, 1f);
        yield return new WaitForSeconds(0.4f);
        clips.Play("idle");
    }

    private IEnumerator Swoop() {
        yield return Up();
        int side = transform.position.x > Middle ? 1 : -1;
        Face(side);
        yield return Fly(new Vector2(side > 0 ? Right + outside : Left - outside, Floor + 9f), 0.75f);
        for (int i = 0, n = phase == 3 ? 2 : 1; i < n; i++) {
            int way = -side;
            // First the air runs, then she comes.
            WindStream warn = warns[way > 0 ? 0 : 1];
            warn.gameObject.SetActive(true);
            SoundManager.Play(SoundId.MatriarchDive);
            Face(way);
            clips.Play("swoop");
            transform.position = new Vector3(side > 0 ? Right + outside : Left - outside, Floor, 0f);
            yield return new WaitForSeconds(Windup(0.85f));
            claws.gameObject.SetActive(true);
            float end = side > 0 ? Left - outside : Right + outside;
            // The last time she stays, at the far end.
            bool stays = i == n - 1;
            float stop = side > 0 ? Left + 5f : Right - 5f;
            while ((end - transform.position.x) * way > 0f && !(stays && (stop - transform.position.x) * way < 0f)) {
                transform.position += Vector3.right * (way * swoopSpeed * Time.deltaTime);
                yield return null;
            }
            claws.gameObject.SetActive(false);
            warn.gameObject.SetActive(false);
            side = way;
        }
        clips.Play("land", 0.5f);
        SoundManager.Play(SoundId.WardenSlam);
        Shake(0.2f, 1.4f);
        // Her claws have to let go of the floor first.
        yield return new WaitForSeconds(0.9f);
        clips.Play("idle");
    }

    private Vector2 Foot => (Vector2)transform.position + new Vector2(1.4f * facing, 1.7f);

    private IEnumerator Anchor() {
        if (Gap < 7f) {
            yield return Up();
            float room = player.position.x > Middle ? player.position.x - 12f : player.position.x + 12f;
            yield return Land(room, 0.6f);
        }
        for (int i = 0, n = phase == 3 ? 2 : 1; i < n; i++) {
            bool last = i == n - 1;
            Face();
            hook.gameObject.SetActive(true);
            foreach (Transform l in links) l.gameObject.SetActive(true);
            swings = true;
            swing = 0f;
            float tell = last && i > 0 ? 0.6f : Windup(1f);
            clips.Play("aim", tell);
            SoundManager.PlayFrom(SoundId.WardenHeat, transform.position);
            Vector2 aim = Vector2.zero;
            for (float t = 0f; t < tell; t += Time.deltaTime) {
                if (t < tell - 0.32f) { Face(); aim = new Vector2(Mathf.Clamp(player.position.x, Left + 1f, Right - 1f), Floor); }
                swing += Time.deltaTime * Mathf.Lerp(7f, 17f, t / tell);
                yield return null;
            }
            swings = false;
            thrown = true;
            clips.Play("throw");
            SoundManager.Play(SoundId.MatriarchGust);
            Vector2 from = at;
            float time = Mathf.Clamp(Vector2.Distance(from, aim) / 42f, 0.2f, 0.5f);
            for (float t = 0f; t < time; t += Time.deltaTime) {
                float k = t / time;
                at = Vector2.Lerp(from, aim, k) + Vector2.up * (4f * k * (1f - k) * 3.4f);
                // It comes down where he stood. Whoever runs in under it is safe.
                if (k > 0.88f && !hookHit.gameObject.activeSelf) hookHit.gameObject.SetActive(true);
                yield return null;
            }
            at = aim;
            SoundManager.Play(SoundId.HammerFalls);
            Shake(0.22f, 2f);
            PixelSpark.Show(aim + Vector2.up * 0.4f, facing > 0, true);
            yield return new WaitForSeconds(0.08f);
            hookHit.gameObject.SetActive(false);
            if (last) {
                health.Staggered = true;
                clips.Play("bound");
                for (float t = 0f; t < bound; t += Time.deltaTime) {
                    if (Mathf.Repeat(t, 0.9f) < Time.deltaTime && t > 0.1f) SoundManager.PlayFrom(SoundId.WeaponPull, transform.position);
                    yield return null;
                }
                health.Staggered = false;
            } else yield return new WaitForSeconds(0.25f);
            SoundManager.PlayFrom(SoundId.Clang, aim);
            for (float t = 0f; t < 0.25f; t += Time.deltaTime) { at = Vector2.Lerp(aim, Foot, t / 0.25f); yield return null; }
            thrown = false;
        }
        hook.gameObject.SetActive(false);
        foreach (Transform l in links) l.gameObject.SetActive(false);
        clips.Play("idle");
    }

    private void LateUpdate() {
        if (!swings && !thrown) return;
        // While she swings it the foot is up.
        Vector2 foot = Foot;
        if (swings) at = foot + new Vector2(Mathf.Cos(-swing) * facing, Mathf.Sin(-swing)) * 2.1f;
        at.y = Mathf.Max(at.y, thrown ? Floor : Floor + 1.2f);
        float dot = 1f / PixelWorld.DotsPerUnit;
        Vector3 Dot(Vector2 p) => new(Mathf.Round(p.x / dot) * dot, Mathf.Round(p.y / dot) * dot, 0f);
        hook.position = Dot(at);
        hook.rotation = Quaternion.Euler(0f, 0f, swings ? Mathf.Round(-swing * facing * Mathf.Rad2Deg / 90f) * 90f + 90f : 0f);
        Vector2 ring = at + (swings ? (foot - at).normalized : Vector2.up) * 1.9f * (swings ? 0.4f : 1f);
        // As many links as the way is long.
        int need = Mathf.Clamp(Mathf.CeilToInt(Vector2.Distance(foot, ring) / 0.5f), 1, links.Length);
        for (int i = 0; i < links.Length; i++) {
            bool shows = i < need;
            if (links[i].gameObject.activeSelf != shows) links[i].gameObject.SetActive(shows);
            if (shows) links[i].position = Dot(Vector2.Lerp(foot, ring, (i + 0.5f) / need));
        }
    }

    private IEnumerator Gale() {
        yield return Up();
        bool left = player.position.x > Middle;
        yield return Land(left ? Left + 4f : Right - 4f, 0.8f);
        Face(left ? 1 : -1);
        clips.Play("crouch", Windup(0.8f));
        SoundManager.Play(SoundId.MatriarchCry);
        yield return new WaitForSeconds(Windup(0.8f));
        clips.Play("beat");
        WindStream gale = gales[left ? 0 : 1];
        gale.gameObject.SetActive(true);
        float next = 0.5f, beats = 0f;
        bool high = Random.value < 0.5f;
        for (float t = 0f; t < blows; t += Time.deltaTime) {
            legs.Gust = facing * push * Mathf.Clamp01(t / 0.3f);
            if ((beats -= Time.deltaTime) < 0f) { beats = 0.45f; SoundManager.Play(SoundId.MatriarchGust); Shake(0.12f, 0.6f); }
            if ((next -= Time.deltaTime) < 0f) {
                next = phase == 1 ? 0.85f : 0.68f;
                // One to jump over, one to stay under.
                Instantiate(stonePrefab, new Vector3(left ? Left - 3f : Right + 3f, Floor + (high ? 3.7f : 0.7f), 0f), Quaternion.identity).Fly(new Vector2(facing * 15f, 0f));
                high = !high;
            }
            yield return null;
        }
        legs.Gust = 0f;
        gale.gameObject.SetActive(false);
        // Out of breath.
        clips.Play("land", 1f);
        yield return new WaitForSeconds(1f);
        clips.Play("idle");
    }

    private IEnumerator Kites() {
        yield return Up();
        yield return Fly(new Vector2(Middle, Floor + 8.5f), 0.7f);
        SoundManager.Play(SoundId.MatriarchCry);
        for (int wave = 0, waves = phase == 3 ? 2 : 1; wave < waves; wave++) {
            int n = 3 + phase;
            float apart = 5.2f, him = Mathf.Clamp(player.position.x, Left + 2f, Right - 2f);
            for (int i = 0; i < n; i++) {
                // The first on him, the next to both sides, further and further out.
                float x = him + (i + 1) / 2 * apart * (i % 2 == 0 ? 1f : -1f);
                if (x < Left + 1f || x > Right - 1f) continue;
                Instantiate(kitePrefab, Vector3.zero, Quaternion.identity).Fall(x, Floor, x > Middle ? 1 : -1, 0.9f, this);
                yield return new WaitForSeconds(0.2f);
            }
            yield return new WaitForSeconds(1.2f);
        }
        yield return Land(player.position.x > Middle ? Left + 6f : Right - 6f, 0.8f);
        yield return new WaitForSeconds(0.4f);
    }

    // One of them is loose.
    public void Lost(Vector2 where) {
        if (!Fighting || health.IsDead) return;
        health.TakeDamage(Mathf.RoundToInt(freed), where);
    }

    private IEnumerator Tear() {
        yield return Up();
        yield return Land(Middle, 0.7f);
        Cry(1.6f);
        SoundManager.Play(SoundId.BossSlam);
        for (float t = 0f; t < 1.6f; t += Time.deltaTime) {
            if (Mathf.Repeat(t, 0.4f) < Time.deltaTime) { SoundManager.Play(SoundId.Clang); Shake(0.4f, 1.5f + t * 1.5f); }
            yield return null;
        }
        SoundManager.Play(SoundId.Break);
        Shake(1.2f, 3f);
        rising.Set(true);
        rain ??= StartCoroutine(Rain());
        yield return new WaitForSeconds(0.8f);
    }

    // What the nest passes on its way up falls past it.
    private IEnumerator Rain() {
        while (true) {
            yield return new WaitForSeconds(Random.Range(2.6f, 3.6f));
            float x = Mathf.Clamp(player.position.x + Random.Range(-4f, 4f), Left + 1f, Right - 1f);
            Instantiate(stonePrefab, new Vector3(x, Floor + 19f, 0f), Quaternion.identity).Drop(Floor, 1f);
        }
    }

    protected override void Cleared() {
        foreach (DivingKite k in FindObjectsByType<DivingKite>(FindObjectsSortMode.None)) k.Leave();
        foreach (GaleStone s in FindObjectsByType<GaleStone>(FindObjectsSortMode.None)) Destroy(s.gameObject);
        rising.Set(false);
    }

    // She looks up. Everything she had sewn into her wings goes, and this time she lets it.
    protected override IEnumerator Ending() {
        clips.Play("dead", 4.2f);
        for (float t = 0f, next = 1.2f; t < 5f; t += Time.deltaTime) {
            transform.position = new Vector3(Mathf.MoveTowards(transform.position.x, Inside(transform.position.x), 12f * Time.deltaTime), Mathf.MoveTowards(transform.position.y, Floor, 12f * Time.deltaTime), 0f);
            glow.intensity = light0 * Mathf.Lerp(2f, 0f, t / 4f);
            if (t > next && t < 3.8f) {
                next = t + 0.24f;
                DivingKite k = Instantiate(kitePrefab, transform.position + new Vector3(Random.Range(-3f, 3f), Random.Range(1.5f, 5f), 0f), Quaternion.identity);
                k.Leave();
            }
            yield return null;
        }
    }
}

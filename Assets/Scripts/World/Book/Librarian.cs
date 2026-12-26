using System.Collections;
using UnityEngine;

// It has written down everything that ever happened, and so it has come to believe that things happen because it writes them. In this book it is right.
// Every move is a sentence first. Whoever reads knows what is coming, and the sentence itself is ground and roof: over the thorns, under the quills.
//   FROM THE LEFT / RIGHT   quills along the line, one low, one high. He jumps.
//   FROM ABOVE              quills on marks. He stands between them or under the words.
//   FROM BELOW              the whole line is crossed out. Only the words above it are still ground.
//   HE COMES                it comes itself, bill first. If it misses, the bill is stuck, and then every blow counts twice.
//   HE IS DEAD              at the end, slowly. He has to strike the last word before it is finished.
// From the second part on it changes its mind: it crosses a word out and writes another above it.
public class Librarian : RegionBoss {
    [Header("Hers")]
    [SerializeField] private Sentence line;
    [SerializeField] private DeadWord dead;
    [SerializeField] private InkQuill quillPrefab;
    [SerializeField] private EnemyHitbox bill;
    [SerializeField] private SpriteRenderer stroke, thorns;
    [SerializeField] private Sprite[] grows;
    [SerializeField] private EnemyHitbox prick;
    [SerializeField] private BoxCollider2D pricks;

    [Header("Moves")]
    [SerializeField] private float above = 5f;
    [SerializeField] private float strides = 9f, quillSpeed = 17f, lungeSpeed = 31f, stuckFor = 2.5f, fuse = 0.7f, stands = 0.9f, letterTime = 0.85f;
    [SerializeField] private int deadly = 40, strikes = 3;

    // What will really happen: whoever plays it for a test reads it here, like he does on the page.
    public string Means { get; private set; } = "";
    public Sentence Line => line;

    private bool greeted, snapped;
    private int struck;

    protected override float Margin => 3.5f;
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "SIDE", "ABOVE", "BELOW", "COMES" } : phase == 2 ? new[] { "SIDE", "ABOVE", "BELOW", "COMES", "SIDE" } : new[] { "SIDE", "ABOVE", "BELOW", "COMES", "DEAD" };
    protected override string Opener(int phase) => phase == 3 ? "DEAD" : "BELOW";

    protected override void Awake() {
        // What it writes stays where it is written.
        foreach (Transform t in new[] { line.transform, dead.transform, stroke.transform, thorns.transform }) t.SetParent(null, true);
        dead.Struck += () => struck++;
        base.Awake();
        // It does not die before it has written its last word.
        health.Holds = 0.27f;
    }

    protected override void OnDestroy() {
        foreach (Component c in new Component[] { line, dead, stroke, thorns }) if (c != null) Destroy(c.gameObject);
        base.OnDestroy();
    }

    protected override void Quiet() {
        bill.gameObject.SetActive(false);
        stroke.enabled = false;
        thorns.gameObject.SetActive(false);
        dead.gameObject.SetActive(false);
        health.Staggered = false;
    }

    protected override void Update() {
        string now = clips.Now;
        // It walks past him, that is no attack.
        contact.enabled = now == "idle";
        bool low = now is "stuck" or "stagger" or "lunge" or "snap";
        hurtbox.offset = low ? new Vector2(1.6f, 2f) : new Vector2(0.4f, 3.3f);
        hurtbox.size = low ? new Vector2(5f, 4f) : new Vector2(3.6f, 6f);
    }

    protected override IEnumerator Do(string move) {
        if (!greeted) {
            greeted = true;
            const string hello = "YOU ARE NOT IN HERE";
            float there = Beside(hello);
            clips.Play("write");
            yield return line.Write(hello, there, Floor + above, 0.06f);
            clips.Play("read", 0.5f);
            yield return new WaitForSeconds(0.9f);
            StartCoroutine(line.Fade(0.4f));
            yield return new WaitForSeconds(0.7f);
        }
        if (move == "DEAD") { yield return Dead(); yield break; }
        yield return Snaps();
        yield return Walks();
        if (move == "COMES") { yield return Comes(); yield break; }

        if (move == "SIDE") move = player.position.x > Middle ? "THE LEFT" : "THE RIGHT";
        string text = "FROM " + move;
        float pace = Windup(phase == 1 ? 0.075f : 0.06f);
        float place = Beside(text);
        clips.Play("write");
        yield return line.Write(text, place, Floor + above, pace);
        if (phase > 1 && (Doing == "BELOW" && phase == 2 || Random.value < 0.55f)) {
            // It thinks better of it.
            string other = move == "ABOVE" ? "BELOW" : move == "BELOW" ? "ABOVE" : move == "THE LEFT" ? "RIGHT" : "LEFT";
            yield return new WaitForSeconds(0.25f);
            clips.Play("cross", 0.36f);
            yield return line.Cross(text, text.LastIndexOf(' ') + 1, text.Length, 0.3f);
            clips.Play("write");
            yield return line.Above(other, 0.07f);
            move = other is "LEFT" or "RIGHT" ? "THE " + other : other;
        }
        Means = move;
        line.Mean();
        clips.Play("read", 0.4f);
        SoundManager.PlayFrom(SoundId.ArchivistStaff, transform.position);
        yield return new WaitForSeconds(Windup(0.45f));
        yield return move == "ABOVE" ? Above() : move == "BELOW" ? Below() : Sides(move == "THE LEFT");
        Means = "";
        clips.Play("idle");
        yield return line.Fade(0.7f);
    }

    // It writes in front of its bill, never behind its own back. Gives back the middle of the line and turns that way.
    private float Beside(string text) {
        float half = line.Width(text) * 0.5f, me = transform.position.x, room = 4.6f + half;
        bool right = me < Middle;
        Face(right ? 1 : -1);
        return right ? Mathf.Min(me + room, Right - half - 0.5f) : Mathf.Max(me - room, Left + half + 0.5f);
    }

    // The bill is quicker than the quill. Whoever stands right under it is not written about first.
    private IEnumerator Snaps() {
        if (snapped || Gap > 4.6f || player.position.y > Floor + 3f) { snapped = false; yield break; }
        snapped = true;
        Face();
        float tell = Windup(0.62f);
        clips.Play("tell", tell);
        SoundManager.PlayFrom(SoundId.EnemyTell, transform.position);
        yield return new WaitForSeconds(tell);
        clips.Play("snap", 0.3f);
        SoundManager.PlayFrom(SoundId.LampEaterSnap, transform.position);
        yield return Hit(bill, 0.16f);
        yield return new WaitForSeconds(0.45f);
    }

    // It never hurries. It only wants enough paper in front of it for a line.
    private IEnumerator Walks() {
        float me = transform.position.x, near = Left + 7.5f, far = Right - 7.5f;
        if (me < near || me > far) yield break;
        float to = Mathf.Abs(player.position.x - near) > Mathf.Abs(player.position.x - far) ? near : far;
        // Not across the whole page.
        if (Mathf.Abs(to - me) > 14f) to = to == near ? far : near;
        clips.Play("walk");
        int way = to > transform.position.x ? 1 : -1;
        Face(way);
        for (float t = 0f; t < 2.2f && (to - transform.position.x) * way > 0f; t += Time.deltaTime) {
            Go(transform.position.x + way * strides * Time.deltaTime, Floor);
            yield return null;
        }
        clips.Play("idle");
    }

    private IEnumerator Sides(bool left) {
        int n = phase == 1 ? 4 : 5;
        bool high = false;
        for (int i = 0; i < n; i++) {
            InkQuill q = Instantiate(quillPrefab);
            q.Fly(new Vector2(left ? Left - 3f : Right + 3f, Floor + (high ? above + 0.8f : 0.8f)), (left ? 1f : -1f) * quillSpeed, (Right - Left + 8f) / quillSpeed);
            high = !high;
            yield return new WaitForSeconds(Windup(0.55f));
        }
        // Until the last one has gone by.
        yield return new WaitForSeconds(1.5f);
    }

    private IEnumerator Above() {
        for (int wave = 0, waves = phase == 1 ? 2 : 3; wave < waves; wave++) {
            float him = player.position.x, shift = wave % 2 == 0 ? 0f : 1.7f;
            for (int i = -3; i <= 3; i++) {
                float x = him + shift + i * 3.4f;
                if (x > Left && x < Right) Instantiate(quillPrefab).Fall(x, Floor + 21f, Windup(0.85f));
            }
            yield return new WaitForSeconds(Windup(1.15f));
        }
        yield return new WaitForSeconds(0.5f);
    }

    private IEnumerator Below() {
        float a = Left - 1f, b = Right + 1f, from = transform.position.x;
        stroke.enabled = true;
        SoundManager.Play(SoundId.MirrorSlash);
        for (float t = 0f; t < 0.35f; t += Time.deltaTime) { Lay(stroke, Mathf.Lerp(from, a, t / 0.35f), Mathf.Lerp(from, b, t / 0.35f)); yield return null; }
        Lay(stroke, a, b);
        float wait = Windup(fuse);
        for (float t = 0f; t < wait; t += Time.deltaTime) { stroke.color = new Color(1f, 1f, 1f, t > wait * 0.5f && Mathf.Repeat(t, 0.12f) < 0.05f ? 0.35f : 1f); yield return null; }
        stroke.enabled = false;
        thorns.gameObject.SetActive(true);
        SoundManager.Play(SoundId.WraithGrasp);
        Shake(0.3f, 1.4f);
        pricks.size = new Vector2(b - a, 1.1f);
        pricks.offset = new Vector2((b - a) * 0.5f, 0.55f);
        for (float t = 0f; t < stands; t += Time.deltaTime) {
            float k = t / stands;
            thorns.sprite = grows[k < 0.08f ? 0 : k < 0.16f ? 1 : k < 0.88f ? 2 : 0];
            Lay(thorns, a, b);
            pricks.enabled = k > 0.08f && k < 0.88f;
            yield return null;
        }
        thorns.gameObject.SetActive(false);
    }

    private void Lay(SpriteRenderer r, float a, float b) {
        r.transform.position = new Vector3(Mathf.Round(a * 16f) / 16f, Floor, 0f);
        r.size = new Vector2(Mathf.Max(b - a, 0.1f), r.sprite.bounds.size.y);
    }

    private IEnumerator Comes() {
        float place = Beside("HE COMES");
        clips.Play("write");
        yield return line.Write("HE COMES", place, Floor + above, Windup(0.08f));
        line.Mean();
        for (int i = 0, n = phase == 3 ? 2 : 1; i < n; i++) {
            Face();
            float tell = i > 0 ? 0.55f : Windup(0.8f);
            clips.Play("tell", tell);
            SoundManager.PlayFrom(SoundId.LibrarianCry, transform.position);
            for (float t = 0f; t < tell; t += Time.deltaTime) { if (t < tell - 0.25f) Face(); yield return null; }
            // On the words he is no safer: then it comes down on him, and the words break.
            if (player.position.y > Floor + 3.4f) yield return Leaps(); else yield return Lunges();
            Shake(0.2f, 1.6f);
            SoundManager.Play(SoundId.WardenSlam);
            PixelSpark.Show(new Vector2(transform.position.x + 3f * facing, Floor + 0.4f), facing > 0, true);
            clips.Play("stuck");
            bool last = i == n - 1;
            health.Staggered = true;
            yield return new WaitForSeconds(last ? stuckFor : 0.5f);
            health.Staggered = false;
        }
        clips.Play("idle");
        if (line.Stands) yield return line.Fade(0.5f);
    }

    private IEnumerator Lunges() {
        clips.Play("lunge");
        SoundManager.Play(SoundId.EnemyLunge);
        bill.gameObject.SetActive(true);
        // Through him and a little further, so that whoever jumped comes down behind it.
        float to = Inside(player.position.x + facing * 3f);
        while ((to - transform.position.x) * facing > 0.05f) {
            Go(Mathf.MoveTowards(transform.position.x, to, lungeSpeed * Time.deltaTime), Floor);
            yield return null;
        }
        bill.gameObject.SetActive(false);
    }

    private IEnumerator Leaps() {
        clips.Play("leap", 0.62f);
        SoundManager.Play(SoundId.EnemyLunge);
        float from = transform.position.x, to = Inside(player.position.x - facing * 2.6f);
        bool broken = false;
        for (float t = 0f; t < 0.62f; t += Time.deltaTime) {
            float k = t / 0.62f;
            transform.position = new Vector3(Mathf.Lerp(from, to, k), Floor + 4f * k * (1f - k) * 9f, 0f);
            if (k > 0.72f && !broken) { broken = true; bill.gameObject.SetActive(true); }
            if (k > 0.85f && line.Stands) { line.Shatter(); SoundManager.Play(SoundId.Break); }
            yield return null;
        }
        Go(to, Floor);
        bill.gameObject.SetActive(false);
    }

    // The last word it wants to write. It takes its time over it.
    private IEnumerator Dead() {
        const string text = "HE IS DEAD";
        yield return Walks();
        float place = Beside(text);
        struck = 0;
        clips.Play("write");
        yield return line.Write("HE IS ", place - line.Width("DEAD") * 0.5f, Floor + above, 0.1f);
        float x = place - line.Width(text) * 0.5f;
        Vector2 span = line.Span(text, 6, text.Length);
        dead.Lie(new Vector2(x + (span.x + span.y) * 0.5f, Floor + above - 1.1f), new Vector2(span.y - span.x + 0.6f, 3f));
        SoundManager.Play(SoundId.KingWarn);
        int done = 6, seen = 0;
        while (done < text.Length) {
            Coroutine writes = StartCoroutine(line.Write(text[..(done + 1)], 0f, 0f, letterTime, done, true));
            float t = 0f;
            while (t < letterTime + 0.05f && struck == seen) { t += Time.deltaTime; yield return null; }
            if (struck > seen) {
                // Every blow spoils the letter it is at, and it has to begin that one again.
                StopCoroutine(writes);
                seen = struck;
                Shake(0.15f, 1f);
                clips.Play("cross", 0.3f);
                yield return new WaitForSeconds(0.25f);
                clips.Play("write");
                if (seen >= strikes) break;
                continue;
            }
            done++;
            Shake(0.12f, 0.8f);
            SoundManager.Play(SoundId.KingWarn);
        }
        dead.gameObject.SetActive(false);
        health.Holds = 0f;
        if (seen >= strikes) {
            // HE IS. That is all that is left of it.
            line.Lose(4);
            SoundManager.Play(SoundId.Break);
            StartCoroutine(Lets());
            Stagger(4.5f);
            yield break;
        }
        clips.Play("cry", 0.4f);
        yield return new WaitForSeconds(0.35f);
        SoundManager.Play(SoundId.BossSlam);
        Shake(0.6f, 3f);
        PlayerHealth him = player.GetComponentInParent<PlayerHealth>();
        if (him != null) him.TakeDamage(deadly, player.position + Vector3.right * facing);
        line.Shatter();
        yield return new WaitForSeconds(1.4f);
    }

    private IEnumerator Lets() {
        yield return new WaitForSeconds(2.6f);
        yield return line.Fade(0.8f);
    }

    protected override void Cleared() {
        foreach (InkQuill q in FindObjectsByType<InkQuill>(FindObjectsSortMode.None)) Destroy(q.gameObject);
        line.Clear();
        Quiet();
    }

    // Once it writes what is true.
    protected override IEnumerator Ending() {
        clips.Play("bow");
        while (transform.position.y > Floor + 0.01f) { transform.position = new Vector3(transform.position.x, Mathf.MoveTowards(transform.position.y, Floor, 16f * Time.deltaTime), 0f); yield return null; }
        yield return new WaitForSeconds(0.6f);
        yield return line.Write("I CUT HIM OUT", Beside("I CUT HIM OUT"), Floor + above, 0.13f);
        yield return new WaitForSeconds(1.2f);
        clips.Play("dead", 1.6f);
        for (float t = 0f; t < 2f; t += Time.deltaTime) { glow.intensity = light0 * Mathf.Lerp(2f, 0f, t / 1.6f); yield return null; }
        StartCoroutine(line.Fade(0.8f));
    }
}

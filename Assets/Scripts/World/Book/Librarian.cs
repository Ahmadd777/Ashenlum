using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// It has written down everything that ever happened, and so it has come to believe that things happen because it writes them. In this book it is right.
// She is as big as the book is for him: a head, a wing and a pen are all of her that fits on the page, and no blow of his means anything to her.
// What can be hurt is what she writes. Every sentence ends with a red word, and the red word is true for as long as it stands there:
//   THEN CAME RAIN          quills fall wherever no black words are over him. The red word hangs in the open.
//   IT GREW THORNS          the ground under him turns into thorns. Black words are ground, and red letters can be bounced on.
//   THERE WAS WIND          it blows him to the edge of the page, and the red word stands where it comes from.
//   AND IT WAS NIGHT        nobody sees anything but his flame, the red letters, and a glint before each quill.
//   WIND AND RAIN           both, until he has taken one of them away.
//   HE IS DEAD              she writes it letter by letter. As fast as he strikes them off she writes them again, until she gives up.
// He finishes the last sentence himself: HE IS.
public class Librarian : RegionBoss {
    [Header("What there is of her")]
    [SerializeField] private Transform head;
    [SerializeField] private SpriteRenderer pupil, pen, bill;
    [SerializeField] private EnemyHitbox peck;
    [Tooltip("Every picture of her head, and where the eye is in it")] [SerializeField] private Sprite[] poses;
    [SerializeField] private Vector2[] eyes;
    [SerializeField] private float looks = 0.42f;

    [Header("What she writes")]
    [SerializeField] private Sentence line;
    [SerializeField] private RedWord red, second;
    [SerializeField] private DeadWord stop;
    [SerializeField] private float blackPace = 0.045f, redPace = 0.17f, letterTime = 1f;
    [SerializeField] private int deadly = 35, spoils = 8;
    [Tooltip("What a letter of the last word takes: less, because she is quick with it")] [SerializeField] private int thin = 6;

    [Header("What comes of it")]
    [SerializeField] private InkQuill quillPrefab;
    [SerializeField] private PageWind wind;
    [SerializeField] private PageNight night;
    [SerializeField] private SpriteRenderer glint, stroke, thorns, margin;
    [SerializeField] private Sprite[] grows;
    [SerializeField] private BoxCollider2D pricks, marginPricks;
    [SerializeField] private float rainEvery = 0.34f, thornsHalf = 6f, blows = 5.5f, quillSpeed = 23f;
    [Tooltip("How long a word stands before she pecks at whoever hides, in each part")] [SerializeField] private float[] patience = { 5f, 3.8f, 3f };

    // What a test player may know, because it is there to be seen.
    public Sentence Line => line;
    public IEnumerable<RedLetter> Letters { get { foreach (RedLetter l in red.Letters) yield return l; foreach (RedLetter l in second.Letters) yield return l; } }
    public float Pecks { get; private set; } = float.NaN;
    public Vector2 Grows { get; private set; }
    public DeadWord Stop => stop;
    public string Reads { get; private set; } = "";

    private static bool met;

    private Vector2 home, off, penAt;
    private SpriteRenderer look;
    private int full, done, fell;
    private float from, goal, blink, count;
    private bool pays, writes;

    // The parts are not counted in blows but in words.
    protected override int Part => done < 2 ? 1 : done < 4 ? 2 : 3;
    protected override float[] Marks => new[] { 0.67f, 0.34f };
    protected override string[] Moves(int phase) => phase == 1 ? new[] { "RAIN", "THORNS" } : phase == 2 ? new[] { "WIND", "NIGHT" } : new[] { "BOTH", "DEAD" };
    // Nothing is drawn by lot: it is one text, and it is read from the beginning.
    private static readonly string[] text = { "RAIN", "THORNS", "WIND", "NIGHT", "BOTH", "DEAD" };

    private Rect Page => new(Left + 0.4f, Floor - 4.75f, Right - Left - 0.9f, 22.5f);

    protected override void Awake() {
        base.Awake();
        look = sprite;
        home = new Vector2(Left + 1.7f, Floor + 18f);
        off = new Vector2(-17f, 9f);
        health.Meets = (damage, _) => pays ? damage : 0;
        red.Fell += _ => Pays();
        second.Fell += _ => Pays();
        stop.Struck += () => fell = 99;
        line.Held = true;
        bill.gameObject.SetActive(false);
        Hang();
    }

    protected override void Quiet() {
        pen.enabled = false;
        bill.gameObject.SetActive(false);
        stroke.enabled = glint.enabled = false;
        thorns.gameObject.SetActive(false);
        margin.gameObject.SetActive(false);
        stop.gameObject.SetActive(false);
        Pecks = float.NaN;
        Grows = Vector2.zero;
    }

    protected override void Update() {
        // She is a picture in the background. Nobody bumps into her.
        contact.enabled = false;
        if (clips.Now != "idle") blink = 2f;
        else if ((blink -= Time.deltaTime) < 0f) { blink = Random.Range(2.5f, 5f); StartCoroutine(Blinks()); }
        if (writes) penAt = line.Nib;
        if (pen.enabled) pen.transform.position = Snap(penAt);
        Hang();
    }

    private IEnumerator Blinks() {
        clips.Play("blink", 0.16f);
        yield return new WaitForSeconds(0.2f);
        if (clips.Now == "blink") clips.Play("idle");
    }

    protected override void LateUpdate() {
        base.LateUpdate();
        // The dark in her eye goes where he goes. That is how he knows it is about him.
        int i = System.Array.IndexOf(poses, look.sprite);
        pupil.enabled = i >= 0 && player != null && !health.IsDead && look.color.a > 0.9f && clips.Now != "bow" && !(clips.Now == "blink");
        if (!pupil.enabled) return;
        Vector2 eye = (Vector2)head.position + eyes[i], to = (Vector2)player.position - eye;
        pupil.transform.position = Snap(eye + Vector2.ClampMagnitude(to * 0.1f, looks));
    }

    private void Hang() => head.position = Snap(home + off);
    private static Vector3 Snap(Vector2 v) => new(Mathf.Round(v.x * 16f) / 16f, Mathf.Round(v.y * 16f) / 16f, 0f);

    private IEnumerator Leans(Vector2 to, float time) {
        Vector2 a = off;
        for (float t = 0f; t < time; t += Time.deltaTime) { off = Vector2.Lerp(a, to, Mathf.SmoothStep(0f, 1f, t / time)); yield return null; }
        off = to;
    }

    // WHAT IT COSTS HER

    // Every letter is worth the same share of what this word is worth.
    private void Pays() {
        fell++;
        if (count > 0f) Falls(Mathf.Max(goal, from - (from - goal) * fell / count));
        Shake(0.15f, 1f);
    }

    private void Falls(float share) {
        int damage = health.CurrentHP - Mathf.Max(1, Mathf.RoundToInt(full * share));
        if (damage <= 0) return;
        pays = true;
        health.TakeDamage(damage, player.position);
        pays = false;
    }

    // THE FIGHT

    protected override IEnumerator Enter() {
        full = health.CurrentHP;
        yield return new WaitForSeconds(0.5f);
        SoundManager.Play(SoundId.ArchivistStaff);
        yield return Leans(Vector2.zero, met ? 1f : 2.2f);
        if (!met) {
            // She looks him up. He is not there.
            yield return new WaitForSeconds(0.5f);
            clips.Play("write");
            yield return PenTo(new Vector2(Middle - 7f, Floor + 4f), 0.5f);
            yield return Black("YOU ARE NOT IN HERE", Middle + 4f, 5f, 0.07f);
            yield return PenAway();
            clips.Play("read", 0.6f);
            yield return new WaitForSeconds(1.3f);
            StartCoroutine(line.Fade(0.4f));
        }
        met = true;
        Cry(0.9f);
        Named();
        yield return new WaitForSeconds(1.1f);
    }

    // A word less. She has never had to take one back.
    protected override IEnumerator Turns() {
        clips.Suit = "2";
        yield return null;
    }

    protected override IEnumerator Rest() { yield return new WaitForSeconds(phase == 1 ? 0.15f : 0.05f); }

    protected override IEnumerator Do(string move) {
        move = text[Mathf.Min(done, text.Length - 1)];
        if (move == "DEAD") { yield return Dead(); yield break; }
        float left = Left, floor = Floor;
        clips.Play("write");
        Reads = move;
        switch (move) {
            case "RAIN": yield return Says("THEN CAME", left + 9.8f, 5f, "RAIN", left + 31f, 0.5f); break;
            case "THORNS": yield return Says("IT GREW", left + 9.2f, 4.6f, "THORNS", left + 29.6f, 3f); break;
            case "WIND": yield return Says("THERE WAS", left + 10.4f, 5f, "WIND", left + 31f, 2.6f); break;
            case "NIGHT": yield return Says("AND IT WAS", left + 10.2f, 5f, "NIGHT", left + 29.4f, 1.6f); break;
            default: yield return Both(); break;
        }
        // Now it is true.
        clips.Play("read", 0.4f);
        SoundManager.Play(SoundId.KingWarn);
        Shake(0.3f, 1.2f);
        var acts = new List<Coroutine>();
        if (move == "RAIN") acts.Add(StartCoroutine(Rain(red)));
        if (move == "THORNS") acts.Add(StartCoroutine(Thorns()));
        if (move == "WIND") acts.Add(StartCoroutine(Wind(red, 1f)));
        if (move == "NIGHT") acts.Add(StartCoroutine(Night()));
        if (move == "BOTH") { acts.Add(StartCoroutine(Wind(red, 0.7f))); acts.Add(StartCoroutine(Rain(second, 1.5f))); }
        acts.Add(StartCoroutine(Hunts()));
        for (float t = 0f; red.Left + second.Left > 0; t += Time.deltaTime) {
            if (t > 0.6f && clips.Now == "read") clips.Play("idle");
            yield return null;
        }

        // It is not true any more, from this very moment.
        foreach (Coroutine c in acts) StopCoroutine(c);
        Reads = "";
        Over();
        Falls(goal);
        done++;
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.12f);
        SoundManager.Play(SoundId.LibrarianCry);
        Shake(0.5f, 2.2f);
        clips.Play("hurt", 0.9f);
        StartCoroutine(Leans(Vector2.zero, 0.4f));
        StartCoroutine(line.Fade(0.9f));
        yield return new WaitForSeconds(1.5f);
    }

    private void Over() {
        foreach (InkQuill q in FindObjectsByType<InkQuill>(FindObjectsSortMode.None)) Destroy(q.gameObject);
        wind.Lull();
        night.Falls(false);
        Quiet();
    }

    // Something in black that he can stand on or under, and one word in red.
    private IEnumerator Says(string black, float x, float y, string word, float redX, float foot) {
        from = health.Normalized;
        goal = done == 0 ? 0.84f : done == 1 ? 0.67f : done == 2 ? 0.52f : 0.34f;
        count = word.Length;
        fell = 0;
        yield return PenTo(new Vector2(x - line.Width(black) * 0.5f, Floor + y - 1f), 0.4f);
        yield return Black(black, x, y, Windup(blackPace));
        yield return Red(red, word, redX, foot, Windup(redPace));
        yield return PenAway();
    }

    private IEnumerator Both() {
        from = health.Normalized;
        goal = 0.15f;
        count = 8;
        fell = 0;
        float x = Left;
        yield return PenTo(new Vector2(x + 2f, Floor + 2f), 0.4f);
        yield return Red(red, "WIND", x + 10.2f, 2.4f, 0.16f);
        yield return Black("AND", x + 20.6f, 5f, 0.06f);
        yield return Red(second, "RAIN", x + 31.6f, 0.5f, 0.16f);
        yield return PenAway();
    }

    // THE PEN

    private IEnumerator PenTo(Vector2 to, float time) {
        if (!pen.enabled) { penAt = to + new Vector2(16f, 20f); pen.transform.position = Snap(penAt); pen.enabled = true; }
        Vector2 a = penAt;
        for (float t = 0f; t < time; t += Time.deltaTime) { penAt = Vector2.Lerp(a, to, Mathf.SmoothStep(0f, 1f, t / time)); yield return null; }
        penAt = to;
    }

    private IEnumerator PenAway() {
        yield return PenTo(penAt + new Vector2(12f, 24f), 0.35f);
        pen.enabled = false;
    }

    private IEnumerator Black(string text, float x, float y, float pace) {
        writes = true;
        yield return line.Write(text, x, Floor + y, pace);
        writes = false;
    }

    // He need not wait until she has finished: a letter is there as soon as it is there.
    private IEnumerator Red(RedWord word, string text, float x, float foot, float pace) {
        word.Place(text, x, Floor + foot);
        for (int i = 0; i < text.Length; i++) yield return Letter(word, text, i, pace);
    }

    private IEnumerator Letter(RedWord word, string text, int i, float pace) {
        Vector2 a = word.Spot(text, i);
        float wide = word.Width(text[i].ToString());
        yield return PenTo(a + new Vector2(0f, 2.6f), Mathf.Min(0.1f, pace * 0.3f));
        for (float t = 0f; t < pace; t += Time.deltaTime) {
            float k = t / pace;
            penAt = a + new Vector2(wide * k, 2.7f * Mathf.Abs(Mathf.Cos(k * Mathf.PI * 2.5f)));
            yield return null;
        }
        word.Put(text, i, 0);
        Shake(0.1f, 0.7f);
    }

    // WHAT COMES TRUE

    private IEnumerator Rain(RedWord word, float slower = 1f) {
        for (int n = 0; word.Left > 0; n++) {
            // Every other one is meant for him.
            float x = n % 2 == 0 ? player.position.x : Random.Range(Left + 0.5f, Right - 0.5f);
            Instantiate(quillPrefab).Fall(Mathf.Clamp(x, Left + 0.3f, Right - 0.3f), Floor + 20f, Windup(0.9f));
            yield return new WaitForSeconds(Windup(rainEvery * slower));
        }
    }

    private IEnumerator Thorns() {
        while (red.Left > 0) {
            float x = player.position.x, a = Mathf.Max(Left - 1f, x - thornsHalf), b = Mathf.Min(Right + 1f, x + thornsHalf);
            stroke.enabled = true;
            Grows = new Vector2(a, b);
            SoundManager.PlayFrom(SoundId.MirrorSlash, new Vector2(x, Floor));
            for (float t = 0f; t < 0.25f; t += Time.deltaTime) { Lay(stroke, Mathf.Lerp(x, a, t / 0.25f), Mathf.Lerp(x, b, t / 0.25f)); yield return null; }
            Lay(stroke, a, b);
            for (float t = 0f; t < 0.65f; t += Time.deltaTime) { stroke.color = new Color(1f, 1f, 1f, t > 0.3f && Mathf.Repeat(t, 0.12f) < 0.05f ? 0.35f : 1f); yield return null; }
            stroke.enabled = false;
            thorns.gameObject.SetActive(true);
            SoundManager.PlayFrom(SoundId.WraithGrasp, new Vector2(x, Floor));
            Shake(0.2f, 1f);
            pricks.size = new Vector2(b - a, 1.1f);
            pricks.offset = new Vector2((b - a) * 0.5f, 0.55f);
            for (float t = 0f; t < 0.85f; t += Time.deltaTime) {
                thorns.sprite = grows[t < 0.07f ? 0 : t < 0.14f ? 1 : t < 0.73f ? 2 : 0];
                Lay(thorns, a, b);
                pricks.enabled = t > 0.07f && t < 0.73f;
                yield return null;
            }
            thorns.gameObject.SetActive(false);
            Grows = Vector2.zero;
            // Room for two blows on the ground, or the word could only be struck from the air.
            yield return new WaitForSeconds(0.85f);
        }
    }

    private void Lay(SpriteRenderer r, float a, float b) {
        r.transform.position = new Vector3(Mathf.Round(a * 16f) / 16f, Floor, 0f);
        r.size = new Vector2(Mathf.Max(b - a, 0.1f), r.sprite.bounds.size.y);
    }

    private IEnumerator Wind(RedWord word, float strength) {
        // Where it carries him there is something waiting.
        margin.gameObject.SetActive(true);
        marginPricks.enabled = false;
        wind.Blow(-blows * strength, Page);
        SoundManager.Play(SoundId.WraithRise);
        for (float t = 0f; t < 0.7f; t += Time.deltaTime) { margin.sprite = grows[t < 0.35f ? 0 : 1]; Lay(margin, Left - 1f, Left + 2f); yield return null; }
        margin.sprite = grows[2];
        Lay(margin, Left - 1f, Left + 2f);
        marginPricks.enabled = true;
        for (int n = 0; word.Left > 0; n++) {
            if (strength >= 1f) Instantiate(quillPrefab).Fly(new Vector2(Right + 3f, Floor + (n % 3 == 2 ? 3.6f : 0.8f)), -quillSpeed, (Right - Left + 8f) / quillSpeed);
            yield return new WaitForSeconds(Windup(1.4f));
        }
        wind.Lull();
        margin.gameObject.SetActive(false);
    }

    private IEnumerator Night() {
        night.Falls(true);
        red.Order(46);
        SoundManager.Play(SoundId.WraithRise);
        yield return new WaitForSeconds(1f);
        for (int n = 0; red.Left > 0; n++) {
            bool left = Random.value < 0.5f;
            // At his height, but never under his feet.
            float y = n % 3 == 2 ? Mathf.Clamp(player.position.y, Floor + 0.8f, Floor + 6f) : Floor + 0.8f, x = left ? Left + 1.2f : Right - 1.2f;
            glint.transform.position = Snap(new Vector2(x, y));
            SoundManager.PlayFrom(SoundId.EnemyTell, new Vector2(x, y));
            for (float t = 0f; t < 0.75f; t += Time.deltaTime) { glint.enabled = Mathf.Repeat(t, 0.2f) < 0.13f; yield return null; }
            glint.enabled = false;
            Instantiate(quillPrefab).Fly(new Vector2(left ? Left - 3f : Right + 3f, y), (left ? 1f : -1f) * quillSpeed * 0.8f, (Right - Left + 8f) / (quillSpeed * 0.8f));
            yield return new WaitForSeconds(0.9f);
        }
    }

    // THE BILL. Whoever only hides is pecked at, and the words he hides under break. She never pecks at her own red word.
    private IEnumerator Hunts() {
        yield return new WaitForSeconds(patience[phase - 1]);
        while (true) {
            if (!Spares(player.position.x)) yield return Peck();
            yield return new WaitForSeconds(patience[phase - 1] * 0.6f);
        }
    }

    private bool Spares(float x) {
        foreach (RedLetter l in Letters) if (Mathf.Abs(l.Middle.x - x) < 3.6f) return true;
        return false;
    }

    private IEnumerator Peck() {
        clips.Play("tell", 0.45f);
        SoundManager.Play(SoundId.LibrarianCry);
        yield return new WaitForSeconds(0.25f);
        yield return Leans(new Vector2(-3f, 15f), 0.4f);
        float x = Mathf.Clamp(player.position.x, Left + 1.5f, Right - 1.5f), warn = Windup(0.55f);
        Pecks = x;
        for (float t = 0f; t < warn; t += Time.deltaTime) {
            Mark(x, Mathf.Repeat(t, 0.2f) < 0.13f ? 0.9f : 0.5f);
            // The point is already to be seen up there.
            bill.gameObject.SetActive(true);
            bill.transform.position = Snap(new Vector2(x, Floor + 15.5f + 0.8f * t / warn));
            yield return null;
        }
        bool broke = false;
        SoundManager.Play(SoundId.EnemyLunge);
        peck.gameObject.SetActive(true);
        for (float t = 0f; t < 0.13f; t += Time.deltaTime) {
            float y = Mathf.Lerp(16.3f, 0f, t / 0.13f);
            bill.transform.position = Snap(new Vector2(x, Floor + y));
            if (!broke && line.Stands && y < line.Top - Floor && x > line.Sides.x - 1.5f && x < line.Sides.y + 1.5f) { broke = true; line.Shatter(); SoundManager.Play(SoundId.Break); }
            yield return null;
        }
        if (!broke && line.Stands && x > line.Sides.x - 1.5f && x < line.Sides.y + 1.5f) { line.Shatter(); SoundManager.Play(SoundId.Break); }
        bill.transform.position = Snap(new Vector2(x, Floor));
        marker.enabled = false;
        Shake(0.35f, 2.2f);
        SoundManager.Play(SoundId.WardenSlam);
        IceBits.At(new Vector2(x, Floor + 0.2f), 10, 2f, 8f, new[] { Color.white, new Color(0.96f, 0.9f, 0.76f), new Color(0.2f, 0.16f, 0.36f) });
        yield return new WaitForSeconds(0.12f);
        peck.gameObject.SetActive(false);
        yield return new WaitForSeconds(0.4f);
        Pecks = float.NaN;
        for (float t = 0f; t < 0.4f; t += Time.deltaTime) { bill.transform.position = Snap(new Vector2(x, Floor + 19f * Mathf.SmoothStep(0f, 1f, t / 0.4f))); yield return null; }
        bill.gameObject.SetActive(false);
        clips.Play("idle");
        yield return Leans(Vector2.zero, 0.5f);
    }

    // THE LAST WORD

    private IEnumerator Dead() {
        const string word = "DEAD";
        float x = Left;
        clips.Play("write");
        yield return PenTo(new Vector2(x + 5f, Floor + 4f), 0.5f);
        yield return Black("HE IS", x + 9.5f, 5f, 0.12f);
        from = health.Normalized;
        goal = 0.01f;
        count = spoils;
        fell = 0;
        Reads = "DEAD";
        red.Tough = thin;
        red.Place(word, x + 25f, Floor + 0.7f);
        while (fell < spoils) {
            int next = -1;
            for (int i = 0; i < word.Length && next < 0; i++) if (red.At(i) == null) next = i;
            if (next < 0) {
                // It stands there. So it is true.
                yield return PenAway();
                clips.Play("cry", 0.4f);
                yield return new WaitForSeconds(0.3f);
                SoundManager.Play(SoundId.BossSlam);
                Shake(0.7f, 3f);
                PlayerHealth him = player.GetComponentInParent<PlayerHealth>();
                if (him != null) him.TakeDamage(deadly, player.position + Vector3.left);
                red.Drop();
                yield return new WaitForSeconds(1.6f);
                clips.Play("write");
                continue;
            }
            yield return Letter(red, word, next, letterTime);
            SoundManager.Play(SoundId.KingWarn);
        }
        Reads = "";
        // HE IS. More is not left of it, and the page is quiet.
        red.Drop();
        MusicDirector.Fight("");
        clips.Play("hurt", 1f);
        yield return PenAway();
        yield return new WaitForSeconds(1.2f);
        clips.Play("idle");
        float at = line.Sides.y + 1.2f;
        yield return PenTo(new Vector2(at, Floor + 2.8f), 1f);
        yield return new WaitForSeconds(0.3f);
        fell = 0;
        stop.Lie(new Vector2(at, Floor + 2.9f), new Vector2(2.2f, 2.2f));
        SoundManager.Play(SoundId.Paper);
        yield return PenAway();
        // The full stop is his.
        while (fell < 99) yield return null;
        IceBits.At(stop.transform.position, 16, 1f, 9f, new[] { new Color(0.98f, 0.55f, 0.42f), new Color(0.78f, 0.18f, 0.18f), new Color(0.5f, 0.08f, 0.16f) });
        stop.gameObject.SetActive(false);
        done++;
        pays = true;
        health.TakeDamage(9999, player.position);
    }

    protected override void Cleared() {
        red.Clear();
        second.Clear();
        wind.Lull();
        night.Falls(false);
        foreach (InkQuill q in FindObjectsByType<InkQuill>(FindObjectsSortMode.None)) Destroy(q.gameObject);
        Quiet();
    }

    // Once she writes what is true. Then she takes her glass off, and goes, and he may have the page.
    protected override IEnumerator Ending() {
        writes = false;
        yield return new WaitForSeconds(1.4f);
        clips.Play("bow");
        yield return line.Fade(0.8f);
        yield return PenTo(new Vector2(Middle - 6f, Floor + 4f), 0.9f);
        yield return Black("I CUT HIM OUT", Middle + 2f, 5f, 0.16f);
        yield return PenAway();
        yield return new WaitForSeconds(1.6f);
        StartCoroutine(line.Fade(1f));
        SoundManager.Play(SoundId.ArchivistStaff);
        yield return Leans(new Vector2(-17f, 9f), 2.6f);
        yield return new WaitForSeconds(0.4f);
    }
}

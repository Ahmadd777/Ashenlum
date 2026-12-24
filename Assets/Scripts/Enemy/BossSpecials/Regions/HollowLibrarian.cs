using System.Collections;
using UnityEngine;

// The Hollow Librarian belongs to the dark: while no lamp burns near it, blows go half through.
// Light one beside it and it is torn open. So the fight is about where, not only when.
//   Books   they rise round it and come one at a time.
//   Ink     the floor blackens where he will be, and it comes up.
//   Step    it is gone, and then it is beside him with the staff already moving.
//   Dark    it puts the lamps out. (phase 2)
//   Shelf   whole rows of ink cross the room. (phase 3)
public class HollowLibrarian : RegionBoss {
    [Header("Its own")]
    [SerializeField] private EnemyHitbox staff;
    [SerializeField] private Shard bookPrefab;
    [SerializeField] private Upthrust inkPrefab;
    [SerializeField] private OilLamp[] lamps;

    [Header("Timing")]
    [SerializeField] private float tornFor = 3f;
    [SerializeField] private int[] books = { 4, 6, 8 };
    [SerializeField] private float bookSpeed = 17f;
    [SerializeField] private float inkWarning = 0.8f;
    [SerializeField] private float spent = 1.3f;
    [SerializeField] private float hover = 1.4f;

    private float tornAt = -99f;

    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Books", "Ink", "Step" }
        : phase == 2 ? new[] { "Books", "Ink", "Step", "Dark" } : new[] { "Books", "Shelf", "Step", "Dark" };
    protected override string Opener(int phase) => phase == 2 ? "Dark" : "Shelf";

    protected override void Awake() {
        base.Awake();
        OilLamp.WasLit += Burnt;
    }

    protected override void OnDestroy() {
        base.OnDestroy();
        OilLamp.WasLit -= Burnt;
    }

    protected override void Update() {
        base.Update();
        // Veiled is half there. It has to look like it.
        bool veiled = Fighting && !health.IsDead && !health.Staggered && !OilLamp.InLight(transform.position);
        health.Veiled = veiled;
        if (Fighting && !health.IsDead && Doing != "Step") sprite.color = Color.Lerp(sprite.color, veiled ? new Color(0.62f, 0.66f, 0.85f, 0.72f) : Color.white, 6f * Time.deltaTime);
    }

    // It takes a moment before the same trick works again.
    private void Burnt(OilLamp lamp) {
        if (Time.time < tornAt + 9f || Vector2.Distance(lamp.transform.position, transform.position) > lamp.Radius + 1f) return;
        if (Stagger(tornFor)) tornAt = Time.time;
    }

    protected override void Quiet() {
        staff.gameObject.SetActive(false);
        hurtbox.enabled = true;
    }

    protected override void Cleared() {
        foreach (OilLamp l in lamps) l.Light();
    }

    protected override IEnumerator Do(string move) {
        switch (move) {
            case "Books": yield return Books(); break;
            case "Ink": yield return Ink(); break;
            case "Step":
                for (int i = phase; i > 0; i--) yield return Step(i == 1 ? spent : 0.25f);
                break;
            case "Dark": yield return Dark(); break;
            case "Shelf": yield return Shelf(); break;
        }
    }

    private IEnumerator Books() {
        clips.Play("fly");
        yield return Glide(new Vector2(Inside(transform.position.x), Floor + hover), 0.3f);
        Face();
        clips.Play("read", 0.4f);
        SoundManager.Play(SoundId.Paper);
        int n = books[phase - 1];
        float first = Windup(0.9f);
        for (int i = 0; i < n; i++) {
            float a = Mathf.Lerp(20f, 160f, n == 1 ? 0.5f : i / (n - 1f)) * Mathf.Deg2Rad;
            Vector3 at = transform.position + new Vector3(Mathf.Cos(a) * 4f, 2.6f + Mathf.Sin(a) * 3f, 0f);
            Shard book = Instantiate(bookPrefab, at, Quaternion.identity);
            book.LaunchAfter(first + i * 0.24f, () => ((Vector2)(player.position - book.transform.position)).normalized * bookSpeed);
        }
        yield return new WaitForSeconds(first);
        clips.Play("cast", 0.3f);
        for (int i = 0; i < n; i++) { SoundManager.Play(SoundId.BookThrow); yield return new WaitForSeconds(0.24f); }
        yield return Rest(spent);
    }

    private IEnumerator Ink() {
        Face();
        clips.Play("cast", 0.4f);
        Rigidbody2D body = player.GetComponentInParent<Rigidbody2D>();
        for (int i = 0; i < 2 + phase; i++) {
            // Where he is going, not where he is: standing still is an answer, running straight is not.
            float x = Mathf.Clamp(player.position.x + body.linearVelocity.x * 0.35f, Left + 0.8f, Right - 0.8f);
            Column(x, Windup(inkWarning));
            yield return new WaitForSeconds(Windup(0.55f));
        }
        yield return new WaitForSeconds(0.3f);
        yield return Rest(spent);
    }

    private IEnumerator Step(float rest) {
        SoundManager.Play(SoundId.LibrarianBlink);
        hurtbox.enabled = false;
        contact.gameObject.SetActive(false);
        clips.Play("fly");
        for (float t = 0f; t < 0.3f; t += Time.deltaTime) { sprite.color = new Color(0.4f, 0.45f, 0.7f, 1f - t / 0.3f); yield return null; }
        // Behind him if there is room, otherwise in front.
        float side = player.position.x > transform.position.x ? 1f : -1f;
        if (Mathf.Abs(Inside(player.position.x + side * 3f) - player.position.x) < 2f) side = -side;
        float x = player.position.x + side * 3f;
        for (float t = 0f; t < 0.25f; t += Time.deltaTime) { Mark(Inside(x), t * 3f); yield return null; }
        Go(x, Floor);
        Face();
        float tell = Windup(0.55f);
        clips.Play("raise", tell * 0.7f);
        for (float t = 0f; t < tell; t += Time.deltaTime) { sprite.color = new Color(1f, 1f, 1f, Mathf.Clamp01(t / 0.2f)); yield return null; }
        marker.enabled = false;
        hurtbox.enabled = true;
        clips.Play("sweep", 0.12f);
        SoundManager.Play(SoundId.ArchivistStaff);
        yield return Hit(staff, 0.16f);
        contact.gameObject.SetActive(true);
        yield return Rest(rest);
    }

    private IEnumerator Dark() {
        clips.Play("fly");
        yield return Glide(new Vector2(Middle, Floor + hover * 2f), 0.5f);
        Cry(0.6f);
        yield return new WaitForSeconds(0.6f);
        foreach (OilLamp l in lamps) l.PutOut();
        yield return new WaitForSeconds(0.5f);
        yield return Ink();
    }

    private IEnumerator Shelf() {
        int side = player.position.x > Middle ? -1 : 1;
        clips.Play("fly");
        yield return Glide(new Vector2(side > 0 ? Right : Left, Floor + hover), 0.6f);
        Face(-side);
        clips.Play("cast", 0.5f);
        // The rows come at him with one place left open: walk into it as they pass.
        float gap = Random.Range(3, 7);
        int i = 0;
        for (float x = side > 0 ? Right - 5f : Left + 5f; x > Left + 0.5f && x < Right - 0.5f; x -= side * 2.4f, i++) {
            if (i % 7 == (int)gap || i % 7 == 0) { yield return new WaitForSeconds(0.13f); continue; }
            Column(x, Windup(0.75f));
            yield return new WaitForSeconds(0.13f);
        }
        yield return new WaitForSeconds(0.8f);
        yield return Rest(spent + 0.3f);
    }

    private void Column(float x, float warning) => Instantiate(inkPrefab, new Vector3(x, Floor, 0f), Quaternion.identity).Rise(warning, 0.4f);

    // It ends every spell low, within reach of a sword.
    private IEnumerator Rest(float time) {
        clips.Play("spent");
        if (transform.position.y > Floor) yield return Glide(new Vector2(transform.position.x, Floor), 0.25f);
        yield return new WaitForSeconds(time);
    }
}

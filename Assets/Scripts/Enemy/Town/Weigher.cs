using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// The Weigher, first boss. Her arena is a pair of scales and she is the heavier one (Docs/study/WORLDS.md).
//   Drop     she goes up out of the picture, a shadow lies on one pan, she comes down on it. Whoever stands on the other pan is thrown
//            up over her, and her bill is stuck in the wicker: that is the moment to hit her.
//   Scoop    he is on her pan: the bill low, drawn back, and once along the floor. Jump it.
//   Hop      he is on the other pan: she jumps over the gap at him, and goes on with the short warning of what she wanted to do.
//   Pecks    three quick ones, each a step nearer.
// From a third of her life on the rope is going, and the pans do not hang still.
// Her mind (Docs/Studio/Design/05_minds.md, b2): she looks how he gets away from the lone Drop, strikes her irons twice, and the very next string is
// her answer: an eye is open under him, and then her shadow leaves him for where he always goes. Who stands still or turns round has fooled her.
// Between these she picks by where he stands, so he can call the one he likes.
// How she moves, second by second, is Docs/Studio/Animation/HANDOFF.md, "The Weigher's whole fight". Her weight is in the pictures: nothing stretches her.
public class Weigher : RegionBoss {
    [Header("Hers")]
    [SerializeField] private Scales scales;
    [SerializeField] private EnemyHitbox landing;
    [SerializeField] private EnemyHitbox scoop;
    [SerializeField] private IronWeight iron;
    [SerializeField] private float weight = 4f;
    [Tooltip("Until the fight begins, so that his pan hangs where he can step onto it")] [SerializeField] private float asleep = 1.7f;

    [Header("Drop")]
    [SerializeField] private float squatTime = 0.5f;
    [SerializeField] private float squatAgain = 0.25f;
    [SerializeField] private float above = 22f;
    [Tooltip("Out of the picture, in each part, and in the second Drop of a string")] [SerializeField] private float[] goneTime = { 0.7f, 0.53f, 0.51f };
    [SerializeField] private float goneAgain = 0.52f;
    [Tooltip("So long before she lands the shadow no longer follows him")] [SerializeField] private float[] stillTime = { 0.62f, 0.5f, 0.5f };
    [Tooltip("Stuck when he was thrown over her. He is in the air for a second and a half, and has to come down in time to use it")]
    [SerializeField] private float crossedTime = 2.8f;
    [Tooltip("Stuck when he only stepped aside, and when he stepped the other way than she expected")] [SerializeField] private float steppedTime = 0.9f;
    [SerializeField] private float fooledTime = 2f;

    [Header("Along the floor")]
    [SerializeField] private float drawTime = 0.5f;
    [Tooltip("The second and every later blow of a string, and every blow after a landing")] [SerializeField] private float[] againTimes = { 0.27f, 0.27f, 0.25f };
    [SerializeField] private float peckTell = 0.38f;
    [SerializeField] private float peckAgain = 0.27f;
    [SerializeField] private float hopHigh = 6f;
    [SerializeField] private int ironHurts = 9;
    [SerializeField] private float lastSway = 1.1f;

    [Header("Her mind")]
    [Tooltip("So far beside him the shadow goes, to the side he always steps to. No room there: to the other one")] [SerializeField] private float lead = 3.2f;
    [Tooltip("After she has left: so long the eye looks, then the shadow leaves him, and takes so long")] [SerializeField] private float looks = 0.3f, slides = 0.12f;
    [Tooltip("In the air and so fast towards the other pan when she lands: he was crossing")] [SerializeField] private float crossing = 3f;
    [Tooltip("Nearer than this on her pan: pecks. Further: sweeps")] [SerializeField] private float close = 4.5f;

    [Header("What flies about (WeigherBuilder)")]
    [SerializeField] private Sprite[] strawLand;
    [SerializeField] private Sprite[] strawHop, strawSkid, swingOne, swingTwo;
    [Tooltip("Where her belt is in each of her pictures: the irons swing on there after she has struck them")] [SerializeField] private Sprite[] beltOf;
    [SerializeField] private Vector2[] beltAt;

    [Tooltip("The eye in her shadow. Empty: the plain one PanEye makes itself")] [SerializeField] private PanEye.Clip[] eyeClips;

    private const float Leave = 0.42f, Falls = 0.17f, Lands = 0.15f, Swings = 0.035f;
    private static readonly float[] Splinters = { 0.04f, 0.05f, 0.06f, 0.07f, 0.08f, 0.09f }, Skids = { 0.035f, 0.045f, 0.055f, 0.065f, 0.075f };
    private const string Met = "met_weigher";

    private int side = 1;
    private bool stands = true, fresh, otherFoot;
    private SpriteRenderer swing;
    private Sprite[] swings;
    private float swungAt;
    private readonly Dictionary<Sprite, Vector2> belt = new();

    protected override float Floor => scales.Top(side);
    protected override float Left => scales.Centre(side) - Scales.HalfPan;
    protected override float Right => scales.Centre(side) + Scales.HalfPan;
    protected override float Margin => 2.2f;

    private enum Habit { None, Cross, StepLeft, StepRight }
    private Habit habit;
    private int others = 2;
    // taught: her first fall is for him to see what it is. soon: the last one showed her nothing, so she looks again after one string.
    private bool warned, taught, soon;
    private string before = "";
    public string Mind => $"{habit}{(warned ? " warned" : "")}{(taught ? "" : " new")}";
    public int Answers { get; private set; }
    public int Outwitted { get; private set; }

    protected override string[] Moves(int phase) => phase == 1 ? new[] { "Drop", "Scoop" } : new[] { "Drop", "Scoop", "Pecks", "DropScoop" };
    protected override string Opener(int phase) => "Drop";

    protected override void Forget() {
        habit = Habit.None;
        tap = 0;
        others = 2;
        warned = fooled = taught = soon = false;
        Answers = Outwitted = 0;
        before = "";
    }

    // The Drop she looks at, the Drop that answers it, and then one or two others by where he stands.
    protected override string Choose(List<string> may) {
        if (warned || others >= (Phase == 1 || soon ? 1 : 2)) return "Drop";
        if (Phase == 1) return "Scoop";
        string[] table = { "Pecks", "Scoop", Phase == 2 ? "DropScoop" : "Scoop" };
        int line = !SamePan ? 2 : Gap <= close ? 0 : 1;
        // Never the same twice running: then the next line.
        while (table[line] == before) line = (line + 1) % table.Length;
        return table[line];
    }

    private bool SamePan => scales.SideOf(player.position.x) == side;
    private int ToHim => player.position.x >= transform.position.x ? 1 : -1;
    // Her warnings get shorter with her life, and their sound has to end with them.
    private float Haste => squatTime / Windup(squatTime);

    protected override void Awake() {
        base.Awake();
        scales.Stand(side, asleep);
        for (int i = 0; i < beltOf.Length; i++) belt[beltOf[i]] = beltAt[i];
        swing = new GameObject("Irons") { layer = gameObject.layer }.AddComponent<SpriteRenderer>();
        swing.transform.SetParent(visual, false);
        swing.sharedMaterial = PixelWorld.Plain;
        swing.sortingOrder = sprite.sortingOrder + 1;
        swing.enabled = false;
        health.OnStruck += Struck;
        Face(-1);
    }

    private void Start() {
        // She has not turned round yet: whoever comes sees her back.
        clips.Play("back", 9999f);
    }

    protected override void OnDestroy() {
        base.OnDestroy();
        if (eye != null) Destroy(eye.gameObject);
        if (health != null) health.OnStruck -= Struck;
    }

    protected override void Quiet() {
        if (eye != null) eye.Hide();
        landing.gameObject.SetActive(false);
        scoop.gameObject.SetActive(false);
        health.Staggered = health.NoFlash = false;
        Show(true);
        // Whatever stopped her in the air, she belongs on a pan again.
        if (!Fighting) return;
        stands = true;
        scales.Stand(side, weight);
    }

    protected override void Update() {
        base.Update();
        // Only her blows hurt, never her body: she steps nearer after every rest, and who stood there to strike was hurt without a warning.
        // In the sweep it caught him over the iron, though he had jumped in time.
        contact.enabled = false;
    }

    // The pan carries her, whatever she is doing on it.
    protected override void LateUpdate() {
        if (stands) transform.position = new Vector3(transform.position.x, Floor, 0f);
        if (swings == null) return;
        int n = (int)((Time.time - swungAt) / Swings);
        swing.enabled = n < swings.Length && sprite.enabled;
        if (n >= swings.Length) { swings = null; return; }
        swing.sprite = swings[n];
        if (sprite.sprite != null && belt.TryGetValue(sprite.sprite, out Vector2 at)) swing.transform.localPosition = at;
    }

    private void Show(bool on) {
        sprite.enabled = on;
        hurtbox.enabled = on;
    }

    private void Put(float x, float y) => transform.position = new Vector3(x, y, 0f);

    // A blow landed on her: the same picture with the wound in it for a moment, and her voice where it drowns nothing he has to hear.
    private void Struck() {
        clips.Struck(0.09f);
        if (Time.time > signAt - 0.25f && Time.time < signAt + 0.3f) return;
        if (clips.Now is "stuck" or "stuck_long" or "spent" or "land" or "scoop" or "brake" or "turn" or "step" or "step_b" or "idle") SoundManager.Play(SoundId.WeigherHurt);
    }

    // THE FRAME OF THE FIGHT

    protected override IEnumerator Enter() {
        bool met = GameManager.Instance != null && GameManager.Instance.HasSeenEvent(Met);
        Face(-1);
        clips.Play("back");
        if (met) clips.Skip(0.94f);
        else SpokenLine.Over(transform, 7.2f, "Next.", 1.2f, SoundId.VoiceWeigher);
        yield return new WaitForSeconds(met ? 0.56f : 1.5f);
        if (!met) {
            SpokenLine.Over(transform, 7.2f, "Not heavy enough. You must leave.", 4f, SoundId.VoiceWeigher);
            if (GameManager.Instance != null) GameManager.Instance.RegisterEvent(Met);
        }
        SoundManager.Play(SoundId.WeigherTurn);
        clips.Play("back_turn");
        yield return new WaitForSeconds(0.36f);
        // She puts her whole weight down, and his pan goes up with him.
        scales.Stand(side, weight);
        SoundManager.PlayFrom(SoundId.PanRise, transform.position, 0.6f);
        Shake(0.15f, 1.4f);
        yield return new WaitForSeconds(0.24f);
        clips.Play("idle");
        // So long that her line can be read.
        yield return new WaitForSeconds(met ? 0.2f : 0.8f);
        Named();
        fresh = true;
    }

    protected override void Ready() => clips.Play("idle");

    protected override IEnumerator Turns() {
        Face(ToHim);
        SoundManager.Play(SoundId.WeigherPart);
        clips.Play("cry");
        yield return new WaitForSeconds(0.23f);
        Shake(0.5f, 2.2f);
        yield return new WaitForSeconds(0.47f);
        Stamp();
        yield return new WaitForSeconds(0.24f);
        Stamp();
        if (Phase == 3) scales.Sway = lastSway;
        yield return new WaitForSeconds(0.26f);
    }

    private void Stamp() {
        Shake(0.15f, 2f);
        Straw(strawHop, Splinters, 0f);
    }

    // She never stands still between two strings: round to him, and a step nearer.
    protected override IEnumerator Rest() {
        if (fresh) { fresh = false; yield break; }
        float left = phase == 1 ? 0.28f : phase == 2 ? 0.2f : 0.12f;
        if (ToHim != facing) {
            float turn = Mathf.Min(left, 0.14f);
            Face(ToHim);
            SoundManager.Play(SoundId.WeigherTurnQuick);
            clips.Play("turn", turn);
            yield return new WaitForSeconds(turn);
            left -= turn;
        }
        if (left <= 0.05f) yield break;
        otherFoot = !otherFoot;
        yield return Stride(otherFoot ? "step" : "step_b", left, null);
    }

    protected override IEnumerator Do(string move) {
        if (move != "Drop") before = move;
        others = move == "Drop" ? 0 : others + 1;
        bool hops = move is "Scoop" or "Pecks" && !SamePan;
        if (hops) yield return Hop();
        switch (move) {
            case "Drop":
                yield return Drop(true, true);
                // Only who did what she expected gets a second one.
                if (phase == 3 && answered && !fooled) {
                    yield return Loose(0.22f);
                    int counted = tap;
                    yield return Drop(false, false);
                    tap = counted;
                }
                yield return Stuck();
                break;
            case "DropScoop":
                yield return Drop(true, false);
                yield return Loose(0.12f);
                yield return Scoop(false, true);
                yield return Spent();
                break;
            case "Pecks":
                yield return Pecks();
                if (phase < 3) yield return Spent();
                else {
                    yield return new WaitForSeconds(0.12f);
                    yield return Drop(true, false);
                    yield return Stuck();
                }
                break;
            default:
                // A sweep and one back in the second part, one more in the third. Not after a hop: her landing sinks the pan, and a full jump would come down inside the third.
                int sweeps = hops ? Mathf.Min(phase, 2) : phase;
                for (int i = 1; i <= sweeps; i++) yield return Scoop(i == 1 && !hops, i == sweeps);
                yield return Spent();
                break;
        }
    }

    // THE DROP

    private bool fooled, thrown, answered;
    private int tap;
    private float signAt = 1e9f;

    // counts: the lone one. Only this is counted, and only this is answered.
    private IEnumerator Drop(bool first, bool counts) {
        float squat = first ? Windup(squatTime) : squatAgain, gone = first ? goneTime[phase - 1] : goneAgain, still = stillTime[phase - 1];
        // Which pan she wants is decided now, and nothing about it changes any more.
        int his = scales.SideOf(player.position.x), want = his;
        answered = counts && warned;
        bool looksOn = counts && taught && !warned, turns = answered && habit == Habit.Cross;
        float aside = !answered || turns ? 0f : habit == Habit.StepRight ? lead : -lead;
        if (counts) taught = true;
        if (turns) want = 1 - his;
        if (answered) Answers++;
        fooled = false;
        tap = 0;

        // She looks where she will come down. On her own pan while he is on the other: away from the gap, or to the middle when she stands at the rim.
        bool far = want != side;
        int way, outward = side == 0 ? -1 : 1;
        float off = transform.position.x - scales.Centre(side);
        if (far) way = want > side ? 1 : -1;
        else if (his == side) way = ToHim;
        else way = off * outward > 2f ? -outward : outward;
        string look = (first ? "squat_" : "squat_short_") + (far ? "far" : "near") + (way != facing ? "_turn" : "");
        Face(way);
        if (first) SoundManager.Play(far ? SoundId.WeigherSquatFar : SoundId.WeigherSquat, Haste);
        else SoundManager.Play(far ? SoundId.WeigherSquatShortFar : SoundId.WeigherSquatShort);
        clips.Play(look, squat);
        yield return new WaitForSeconds(squat);

        SpokenLine.End();
        stands = false;
        scales.Stand(-1, 0f);
        float from = transform.position.y, x0 = transform.position.x;
        side = want;
        clips.Play("leave");
        if (answered) SoundManager.PlayFrom(SoundId.WeigherLeave, transform.position, 0.6f);
        else SoundManager.Play(SoundId.WeigherLeave);
        // The shadow is there from the moment she leaves, and she from the same clock: it lies still exactly so long before she lands.
        // In an answer it lies under him first, with an eye in it, and then goes ahead of him.
        float x = answered ? On(his, player.position.x) : Aim(0f), lies = Leave + gone + Falls - still, left = 0f;
        bool away = false, ahead = !answered;
        if (answered) {
            Look(his, turns ? want - his : Ahead(aside), turns);
            // The clang at .3 is in the same file.
            SoundManager.Play(SoundId.WeigherEye);
        }
        for (float t = 0f; t < Leave + gone; t += Time.deltaTime) {
            if (t < Leave) {
                Put(x0, from + above * Mathf.Pow(t / Leave, 1.35f));
                Trail();
            } else if (!away) {
                away = true;
                Show(false);
                SoundManager.Play(first && phase == 1 ? SoundId.WeigherShadow : SoundId.WeigherShadowShort);
            }
            bool settled = t >= lies;
            if (!ahead && t >= looks) {
                ahead = true;
                // Settled only now: any earlier, and it would lie on a man who stands still at the rim.
                aside = Ahead(aside);
                left = x;
                eye.Go(aside != 0f ? aside : want - his);
            }
            // So much of the way from his pan to hers it has run: slow out of his feet, slow into its place.
            float gone01 = !answered ? 1f : ahead ? Mathf.Clamp01((t - looks) / slides) : 0f, share = gone01 * gone01 * (3f - 2f * gone01);
            if (!settled) {
                if (answered && gone01 < 1f) x = ahead ? Mathf.Lerp(left, Aim(aside), share) : Mathf.MoveTowards(x, On(his, player.position.x), 40f * Time.deltaTime);
                else x = Mathf.MoveTowards(x, Aim(aside), 40f * Time.deltaTime);
            }
            Mark(x, settled ? 1f : 0.55f);
            if (answered) {
                float top = Mathf.Lerp(scales.Top(his), Floor, share);
                marker.transform.position = new Vector3(x, top + 0.1f, 0f);
                eye.Lie(x, top, gone01 >= 1f, settled);
            }
            yield return null;
        }
        Show(true);
        // Near the rim she turns inward: her bill has to hit wicker, not air.
        off = x - scales.Centre(side);
        Face(Mathf.Abs(off) > 2f ? (off > 0f ? -1 : 1) : player.position.x >= x ? 1 : -1);
        clips.Play("fall");
        SoundManager.Play(SoundId.WeigherFall);
        for (float t = 0f; t < Falls; t += Time.deltaTime) {
            float k = t / Falls;
            Put(x, Mathf.Lerp(Floor + above, Floor, k * k));
            Trail();
            // It hangs on her, and would come down with her.
            Mark(x, 1f);
            yield return null;
        }
        marker.enabled = false;
        Put(x, Floor);
        stands = true;
        if (answered) eye.Ride(scales.Holder(side));
        int life = Life;
        float stood = player.position.x;
        bool leaps = Leaps();
        scales.Stand(side, weight);
        SoundManager.Play(SoundId.WeigherLand);
        if (scales.Slam(side)) SoundManager.Play(SoundId.PanRise);
        Shake(0.35f, 2.6f);
        Straw(strawLand, Splinters, 0f);
        clips.Play("land");
        health.Staggered = true;
        yield return Hit(landing, 0.12f);
        yield return new WaitForSeconds(Lands - 0.12f);

        bool hit = Life < life;
        thrown = scales.SideOf(stood) != side || leaps;
        // Away from it the old way after all: that is only an ordinary step.
        fooled = answered && !hit && (turns ? scales.SideOf(stood) != side : thrown || (stood - x) * aside < 0f);
        if (fooled) Outwitted++;
        if (answered) eye.Shut(fooled, scales.Holder(side));
        if (counts) tap = Count(hit, thrown, looksOn, stood < x);
    }

    private int Life => player.TryGetComponent(out PlayerHealth his) ? his.CurrentHP : 0;

    // In the air and on his way from her pan to the other one.
    private bool Leaps() {
        if (!player.TryGetComponent(out Rigidbody2D body) || !player.TryGetComponent(out PlayerMovement legs) || legs.LastOnGroundTime > 0f) return false;
        float inward = side == 0 ? 1f : -1f;
        return body.linearVelocity.x * inward > crossing && (player.position.x - scales.Centre(side)) * inward > 0f;
    }

    private float On(int pan, float x) => Mathf.Clamp(x, scales.Centre(pan) - Scales.HalfPan + Margin, scales.Centre(pan) + Scales.HalfPan - Margin);

    // The side he always steps to, or the other one when he stands so near the rim that her shadow has no room there.
    private float Ahead(float aside) => aside == 0f || Mathf.Abs(Inside(player.position.x + aside) - player.position.x - aside) < 0.01f ? aside : -aside;

    // Where her shadow belongs on the pan she wants: under him, or ahead of him. In the middle while he is not on it.
    private float Aim(float aside) {
        float x = player.position.x;
        return scales.SideOf(x) != side ? scales.Centre(side) : Inside(x + aside);
    }

    private PanEye eye;
    private void Look(int pan, float way, bool over) {
        if (eye == null) eye = PanEye.Make(eyeClips);
        eye.Open(On(pan, player.position.x), scales.Top(pan), way, over);
    }

    // How he got away from it. Returns how often she strikes her irons: twice, and then the next string is the answer. So two clangs never lie.
    private int Count(bool hit, bool over, bool looked, bool left) {
        bool fell = player.position.y < Mathf.Min(scales.Top(0), scales.Top(1)) - 3f;
        habit = Habit.None;
        warned = false;
        soon = looked && (hit || fell);
        if (!looked || soon) return 0;
        habit = over ? Habit.Cross : left ? Habit.StepLeft : Habit.StepRight;
        warned = true;
        return 2;
    }

    // His opening after a Drop, counted from the landing.
    private IEnumerator Stuck() {
        float open = (thrown ? crossedTime : fooled ? fooledTime : steppedTime) - Lands - 0.2f;
        if (fooled) {
            // Her irons hang silent for a moment: he was the cleverer one. The quiet is the sign.
            clips.Play("outwitted");
            SoundManager.Fade(SoundId.WeigherLand, 0.06f);
            SoundManager.Fade(SoundId.PanRise, 0.06f);
            MusicDirector.Dip();
            SoundManager.Play(SoundId.WeigherOutwitted);
            yield return new WaitForSeconds(0.4f);
            open -= 0.4f;
        }
        float rings = tap == 1 ? 0.11f : 0.06f;
        signAt = tap > 0 ? Time.time + open + rings : 1e9f;
        if (open < 1f) {
            clips.Play("stuck", open);
            SoundManager.Play(SoundId.WeigherStuck);
            yield return new WaitForSeconds(open);
        } else {
            int rounds = Mathf.Max(1, Mathf.RoundToInt(open / 1.225f));
            clips.Play("stuck_long", open / rounds);
            for (int i = 0; i < rounds; i++) {
                SoundManager.Play(SoundId.WeigherStuckLong);
                yield return new WaitForSeconds(open / rounds);
            }
        }
        SoundManager.Fade(SoundId.WeigherStuck, 0.05f);
        SoundManager.Fade(SoundId.WeigherStuckLong, 0.05f);
        health.Staggered = false;
        if (tap == 0) {
            clips.Play("free");
            SoundManager.Play(SoundId.WeigherFree);
            yield return new WaitForSeconds(0.2f);
            yield break;
        }
        // A white flash would hide the sign.
        health.NoFlash = true;
        clips.Play("count" + tap);
        yield return new WaitForSeconds(rings);
        SoundManager.Play(tap == 1 ? SoundId.WeigherCount : SoundId.WeigherCountTwo);
        yield return new WaitForSeconds(0.3f - rings);
        health.NoFlash = false;
        swings = tap == 1 ? swingOne : swingTwo;
        swungAt = Time.time;
        tap = 0;
    }

    // Inside a string she is out of the wicker at once.
    private IEnumerator Loose(float time) {
        const float pull = 0.12f;
        if (time - pull > 0.03f) {
            clips.Play("stuck");
            yield return new WaitForSeconds(time - pull);
        }
        health.Staggered = false;
        clips.Play("free_short");
        yield return new WaitForSeconds(pull);
    }

    // ALONG THE FLOOR

    // A clip whose pictures know how far she goes, so that the foot that is down stays where it is. With an end she gets exactly there.
    private IEnumerator Stride(string clip, float time, float? end) {
        clips.Play(clip, time);
        float x0 = transform.position.x, whole = clips.Way(1f);
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float way = clips.Way(t / time);
            Put(end.HasValue ? Mathf.Lerp(x0, end.Value, way / whole) : Inside(x0 + facing * way), transform.position.y);
            yield return null;
        }
        Put(end ?? Inside(x0 + facing * whole), transform.position.y);
    }

    private IEnumerator Scoop(bool stood, bool ends) {
        bool turns = ToHim != facing;
        Face(ToHim);
        float draw = stood ? Windup(drawTime) : againTimes[phase - 1];
        if (stood) SoundManager.Play(SoundId.WeigherDraw, Haste);
        else SoundManager.Play(SoundId.WeigherDrawShort);
        // Out of the same warning: it does not get longer because he is behind her.
        if (stood && turns) {
            clips.Play("turn", 0.1f);
            yield return new WaitForSeconds(0.1f);
            draw -= 0.1f;
        }
        clips.Play(stood ? "draw" : turns ? "draw_turn" : "draw_short", draw);
        yield return new WaitForSeconds(draw);
        SoundManager.Play(SoundId.WeigherSweep);
        scoop.gameObject.SetActive(true);
        yield return Stride("scoop", 0.24f, Inside(facing > 0 ? Right : Left));
        scoop.gameObject.SetActive(false);
        Straw(strawSkid, Skids, facing * 1.2f);
        if (ends) yield break;
        clips.Play("brake");
        yield return new WaitForSeconds(0.08f);
    }

    private IEnumerator Spent() {
        clips.Play("spent");
        SoundManager.Play(SoundId.WeigherSpent);
        yield return new WaitForSeconds(0.7f);
        SoundManager.Play(SoundId.WeigherGather);
        yield return new WaitForSeconds(0.2f);
    }

    private IEnumerator Pecks() {
        for (int i = 0; i < 3; i++) {
            bool turns = ToHim != facing;
            Face(ToHim);
            float tell = i == 0 ? peckTell : peckAgain;
            // One sound for all three: after it their beat is the warning.
            if (i == 0) SoundManager.Play(SoundId.WeigherPeckTell);
            if (i == 0 && turns) {
                clips.Play("turn", 0.1f);
                yield return new WaitForSeconds(0.1f);
                tell -= 0.1f;
            }
            clips.Play(i == 0 ? "peck_draw" : turns ? "peck_turn" : i == 1 ? "peck_next" : "peck_next_b", tell);
            yield return new WaitForSeconds(tell);
            SoundManager.Play(SoundId.WeigherPeck);
            scoop.gameObject.SetActive(true);
            yield return Stride(i == 1 ? "peck_b" : "peck", 0.11f, null);
            scoop.gameObject.SetActive(false);
        }
    }

    // Over the gap to where he stands. Her pan goes up when she leaves it and his goes down when she lands.
    private IEnumerator Hop() {
        Face(ToHim);
        SoundManager.Play(SoundId.WeigherHopTell);
        clips.Play("hop_tell");
        yield return new WaitForSeconds(0.4f);
        stands = false;
        scales.Stand(-1, 0f);
        Vector2 from = transform.position;
        side = scales.SideOf(player.position.x);
        float x = Inside(player.position.x);
        clips.Play("hop");
        SoundManager.PlayFrom(SoundId.WeigherLeave, transform.position, 0.6f);
        const float time = 0.48f;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            float k = t / time;
            Put(Mathf.Lerp(from.x, x, k), Mathf.Lerp(from.y, Floor, k) + hopHigh * 4f * k * (1f - k));
            Mark(x, 0.5f + 0.5f * k);
            Trail();
            yield return null;
        }
        marker.enabled = false;
        Put(x, Floor);
        stands = true;
        scales.Stand(side, weight);
        SoundManager.Play(SoundId.WeigherHopLand);
        Shake(0.2f, 1.8f);
        Straw(strawHop, Splinters, 0f);
        clips.Play("hop_land");
        yield return Hit(landing, 0.1f);
        yield return new WaitForSeconds(0.02f);
    }

    // Splinters of the wicker. They belong to the pan and go up and down with it.
    private void Straw(Sprite[] pictures, float[] times, float ahead) =>
        PanPicture.Show(pictures, times, new Vector2(transform.position.x + ahead, Floor), scales.Holder(side), facing, 6);

    // An iron he knocked at her.
    public bool StruckBy(Vector2 by) {
        if (health.IsDead || !hurtbox.enabled || !hurtbox.bounds.Contains(new Vector3(by.x, by.y, hurtbox.bounds.center.z))) return false;
        health.TakeDamage(ironHurts, by);
        SoundManager.PlayFrom(SoundId.WeigherIron, by);
        Shake(0.15f, 1.6f);
        return true;
    }

    protected override void Cleared() {
        scales.Sway = 0f;
        swings = null;
        swing.enabled = false;
        SpokenLine.End();
        foreach (IronWeight i in FindObjectsByType<IronWeight>(FindObjectsSortMode.None)) Destroy(i.gameObject);
    }

    // No fall. She takes the belt off, iron by iron, and throws each onto the other pan. That one sinks, hers goes up, and then she is lighter than he is.
    protected override IEnumerator Ending() {
        int other = 1 - side, way = other > side ? 1 : -1;
        if (way != facing) {
            Face(way);
            clips.Play("turn");
            yield return new WaitForSeconds(0.14f);
        }
        clips.Play("dead");
        int off = 0;
        for (float t = 0f; t < 3f; t += Time.deltaTime) {
            if (off < 4 && t >= 0.6f * (off + 1)) {
                if (off == 0) MusicDirector.Silence(0.5f);
                scales.Stand(side, 3 - off);
                SoundManager.Play(SoundId.IronOff, 1f + 0.04f * off);
                IronWeight one = Instantiate(iron, new Vector3(transform.position.x + facing * 3f, Floor + 3.2f, 0f), Quaternion.identity);
                one.Give(scales, other, -way * (4.4f - 1.5f * off), 0.45f, 1f - 0.06f * off);
                off++;
            }
            yield return null;
        }
        yield return new WaitForSeconds(0.4f);
        SpokenLine.Over(transform, 7.2f, "Now weigh me.", 1.6f, SoundId.VoiceWeigher);
        yield return new WaitForSeconds(1.4f);
        SoundManager.Play(SoundId.WeigherEnd);
        clips.Play("lightly");
        yield return new WaitForSeconds(0.3f);
        float x = transform.position.x, y = Floor;
        stands = false;
        scales.Stand(-1, 0f);
        bool up = false;
        for (float t = 0f; y < 74f; t += Time.deltaTime) {
            if (t >= 0.49f) {
                if (!up) clips.Play("light");
                up = true;
                y += Mathf.Min(9f, 1f + 3.6f * (t - 0.49f)) * Time.deltaTime;
            }
            Put(x, y);
            glow.intensity = light0 * Mathf.Lerp(1f, 3f, t / 2.6f);
            yield return null;
        }
        // Out of the picture. What she leaves him falls onto her pan and not from the sky.
        Show(false);
        glow.intensity = 0f;
        Put(scales.Centre(side), Floor + 1f);
    }
}

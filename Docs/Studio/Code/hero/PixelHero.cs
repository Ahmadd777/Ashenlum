using System.Collections.Generic;
using UnityEngine;
using static PlayerHealth;
using static PlayerState;

// The hero in dots. Cloak, fire, blade and the arc of the blow are all in the picture, so this takes the place of HeroBody, HeroFire and WeaponView.
// The animator still runs, because other code reads it; its picture is replaced here. Drawn by Docs/Studio/Animation/hero_flow.py, whose rules these are (HANDOFF.md).
// A blow is only his upper half: his legs go on with what they were doing. No picture ever holds back a key.
public class PixelHero : MonoBehaviour {
    // One picture of the run for so much ground. The picture follows the way he went and not the clock: no foot slides.
    private const float OnePicture = 5f / PixelWorld.DotsPerUnit;
    private const int RunPictures = 16;
    // The arc lives in the first four pictures of a blow.
    public const float BlowTime = 0.14f;
    private const int ArcOver = 4;
    // Three cuts, each another picture. After a pause he begins again.
    private const float NextCut = 0.7f;
    private const float Standing = 3f, FullFall = -19.5f, LongFall = 0.5f;
    // Picture i of "air" is shown while he is faster than this.
    private static readonly float[] AirSpeeds = { 27f, 20f, 13.5f, 8f, 3.5f, -0.5f, -5f, -10f, -15.5f, float.NegativeInfinity };
    // By how many dots the upper half is moved on each picture of the legs: right, up.
    private static readonly Dictionary<string, Vector2Int[]> Hips = new() {
        ["legs_run"] = new Vector2Int[] { new(0, -1), new(0, -1), new(0, -1), new(0, 0), new(0, 1), new(0, 1), new(0, 1), new(0, 0), new(0, -1), new(0, -1), new(0, -1), new(0, 0), new(0, 1), new(0, 1), new(0, 1), new(0, 0) },
        ["legs_idle"] = new Vector2Int[] { new(-2, 0) },
        ["legs_air"] = new Vector2Int[] { new(0, 1), new(0, 1), new(0, 1), new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(0, 1), new(0, 1), new(0, 1) },
        ["legs_run_start"] = new Vector2Int[] { new(1, -2), new(0, 0), new(0, 0), new(0, 1), new(0, 1), new(0, 0), new(0, -1), new(0, -1) },
        ["legs_run_stop"] = new Vector2Int[] { new(0, -1), new(0, -1), new(0, -1), new(0, -1), new(0, -1), new(0, -1), new(0, -1), new(0, -1) },
        ["legs_land_soft"] = new Vector2Int[] { new(0, -1), new(0, -1), new(0, -1), new(0, -1), new(0, -1), new(0, 0) },
        ["legs_lunge"] = new Vector2Int[] { new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(-1, 0), new(-1, 0), new(-2, 0), new(-2, 0) },
        ["legs_lunge3"] = new Vector2Int[] { new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(0, 0), new(-1, 0), new(-2, 0), new(-2, 0) },
    };

    private Dictionary<string, PixelSheet.Move> whole, cracked, burning, dust;
    private SpriteRenderer body, top, legs;
    private PlayerState state;
    private PlayerHealth health;
    private Rigidbody2D rb;
    private PlayerMovement moves;
    private Glide wings;

    // What all of him does, or under a blow only his legs.
    private string now = "idle";
    private int frame;
    private float clock, way;
    // What his upper half does instead.
    private string blow;
    private int blowFrame, cut;
    private float blowClock, lastCut = -9f;
    private bool stood;

    private string wornFor, worn;
    private Weapon wornBy;
    private int lastHp;
    private float sinking, falling, look = 6f;
    private bool jumped, offWall;
    // As it was a picture ago.
    private bool wasGrounded = true, wasDashing, wasGliding, wasRight;
    private float wasSpeed;

    private struct Puff { public SpriteRenderer picture; public PixelSheet.Move move; public float age; }
    private readonly List<Puff> puffs = new();

    public static PixelHero Attach(SpriteRenderer body, PlayerState state) {
        var hero = body.gameObject.AddComponent<PixelHero>();
        hero.body = body;
        hero.state = state;
        hero.health = state.GetComponent<PlayerHealth>();
        hero.rb = state.GetComponent<Rigidbody2D>();
        hero.moves = state.GetComponent<PlayerMovement>();
        hero.wings = state.GetComponent<Glide>();
        hero.lastHp = hero.health.CurrentHP;
        hero.wasRight = hero.moves.FacesRight;
        hero.moves.Jumped += hero.OnJumped;
        // His colours are chosen dot by dot. No lamp may mix new ones.
        body.sharedMaterial = PixelWorld.Hero();
        hero.whole = PixelSheet.Load("Hero");
        hero.burning = PixelSheet.Load("HeroHot");
        hero.cracked = PixelSheet.Load("HeroWarm");
        hero.dust = PixelSheet.Load("HeroDust");
        hero.top = hero.Half("Top");
        hero.legs = hero.Half("Legs");
        PixelShadow.Under(state.gameObject, body);
        RedFeather.On(body);
        return hero;
    }

    private SpriteRenderer Half(string title) {
        var r = new GameObject(title).AddComponent<SpriteRenderer>();
        r.transform.SetParent(body.transform, false);
        r.enabled = false;
        return r;
    }

    private void OnJumped(bool wall) { jumped = true; offWall = wall; }

    private void OnDestroy() {
        if (moves != null) moves.Jumped -= OnJumped;
        foreach (Puff p in puffs) if (p.picture != null) Destroy(p.picture.gameObject);
    }

    // The blow that runs, or null. Right after Swing it is always the new one.
    public string Blow => blow;

    // Aim: 0 ahead, 90 up, -90 down, as for the weapons. Every weapon has its own picture of the blow, as long as it
    // really reaches. One without a picture is swung like the sword.
    public void Swing(float aim, string weapon = null, bool drawn = false) {
        stood = state.IsGrounded && Mathf.Abs(rb.linearVelocity.x) < Standing;
        if (aim < -45f) blow = "down";
        else {
            blow = "up";
            if (aim <= 45f) {
                cut = Time.time - lastCut < NextCut ? cut % 3 + 1 : 1;
                lastCut = Time.time;
                blow = cut == 1 ? "strike" : "strike" + cut;
            }
            if (!stood) blow += "_run";
        }
        if (weapon != null) {
            string own = blow + "-" + weapon;
            if (drawn && whole.ContainsKey(own + "-drawn")) blow = own + "-drawn";
            else if (whole.ContainsKey(own)) blow = own;
        }
        blowFrame = 0;
        blowClock = 0f;
    }

    // After the animator, which writes the painted picture again every frame.
    private void LateUpdate() {
        float dt = Time.deltaTime;
        Cut(dt);
        Move(dt);

        // The same pictures in the same order in all three: only the sheet changes, never the move or its clock.
        var looks = health.CurrentStabilityState switch { StabilityState.Low => burning, StabilityState.Mid => cracked, _ => whole };
        if (health.CurrentHP <= 0) body.color = Color.white;
        if (blow == null) {
            body.sprite = Picture(looks, Worn(looks), frame);
            Show(Vector2.zero, null);
        }
        else {
            body.sprite = Picture(looks, blow, blowFrame);
            (string under, int at) = Under();
            at = Mathf.Min(at, looks[under].frames.Length - 1);
            Vector2Int[] hip = Hips[under];
            Vector2 by = (Vector2)hip[Mathf.Min(at, hip.Length - 1)] / PixelWorld.DotsPerUnit;
            if (body.flipX) by.x = -by.x;
            Show(by, looks[under].frames[at]);
        }
        Blown(dt);

        jumped = offWall = false;
        wasGrounded = state.IsGrounded;
        wasDashing = state.CurrentState == PlayerStateType.Dash;
        wasGliding = wings != null && wings.Gliding;
        wasRight = moves.FacesRight;
        wasSpeed = rb.linearVelocity.x;
    }

    private static Sprite Picture(Dictionary<string, PixelSheet.Move> looks, string move, int at) {
        Sprite[] all = looks[move].frames;
        return all[Mathf.Min(at, all.Length - 1)];
    }

    private void Cut(float dt) {
        if (blow == null) return;
        float[] times = whole[blow].times;
        blowClock += dt;
        while (blowClock >= times[blowFrame]) {
            blowClock -= times[blowFrame];
            if (++blowFrame < times.Length) continue;
            blow = null;
            return;
        }
        // A blow from standing gives way to walking on as soon as its arc is over.
        if (stood && blowFrame >= ArcOver && Held != 0f) blow = null;
    }

    private float Held => Mathf.Abs(moves.MoveInput.x) > 0.1f ? Mathf.Sign(moves.MoveInput.x) : 0f;

    private void Move(float dt) {
        PlayerStateType s = state.CurrentState;
        Vector2 v = rb.linearVelocity;
        bool hurt = health.CurrentHP < lastHp && health.CurrentHP > 0;
        lastHp = health.CurrentHP;

        // By his health: the word Dead is written over by his movement in the next frame.
        if (health.CurrentHP <= 0) {
            blow = null;
            Sink(dt);
            if (now != "dead") Begin("dead"); else Run(dt);
        }
        else if (hurt) { blow = null; Begin("hurt"); }
        else if (now == "hurt" && !Run(dt)) blow = null;
        else if (s == PlayerStateType.Dash) {
            blow = null;
            if (!wasDashing) { Begin("dash_in"); if (state.IsGrounded) Dust("dust_dash"); }
            else if (now == "dash_in") { if (Run(dt)) Begin("dash"); }
            else Loop("dash", dt);
        }
        else if (s == PlayerStateType.Burst) { blow = null; if (now != "kneel") Begin("kneel"); else Run(dt); }
        else if (s == PlayerStateType.WallSlide) { blow = null; Loop("wall", dt); }
        else if (!state.IsGrounded) Air(v.y, dt);
        else Ground(v.x, dt);

        if (state.IsGrounded) falling = 0f;
    }

    private void Air(float up, float dt) {
        bool gliding = wings != null && wings.Gliding;
        if (jumped) {
            Begin(offWall ? "wall_jump" : "takeoff");
            if (!offWall && wasGrounded) Dust("dust_takeoff");
        }
        else if (wasDashing) Begin("dash_air");
        else if (gliding && !wasGliding) Begin("glide_open");
        falling = up <= FullFall ? falling + dt : 0f;

        if (now is ("takeoff" or "dash_air" or "wall_jump") && !Run(dt) && !(now == "takeoff" && up < 20f)) return;
        if (gliding) {
            if (now == "glide_open" && !Run(dt)) return;
            Loop("glide", dt);
        }
        else if (up <= FullFall) Loop("fall", dt);
        else {
            int i = 0;
            while (up <= AirSpeeds[i] && i < AirSpeeds.Length - 1) i++;
            Hold("air", i);
        }
    }

    private void Ground(float speed, float dt) {
        float want = Held, side = moves.FacesRight ? 1f : -1f, far = Mathf.Abs(speed) * dt;
        bool right = moves.FacesRight, turned = right != wasRight;

        if (!wasGrounded) {
            bool hard = falling > LongFall;
            Dust(hard && want == 0f ? "dust_land_hard" : "dust_land");
            if (want != 0f && speed * side > 4f) { Hold("run", 0); way = 0f; }
            else Begin(hard ? "land_hard" : "land_soft");
            return;
        }
        if (wasDashing) { Begin(want != 0f ? "dash_run" : "run_stop"); return; }
        if (turned) {
            // Asked of the last picture: one step of the engine eats most of the speed.
            if (wasSpeed * side < -4f) { Begin("turn"); Dust("dust_turn"); return; }
            if (now is not ("run" or "turn" or "run_start")) { Begin("turn_stand"); return; }
        }
        if (want == 0f && now is ("run" or "run_start" or "turn" or "dash_run")) { Begin("run_stop"); Dust("dust_stop"); return; }
        if (want != 0f && now is not ("run" or "run_start" or "turn" or "turn_stand" or "dash_run")) { Begin("run_start"); Dust("dust_start"); return; }

        switch (now) {
            case "run":
                way += far / OnePicture;
                frame = (int)way % RunPictures;
                break;
            case "run_start":
            case "turn":
                if (frame < 4) { Run(dt); break; }
                // Its last pictures already run: they follow the ground like the run does, so that no step is broken.
                way += far / OnePicture;
                int tail = whole[now].frames.Length - 4;
                if (way < tail) { frame = 4 + (int)way; break; }
                way += (now == "run_start" ? 2 : 4) - tail;
                Hold("run", (int)way % RunPictures);
                break;
            case "turn_stand":
                if (Run(dt)) Begin(want != 0f ? "run_start" : "idle");
                break;
            case "dash_run":
                if (!Run(dt)) break;
                way = RunPictures - 1;
                Hold("run", RunPictures - 1);
                break;
            case "idle":
                look -= dt;
                int before = frame;
                Loop("idle", dt);
                // Only from the first picture, where the other one begins too.
                if (look > 0f || before == 0 || frame != 0) break;
                look = Random.Range(5f, 9f);
                Begin("idle_look");
                break;
            case "kneel":
                Begin("idle");
                break;
            default:
                // A landing, a stop, or what he brought along from the air or the wall.
                if (now is not ("land_soft" or "land_hard" or "run_stop" or "idle_look" or "hurt") || Run(dt)) Begin("idle");
                break;
        }
    }

    // Which legs carry the blow.
    private (string, int) Under() {
        if (stood && state.IsGrounded && Held == 0f && Mathf.Abs(rb.linearVelocity.x) < Standing) return (blow.StartsWith("strike3") ? "legs_lunge3" : "legs_lunge", blowFrame);
        if (!state.IsGrounded) return ("legs_air", now == "air" ? frame : rb.linearVelocity.y > 0f ? 0 : 9);
        return now switch {
            "run_start" or "run_stop" or "land_soft" => ("legs_" + now, frame),
            "run" => ("legs_run", frame),
            "turn" => frame < 4 ? ("legs_lunge", 1) : ("legs_run", (15 + frame - 4) % RunPictures),
            "dash_run" => ("legs_run", RunPictures - 1),
            _ => ("legs_idle", 0),
        };
    }

    // The same picture with the weapon he really holds. Weapons without pictures of their own look like the sword.
    private string Worn(Dictionary<string, PixelSheet.Move> looks) {
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        Weapon held = run != null ? run.equippedWeapon : null;
        if (now != wornFor || held != wornBy) {
            wornFor = now;
            wornBy = held;
            worn = held != null && looks.ContainsKey(now + "-" + held.Id) ? now + "-" + held.Id : now;
        }
        return worn;
    }

    // What is drawn: one picture of him, or two halves. His own renderer stays where his body is and is only shown when nothing has to be moved.
    // On a roof or a bridge his body, a box, hangs a little over the ground: then all of it is drawn that far lower.
    private void Show(Vector2 by, Sprite under) {
        float gap = moves != null && health.CurrentHP > 0 ? Mathf.Round(moves.FootGap * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit : 0f;
        bool moved = gap > 0f || by != Vector2.zero;
        body.forceRenderingOff = moved;
        Half(top, moved ? body.sprite : null, by + Vector2.down * gap, 0f);
        // The same step of the order, a hair further away: one step lower lies his shadow.
        Half(legs, under, Vector2.down * gap, 0.01f);
    }

    private void Half(SpriteRenderer r, Sprite picture, Vector2 by, float deep) {
        r.enabled = picture != null && body.enabled;
        if (!r.enabled) return;
        r.sprite = picture;
        r.flipX = body.flipX;
        r.color = body.color;
        r.sharedMaterial = body.sharedMaterial;
        r.sortingLayerID = body.sortingLayerID;
        r.sortingOrder = body.sortingOrder;
        r.transform.position = body.transform.position + new Vector3(by.x, by.y, deep);
    }

    // Stays where he stood. Used again and again: he lands a thousand times.
    private void Dust(string name) {
        if (!dust.TryGetValue(name, out PixelSheet.Move move)) return;
        int i = puffs.FindIndex(p => p.picture == null || !p.picture.enabled);
        Puff puff = i < 0 ? default : puffs[i];
        if (puff.picture == null) puff.picture = new GameObject("Hero dust").AddComponent<SpriteRenderer>();
        puff.move = move;
        puff.age = 0f;
        SpriteRenderer r = puff.picture;
        r.enabled = true;
        r.sprite = move.frames[0];
        r.flipX = body.flipX;
        r.sharedMaterial = body.sharedMaterial;
        r.sortingLayerID = body.sortingLayerID;
        r.sortingOrder = body.sortingOrder;
        r.transform.position = body.transform.position + new Vector3(0f, -Mathf.Round(moves.FootGap * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit, 0.02f);
        if (i < 0) puffs.Add(puff); else puffs[i] = puff;
    }

    private void Blown(float dt) {
        for (int i = 0; i < puffs.Count; i++) {
            Puff p = puffs[i];
            if (p.picture == null || !p.picture.enabled) continue;
            float t = p.age;
            int k = 0;
            while (k < p.move.times.Length && t >= p.move.times[k]) t -= p.move.times[k++];
            if (k < p.move.frames.Length) p.picture.sprite = p.move.frames[k]; else p.picture.enabled = false;
            p.age += dt;
            puffs[i] = p;
        }
    }

    // Struck dead in the air, he comes down before he lies there. His body no longer falls by itself.
    private void Sink(float dt) {
        float feet = 1.18f * transform.root.localScale.y;
        RaycastHit2D ground = Physics2D.Raycast(rb.position, Vector2.down, 40f, LayerMask.GetMask("Ground"));
        if (!ground || ground.distance <= feet) return;
        sinking = Mathf.Min(sinking + 60f * dt, 24f);
        transform.root.position += Vector3.down * Mathf.Min(sinking * dt, ground.distance - feet);
    }

    private void Begin(string move) {
        now = move;
        frame = 0;
        clock = way = 0f;
    }

    private void Hold(string move, int at) {
        now = move;
        frame = at;
        clock = 0f;
    }

    private void Loop(string move, float dt) {
        if (now != move) Begin(move); else Run(dt, true);
    }

    // True when its last picture has had its time.
    private bool Run(float dt, bool again = false) {
        float[] times = whole[now].times;
        clock += dt;
        while (clock >= times[frame]) {
            if (frame == times.Length - 1 && !again) return true;
            clock -= times[frame];
            frame = (frame + 1) % times.Length;
        }
        return false;
    }
}

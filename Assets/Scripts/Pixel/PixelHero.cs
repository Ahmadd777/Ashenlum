using System.Collections.Generic;
using UnityEngine;
using static PlayerHealth;
using static PlayerState;

// The hero in dots. Cloak, fire, blade and the arc of the blow are all in the picture, so this one renderer takes the place
// of HeroBody, HeroFire and WeaponView. The animator still runs, because other code reads it; its picture is
// replaced here. The drawings come from Tools/art/pixel/small_hero.py.
public class PixelHero : MonoBehaviour {
    // One round of two steps covers this much ground. The picture follows the way he went and not the clock: no foot slides.
    private const float Stride = 88f / PixelWorld.DotsPerUnit;
    // The blow lands when the key is pressed, so the picture begins where the arc is out. What comes before it is for the store film.
    private const int HitFrame = 2;
    // The arc and its two fading pictures.
    public const float BlowTime = 0.14f;
    private const float LandTime = 0.13f, HardLanding = -9f;
    // Two cuts in a row are not the same picture twice: the second comes back the way the first went.
    private const float NextCut = 0.7f;

    private Dictionary<string, PixelSheet.Move> whole, burning;
    private SpriteRenderer body;
    private PlayerState state;
    private PlayerHealth health;
    private Rigidbody2D rb;

    private string now = "", blow, worn, wornFor;
    private Weapon wornBy;
    private int frame, lastHp;
    private float clock, way, landed, fell, sinking, lastCut = -9f;
    private bool back;
    private bool wasGrounded = true;
    private PlayerMovement moves;
    private Glide wings;
    private SpriteRenderer lower;

    public static PixelHero Attach(SpriteRenderer body, PlayerState state) {
        var hero = body.gameObject.AddComponent<PixelHero>();
        hero.body = body;
        hero.state = state;
        hero.health = state.GetComponent<PlayerHealth>();
        hero.rb = state.GetComponent<Rigidbody2D>();
        hero.moves = state.GetComponent<PlayerMovement>();
        hero.wings = state.GetComponent<Glide>();
        hero.lastHp = hero.health.CurrentHP;
        // His colours are chosen dot by dot. No lamp may mix new ones.
        body.sharedMaterial = PixelWorld.Hero();
        hero.whole = PixelSheet.Load("Hero");
        hero.burning = PixelSheet.Load("HeroHot");
        PixelShadow.Under(state.gameObject, body);
        RedFeather.On(body);
        return hero;
    }

    // Aim: 0 ahead, 90 up, -90 down, as for the weapons. Every weapon has its own picture of the blow, as long as it
    // really reaches. One without a picture is swung like the sword.
    // The blow that runs, or ran last.
    public string Blow => blow;

    public void Swing(float aim, string weapon = null, bool drawn = false) {
        blow = aim > 45f ? "up" : aim < -45f ? "down" : "strike";
        if (blow == "strike") {
            back = !back && Time.time - lastCut < NextCut && whole.ContainsKey("strike2");
            lastCut = Time.time;
            if (back) blow = "strike2";
        }
        if (weapon != null) {
            string own = blow + "-" + weapon;
            if (drawn && whole.ContainsKey(own + "-drawn")) blow = own + "-drawn";
            else if (whole.ContainsKey(own)) blow = own;
        }
        now = "";
    }

    // After the animator, which writes the painted picture again every frame.
    private void LateUpdate() {
        float dt = Time.deltaTime;
        PlayerStateType s = state.CurrentState;
        Vector2 v = rb.linearVelocity;
        if (!state.IsGrounded) fell = Mathf.Min(fell, v.y);
        else {
            if (!wasGrounded && fell < HardLanding) landed = LandTime;
            fell = 0f;
        }
        wasGrounded = state.IsGrounded;
        landed -= dt;

        bool hurt = health.CurrentHP < lastHp && health.CurrentHP > 0;
        lastHp = health.CurrentHP;

        // By his health: the word Dead is written over by his movement in the next frame.
        if (health.CurrentHP <= 0) {
            body.color = Color.white;
            Sink(dt);
            Play("dead", dt);
        }
        else if (hurt || now == "hurt" && !Over("hurt")) { blow = null; Play("hurt", dt); }
        else if (s == PlayerStateType.Dash) { blow = null; Play("dash", dt); }
        else if (blow != null && (now != blow || !Over(blow))) Play(blow, dt, HitFrame);
        else {
            blow = null;
            if (s == PlayerStateType.Burst) Play("kneel", dt);
            else if (s == PlayerStateType.WallSlide) Play("wall", dt, 0, true);
            else if (wings != null && wings.Gliding && whole.ContainsKey("glide")) Play("glide", dt, 0, true);
            else if (s == PlayerStateType.Jump || s == PlayerStateType.Fall) Hold("jump", v.y > 9f ? 1 : v.y > 3f ? 2 : v.y > -3f ? 3 : v.y > -8f ? 4 : 5 + ((int)(Time.time * 10f) & 1));
            else if (Mathf.Abs(v.x) > 1.5f) {
                way += Mathf.Abs(v.x) * dt / Stride;
                Hold("run", (int)(way * 8f) % 8);
            }
            else if (landed > 0f) Hold("jump", landed > LandTime * 0.5f ? 7 : 8);
            else Play("idle", dt, 0, true);
        }

        var looks = health.CurrentStabilityState == StabilityState.Low ? burning : whole;
        body.sprite = looks[Worn(looks)].frames[frame];
        SetDown();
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

    // On a roof or a bridge his body, a box, hangs a little over the ground. Then a second picture of him is shown that far lower.
    private void SetDown() {
        float gap = moves != null && health.CurrentHP > 0 ? Mathf.Round(moves.FootGap * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit : 0f;
        body.forceRenderingOff = gap > 0f;
        if (gap <= 0f) {
            if (lower != null) lower.enabled = false;
            return;
        }
        if (lower == null) {
            lower = new GameObject("Lower").AddComponent<SpriteRenderer>();
            lower.transform.SetParent(body.transform, false);
        }
        lower.enabled = body.enabled;
        lower.sprite = body.sprite;
        lower.flipX = body.flipX;
        lower.color = body.color;
        lower.sharedMaterial = body.sharedMaterial;
        lower.sortingLayerID = body.sortingLayerID;
        lower.sortingOrder = body.sortingOrder;
        lower.transform.position = body.transform.position + Vector3.down * gap;
    }

    // Struck dead in the air, he comes down before he lies there. His body no longer falls by itself.
    private void Sink(float dt) {
        float feet = 1.18f * transform.root.localScale.y;
        RaycastHit2D ground = Physics2D.Raycast(rb.position, Vector2.down, 40f, LayerMask.GetMask("Ground"));
        if (!ground || ground.distance <= feet) return;
        sinking = Mathf.Min(sinking + 60f * dt, 24f);
        transform.root.position += Vector3.down * Mathf.Min(sinking * dt, ground.distance - feet);
    }

    private bool Over(string move) => frame >= whole[move].frames.Length - 1 && clock >= whole[move].times[frame];

    private void Play(string move, float dt, int from = 0, bool loop = false) {
        if (now != move) {
            now = move;
            frame = from;
            clock = 0f;
            return;
        }
        float[] times = whole[move].times;
        clock += dt;
        while (clock >= times[frame]) {
            if (frame == times.Length - 1 && !loop) return;
            clock -= times[frame];
            frame = (frame + 1) % times.Length;
        }
    }

    private void Hold(string move, int at) {
        now = move;
        frame = at;
        clock = 0f;
    }
}

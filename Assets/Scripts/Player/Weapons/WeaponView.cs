using UnityEngine;
using UnityEngine.Rendering.Universal;
using static PlayerHealth;
using static PlayerState;

// The weapon he owns, in his hand: carried while he moves, swung when he strikes, and brighter the
// closer he is to death. Only a picture; PlayerCombat decides what is hit.
public class WeaponView : MonoBehaviour {
    private const float SwingTime = 0.1f, HoldTime = 0.07f, ReturnTime = 0.14f;
    private const float Arc = 95f;
    // Measured on the drawings: where the arm leaves the cloak, standing and leaning into a run.
    private static readonly Vector2 Shoulder = new Vector2(0.09f, 0.22f), RunShoulder = new Vector2(0.26f, 0.01f);
    private static readonly Vector2 Hand = new Vector2(0.4f, -0.34f);
    private const float ArmLength = 0.86f;

    private SpriteRenderer body, picture;
    private SpriteRenderer arm, fist, backArm, backFist;
    private Vector2 shoulder = Shoulder;
    private PlayerCombat combat;
    private PlayerState state;
    private Light2D glow;
    private Weapon blade;

    private float swingAt = -10f, aim, side = 1f, angle, kick;
    private bool deep, wasReady;

    public static WeaponView Attach(SpriteRenderer body, PlayerCombat combat, PlayerState state) {
        var view = new GameObject("Weapon in hand").AddComponent<WeaponView>();
        view.transform.SetParent(body.transform, false);
        view.body = body;
        view.combat = combat;
        view.state = state;
        view.picture = view.gameObject.AddComponent<SpriteRenderer>();
        view.picture.sharedMaterial = new Material(Shader.Find("Sprites/Default"));
        view.picture.sortingLayerID = body.sortingLayerID;

        foreach (Sprite s in Resources.LoadAll<Sprite>("Player/Arms")) {
            if (s.name == "arm") { view.backArm = view.Limb("Back arm", s); view.arm = view.Limb("Arm", s); }
            else { view.backFist = view.Limb("Back fist", s); view.fist = view.Limb("Fist", s); }
        }

        view.glow = new GameObject("Glow").AddComponent<Light2D>();
        view.glow.transform.SetParent(view.transform, false);
        view.glow.transform.localPosition = new Vector3(1.4f, 0f, 0f);
        view.glow.lightType = Light2D.LightType.Point;
        view.glow.pointLightOuterRadius = 3.2f;
        view.glow.pointLightInnerRadius = 0.2f;
        return view;
    }

    // Beside the weapon, not under it: an arm must not turn with the blade.
    private SpriteRenderer Limb(string name, Sprite sprite) {
        var r = new GameObject(name).AddComponent<SpriteRenderer>();
        r.transform.SetParent(body.transform, false);
        r.sprite = sprite;
        r.sharedMaterial = body.sharedMaterial;
        r.sortingLayerID = body.sortingLayerID;
        return r;
    }

    // The blow lands in the frame the key is pressed and stops the clock there, so the blade starts with half its arc
    // behind it: in that frozen picture it has to be in the enemy, not on its way.
    private const float Lead = 0.03f;

    // Aim is for facing right: 0 ahead, 90 up, -90 down.
    public void Swing(float aim, bool deep) {
        this.aim = aim;
        this.deep = deep;
        side = -side;
        swingAt = Time.time - Lead;
    }

    private Weapon Held {
        get {
            GameManager gm = GameManager.Instance;
            if (gm == null || gm.activeRun == null) return null;
            if (gm.activeRun.equippedWeapon != null) return gm.activeRun.equippedWeapon;
            // Nothing equipped means the blade, and it is drawn like the others.
            if (blade == null) blade = gm.Assets.FindGood<Weapon>(Weapon.BladeId);
            return blade;
        }
    }

    // After the animator and the flip, or the weapon trails one frame behind the hand.
    private void LateUpdate() {
        Weapon w = Held;
        PlayerStateType now = state.CurrentState;
        picture.enabled = w != null && w.held != null && now != PlayerStateType.Dead && now != PlayerStateType.Burst;
        glow.enabled = picture.enabled;
        if (!picture.enabled) { Hold(null, now, Vector2.zero, false); return; }

        picture.sprite = w.held;
        float t = Time.time - swingAt, carried = Carry(w, now), out01 = 0f;
        if (t < SwingTime + HoldTime + ReturnTime) {
            float cut = 1f - Mathf.Pow(1f - Mathf.Clamp01(t / SwingTime), 3f);
            float back = Mathf.SmoothStep(0f, 1f, (t - SwingTime - HoldTime) / ReturnTime);
            float struck = w.thrusts ? aim : aim + side * Mathf.Lerp(Arc, -Arc * (deep ? 1.2f : 0.8f), cut);
            angle = Mathf.LerpAngle(struck, carried, back);
            out01 = cut * (1f - back);
            kick = w.thrusts ? Mathf.Lerp(-0.35f, 1.1f, cut) * (1f - back) : 0.4f * out01;
        }
        else {
            // Loose in the hand: it follows him a little late.
            angle = Mathf.LerpAngle(angle, carried, 1f - Mathf.Exp(-14f * Time.deltaTime));
            kick = 0f;
        }

        bool left = body.flipX;
        float a = aim * Mathf.Deg2Rad;
        // Every second punch is the other fist.
        Vector2 at = shoulder + Hand + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * kick + Vector2.up * (w.thrusts ? side * 0.12f * out01 : 0f);
        transform.localPosition = new Vector3(left ? -at.x : at.x, at.y, 0f);
        transform.localRotation = Quaternion.Euler(0f, 0f, left ? 180f - angle : angle);
        picture.flipY = left;
        // Carried it hangs behind him, or it hides the body that shows how he is. Only a blow brings it to the front.
        picture.sortingOrder = body.sortingOrder + (t < SwingTime + HoldTime + ReturnTime * 0.6f ? 2 : -1);
        Hold(w, now, at, left);

        Shine(w, out01);
    }

    // The fist closes on the grip and the arm reaches for it. Long weapons take both hands.
    private void Hold(Weapon w, PlayerStateType now, Vector2 at, bool left) {
        if (arm == null || fist == null) return;
        bool shown = w != null, gauntlet = shown && w.held.name == "fists", both = shown && (w.held.name == "spear" || w.held.name == "katana");
        arm.enabled = shown;
        fist.enabled = shown && !gauntlet;
        backArm.enabled = backFist.enabled = both;
        bool running = now == PlayerStateType.Run || now == PlayerStateType.Dash;
        shoulder = Vector2.Lerp(shoulder, running ? RunShoulder : Shoulder, 1f - Mathf.Exp(-18f * Time.deltaTime));
        if (!shown) return;

        Reach(arm, fist, shoulder, at, left, 1);
        if (!both) return;
        float a = angle * Mathf.Deg2Rad;
        Vector2 back = at - new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (w.held.name == "spear" ? 0.62f : 0.36f);
        Reach(backArm, backFist, shoulder + new Vector2(-0.14f, -0.02f), back, left, 1);
    }

    private void Reach(SpriteRenderer limb, SpriteRenderer hand, Vector2 from, Vector2 to, bool left, int order) {
        Vector2 d = to - from;
        float turn = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg;
        limb.transform.localPosition = new Vector3(left ? -from.x : from.x, from.y, 0f);
        limb.transform.localRotation = Quaternion.Euler(0f, 0f, left ? 180f - turn : turn);
        limb.transform.localScale = new Vector3(Mathf.Max(0.2f, d.magnitude / ArmLength), 0.82f, 1f);
        limb.flipY = hand.flipY = left;
        limb.sortingOrder = body.sortingOrder + order;
        hand.transform.localPosition = new Vector3(left ? -to.x : to.x, to.y, 0f);
        hand.transform.localRotation = Quaternion.Euler(0f, 0f, left ? 180f - angle : angle);
        hand.transform.localScale = Vector3.one * 0.85f;
        hand.sortingOrder = body.sortingOrder + 3;
        limb.color = hand.color = body.color;
    }

    private float Carry(Weapon w, PlayerStateType now) {
        float breath = Mathf.Sin(Time.time * 2.2f) * 1.6f;
        return now switch {
            PlayerStateType.Run or PlayerStateType.Dash => w.runAngle + Mathf.Sin(Time.time * 16f) * 3f,
            PlayerStateType.Jump => w.idleAngle + 16f,
            PlayerStateType.Fall => w.idleAngle - 26f,
            _ => w.idleAngle + breath
        };
    }

    private void Shine(Weapon w, float strike) {
        StabilityState tier = combat.CurrentStability;
        float ember = tier == StabilityState.Low ? 1f : tier == StabilityState.Mid ? 0.4f : 0f;
        bool ready = combat.DrawReady;
        if (ready && !wasReady) LightFlash.Ring(transform.position, 0.7f, 0.12f, w.light);
        wasReady = ready;

        float beat = ember * (0.8f + 0.2f * Mathf.Sin(Time.time * 7f));
        picture.color = Color.Lerp(new Color(0.8f, 0.8f, 0.8f), Color.white, ready ? Mathf.Max(0.6f, beat) : beat);
        glow.color = w.light;
        // No light of its own at rest: a lamp in his hand washed out the rooms.
        glow.intensity = beat * 1.1f + strike * 1.2f + (ready ? 0.7f : 0f);
    }
}

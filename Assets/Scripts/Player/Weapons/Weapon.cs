using UnityEngine;

// A weapon is a set of multipliers on the blade PlayerCombat already knows, plus at most two habits
// of its own. All ones is the blade. It is a ShopGood, so shops, saves and icons work as they are.
[CreateAssetMenu(fileName = "Weapon", menuName = "Ashenlum/Weapon")]
public class Weapon : ShopGood {
    public const string BladeId = "ember-blade";

    public int price = 300;

    // Drawn pointing right, with the grip as the pivot. Angles are for facing right: 0 is ahead, 90 is up.
    [Header("In his hand")]
    public Sprite held;
    public float idleAngle = 197f;
    public float runAngle = 172f;
    public bool thrusts = false;
    public Color light = new Color(0.77f, 0.42f, 1f);
    public SoundId swing = SoundId.Attack;

    [Header("Shape (1 = the blade)")]
    public float reach = 1f;
    public float width = 1f;

    [Header("Numbers (1 = the blade)")]
    public float damage = 1f;
    public float rate = 1f;
    // How far a landed hit pushes the player back. Low keeps him in the enemy's face.
    public float recoil = 1f;
    public Color slashTint = Color.white;

    [Header("Lunge: a side strike straight after a dash")]
    public float lungeWindow = 0f;
    public float lungeDamage = 2f;
    public float lungeSpeed = 18f;

    // Patience instead of speed: hold the blade still this long and the next blow is the real one.
    [Header("Draw cut: the first blow after standing by")]
    public float drawDelay = 0f;
    public float drawDamage = 2.5f;
    public float drawReach = 1.35f;
    public float drawStep = 14f;
    // In ember only: the same cut lands again a moment later, for this share of it.
    public float drawEcho = 0f;

    [Header("Ember lance: below a third of health, light leaves the tip")]
    public float lanceLength = 0f;
    public float lanceDamage = 0.5f;

    [Header("Chain: every Nth landed hit in a row")]
    public int chain = 0;
    public float chainDamage = 3f;
    public float chainGap = 0.9f;
    // In ember only: the last hit of the chain also burns everything this close.
    public float emberBlast = 0f;

    public override int PriceFor(GameRunProfile run) => price;
    public override bool SoldOut(GameRunProfile run) => run.OwnsWeapon(this);
    public override int OwnedCount(GameRunProfile run) => run.OwnsWeapon(this) ? 1 : 0;
    public override int StockRemaining(GameRunProfile run) => run.OwnsWeapon(this) ? 0 : 1;
    public override void Purchase(GameRunProfile run) => run.AddWeapon(this);
}

using UnityEngine;

// A new sound needs an enum entry and a bank entry.
public enum SoundId {
    None = 0,

    Footstep,
    Jump,
    DoubleJump,
    Land,
    Dash,
    WallSlide,

    Attack,
    HitDealt,
    Kill,

    HitTaken,
    Death,

    Pickup,
    Heal,
    Interact,
    Rest,

    UIClick,
    UIBack,

    // Saved by number: only ever add at the end. Each is a file of that name in Assets/Sound/Effects.
    FlareDash, BurstCharge, Burst, Shot, DiveFall, DiveLand,
    RailRide, SwingFist, SwingSpear, SwingKatana, DrawCut, Lance,
    Clang, EnemyTell, EnemyLunge, EnemyDive, EnemyShot, BruteTell,
    BruteCharge, WitchAim, WitchCast, WitchBlink, GulperLeap, GulperSnap,
    MothDrain, GrubRoll, GrubFire, BatScreech, GolemBreath, GolemSlam,
    BirdScream, BirdDash, BirdFeathers, BossSlam, MotherCry, MotherSpear,
    MotherReed, MotherSink, MotherLights, WardenRoar, WardenSlam, WardenStoke,
    WardenLeap, WardenFloor, WardenHeat, KingWarn, KingBeam, KingRing,
    BossDown, Arrive, GateShut, Ignite, LampFeed, Break,
    Steam, Ability, Buy, Paper,
    VoiceSoft, VoiceDealer, VoiceBird, VoiceKing, VoiceSmith, VoiceOld, VoiceMirror,
    WeaponPull, Temper, SealLit, SealOpen, Gust, KiteCall, KiteDive, SentinelWake,
    SentinelThrow, MatriarchCry, MatriarchDive, MatriarchGust, LampOut, DarkDrain,
    WraithRise, WraithGrasp, ArchivistStaff, LibrarianCry, BookThrow, LibrarianBlink,
    Reveal, GlassBreak, CraneCall, KnightLunge, MirrorSlash, MirrorDash, MirrorSlam,
    BellToll, WaterGoes, WaterComes, Splash, LampEaterCry, LampEaterSnap, LampSpit,
    BeatOne, BeatTwo, BeatThree, BeatFour, HammerFalls, WakerCry,

    // From the sound department (Docs/Studio/Sound). Those without a file yet are silent.
    FootstepStone, FootstepWood, LandHard, RunStop, ClothTurn, HitFleshHeavy, HitFleshLast, HitBone,
    HitBoneHeavy, HitBoneLast, HitWood, HitWoodHeavy, HitWoodLast, HitStone, HitStoneHeavy, HitStoneLast,
    ClangWall, ScavengerStep, ScavengerAlert, ScavengerTell, ScavengerAttack, ScavengerHurt, ScavengerDeath, PegionWing,
    PegionAlert, PegionTell, PegionAttack, PegionHurt, PegionDeath, KiwiStep, KiwiAlert, KiwiTell,
    KiwiAttack, KiwiHurt, KiwiDeath, WeaverSway, WeaverAlert, WeaverTell, WeaverAttack, WeaverStick,
    WeaverHurt, WeaverDeath, TextOpen, TextNext, TextClose, HitUnder, WeigherTurn, WeigherSquat,
    WeigherSquatShort, WeigherLeave, WeigherShadow, WeigherFall, WeigherLand, WeigherStuck, WeigherFree, WeigherDraw,
    WeigherDrawShort, WeigherSweep, WeigherPeckTell, WeigherPeck, WeigherHopTell, WeigherHopLand, WeigherHurt, WeigherIron,
    WeigherPart, IronOff, WeigherEnd, PanCreak, PanRise, VoiceWeigher, ColdRoots, BirdGive,
    FlameCatch, BirdSparks, RootsBurn, TuneNote, FlameFall, WindowLight, HabitAsh,
    HabitStone, HabitLoaf, HabitRope, HabitWring, HabitWarm, BoyHop, HabitWater, HearthCatch,
    FrostRun, GoalNote, KiwiRun, KiwiSkid, KiwiPeck, KiwiTurn, ScavengerStuck, ScavengerTug,
    ScavengerFree, HitDouble, HitBurn, SwingBurn, FlameUp, FlameDown, BurnAway, SleeperBreath,
    SleeperTwitch, SleeperStir, WeigherCount, WeigherCountTwo, WeigherOutwitted, WeigherSquatFar, WeigherSquatShortFar, WeigherShadowShort,
    WeigherStep, WeigherTurnQuick, WeigherSpent, WeigherGather, WeigherStuckLong, IronLand, FireTongue, WeigherEye,
}

[CreateAssetMenu(fileName = "Sound Bank", menuName = "Ashenlum/Sound Bank")]
public class SoundBank : ScriptableObject {
    [System.Serializable]
    public class Entry {
        public SoundId id;

        public AudioClip[] clips;

        [Range(0f, 1f)] public float volume = 1f;

        // Repeated identical samples machine-gun.
        [Range(0f, 0.5f)] public float pitchVariance = 0.08f;

        // One frame can ask several times: overlapping lights, a multi-hit swing.
        public float minInterval = 0.04f;
    }

    [SerializeField] private Entry[] entries;

    public Entry Find(SoundId id) {
        if (entries == null || id == SoundId.None) return null;

        foreach (Entry e in entries)
            if (e != null && e.id == id) return e;

        return null;
    }

#if UNITY_EDITOR
    private void OnValidate() {
        if (entries == null) return;

        for (int i = 0; i < entries.Length; i++) {
            if (entries[i] == null) continue;

            if (entries[i].clips == null || entries[i].clips.Length == 0)
                Debug.LogWarning($"[SoundBank] '{entries[i].id}' has no clips, so it is silent.", this);

            for (int j = i + 1; j < entries.Length; j++)
                if (entries[j] != null && entries[i].id == entries[j].id)
                    Debug.LogError($"[SoundBank] '{entries[i].id}' is listed twice. " +
                                   "The first one wins and the second never plays.", this);
        }
    }
#endif
}

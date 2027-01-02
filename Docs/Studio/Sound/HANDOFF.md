# Sound: what to put in, and where (round six). For آدم

From Basil. **All of it was measured and looked at as pictures. Nobody has heard it.** Before it goes to players, somebody with ears has to play ten minutes.

**Files:** `Effects/Name_1.wav` ... (601 files, stereo, 44100 Hz, 16 bit). Copy to `Assets/Sound/Effects`. Where a name exists already, **delete the old takes first**. Order matters: first the ids in `SoundId`, then `AudioBuilder.cs`, then `Ashenlum/Build the sound bank`. A file without an id is an error and is left out.

## New ids (106), add at the END of `SoundId`, in this order
FootstepStone, FootstepWood, LandHard, RunStop, ClothTurn, HitFleshHeavy, HitFleshLast, HitBone, HitBoneHeavy, HitBoneLast, HitWood, HitWoodHeavy, HitWoodLast, HitStone, HitStoneHeavy, HitStoneLast, ClangWall, ScavengerStep, ScavengerAlert, ScavengerTell, ScavengerAttack, ScavengerHurt, ScavengerDeath, PegionWing, PegionAlert, PegionTell, PegionAttack, PegionHurt, PegionDeath, KiwiStep, KiwiAlert, KiwiTell, KiwiAttack, KiwiHurt, KiwiDeath, WeaverSway, WeaverAlert, WeaverTell, WeaverAttack, WeaverStick, WeaverHurt, WeaverDeath, TextOpen, TextNext, TextClose, HitUnder, WeigherTurn, WeigherSquat, WeigherSquatShort, WeigherLeave, WeigherShadow, WeigherFall, WeigherLand, WeigherStuck, WeigherFree, WeigherDraw, WeigherDrawShort, WeigherSweep, WeigherPeckTell, WeigherPeck, WeigherHopTell, WeigherHopLand, WeigherHurt, WeigherIron, WeigherPart, IronOff, WeigherEnd, PanCreak, PanRise, VoiceWeigher, ColdRoots, BirdGive, BirdFeathers, FlameCatch, BirdSparks, RootsBurn, TuneNote, FlameFall, WindowLight, HabitAsh, HabitStone, HabitLoaf, HabitRope, HabitWring, HabitWarm, BoyHop, HabitWater, HearthCatch, FrostRun, GoalNote, KiwiRun, KiwiSkid, KiwiPeck, KiwiTurn, ScavengerStuck, ScavengerTug, ScavengerFree, HitDouble, HitBurn, SwingBurn, FlameUp, FlameDown, BurnAway, SleeperBreath, SleeperTwitch, SleeperStir

**New since round two: the last twenty-two**, from `HabitWarm` on. Round five: `ScavengerStuck, ScavengerTug, ScavengerFree, HitDouble`. Round six: `HitBurn, SwingBurn, FlameUp, FlameDown, BurnAway`. The very last three: `SleeperBreath, SleeperTwitch, SleeperStir`. **`ColdRoots` was made again** and has its id already; it is the blow on shut roots ("RootsCold"). `FlameNear` has no id, it is a loop in `Music/`. **Made again in round six: `HitUnder`** (lighter, shorter). Everything before them keeps its place, so no number moves.

Gone since round one: `PegionTellLong`, `KiwiTellLong`. The plain `PegionTell` is 0.80 s now and `KiwiTell` 0.75 s. `ScavengerTell` .85 and `WeaverTell` .80 stay. They have to go in **together with** the new wind-ups: with today's 0.40 s the pigeon would strike in the middle of its own warning.

## `Assets/Editor/AudioBuilder.cs`: what must change
Today it gives .6 (4.4 dB less) to every warning, to `HitFleshLast` and to everything of the Weigher, lets only every second footstep through (a step comes every .18 s, the gap is .3), and bends warnings by 5 %, which makes them up to 40 ms too long or short.

**Lines 13-15**, the numbers in `gaps`. `Footstep`, `Jump`, `Land`, `Pickup`, `WallSlide` change, the others are new; `KingWarn`, `KingBeam`, `WardenFloor`, `Steam`, `MotherReed` stay as they are:
```csharp
private static readonly Dictionary<string, float> gaps = new() {
    { "Footstep", 0.12f }, { "FootstepStone", 0.12f }, { "FootstepWood", 0.12f }, { "Jump", 0.08f }, { "Land", 0.1f }, { "LandHard", 0.2f },
    { "Pickup", 0.03f }, { "UIClick", 0f }, { "WallSlide", 0.24f }, { "Interact", 0.15f }, { "RunStop", 0.3f }, { "ClothTurn", 0.12f },
    { "ScavengerAlert", 1f }, { "PegionAlert", 1f }, { "KiwiAlert", 1f }, { "WeaverAlert", 3f }, { "WeaverSway", 2f }, { "PanCreak", 1.4f },
    { "WeigherStuck", 0.8f }, { "VoiceSoft", 0.12f }, { "VoiceDealer", 0.11f }, { "VoiceBird", 0.11f }, { "VoiceSmith", 0.13f }, { "VoiceOld", 0.13f },
    { "VoiceWeigher", 0.16f }, { "Break", 0.08f }, { "Ignite", 0.1f }, { "Heal", 0.5f }, { "Death", 1f }, { "Arrive", 1f },
    { "Rest", 1f }, { "DoubleJump", 0.08f }, { "Dash", 0.1f }, { "Attack", 0.06f }, { "SwingFist", 0.06f }, { "SwingSpear", 0.06f },
    { "SwingKatana", 0.06f }, { "HitFleshHeavy", 0.06f }, { "HitFleshLast", 0.06f }, { "HitBoneHeavy", 0.06f }, { "HitBoneLast", 0.06f }, { "HitWoodHeavy", 0.06f },
    { "HitWoodLast", 0.06f }, { "HitStoneHeavy", 0.06f }, { "HitStoneLast", 0.06f }, { "Clang", 0.08f }, { "ClangWall", 0.15f }, { "HitTaken", 0.1f },
    { "Kill", 0.08f }, { "ScavengerStep", 0.15f }, { "ScavengerTell", 0.1f }, { "ScavengerAttack", 0.1f }, { "ScavengerHurt", 0.1f }, { "ScavengerDeath", 0.1f },
    { "PegionWing", 0.12f }, { "PegionTell", 0.1f }, { "PegionAttack", 0.1f }, { "PegionHurt", 0.1f }, { "PegionDeath", 0.1f }, { "KiwiStep", 0.1f },
    { "KiwiTell", 0.1f }, { "KiwiAttack", 0.1f }, { "KiwiHurt", 0.1f }, { "KiwiDeath", 0.1f }, { "WeaverTell", 0.1f }, { "WeaverAttack", 0.1f },
    { "WeaverStick", 0.1f }, { "WeaverHurt", 0.1f }, { "WeaverDeath", 0.1f }, { "TextOpen", 0.1f }, { "TextNext", 0.08f }, { "TextClose", 0.1f },
    { "WeigherHurt", 0.6f }, { "PanRise", 0.3f }, { "KiwiRun", 0.3f }, { "KiwiSkid", 0.3f }, { "KiwiTurn", 0.2f }, { "HitDouble", 0.1f },
    { "ScavengerStuck", 0.3f }, { "ScavengerTug", 0.05f }, { "HitUnder", 0.06f }, { "HitBurn", 0.06f }, { "SwingBurn", 0.06f }, { "FlameUp", 0.5f },
    { "FlameDown", 0.5f }, { "SleeperBreath", 0f }, { "SleeperTwitch", 0.4f }, { "SleeperStir", 3f }, { "ColdRoots", 0.1f }, { "KingWarn", 0.12f },
    { "KingBeam", 0.08f }, { "WardenFloor", 0.6f }, { "Steam", 0.2f }, { "MotherReed", 0.08f },
};
```
**Line 18**, `hands`: leave it. **Line 42**, the volume, becomes
```csharp
e.FindPropertyRelative("volume").floatValue = hands.Contains(takes.Key) || takes.Key.StartsWith("Hit") || takes.Key.StartsWith("Weigher") || takes.Key.Contains("Tell") ? 1f : takes.Key.StartsWith("Voice") ? 0.8f : 0.6f;
```
`Contains("Tell")` also lifts the old warnings (EnemyTell, BruteTell ...) by 4.4 dB. That is wanted: they were quieter than the blows that cover them. `HitTaken` is lifted too.

**Line 43**, the pitch, becomes
```csharp
e.FindPropertyRelative("pitchVariance").floatValue = Pitch(takes.Key);
```
and under `Files(...)`:
```csharp
    // A warning is as long as its wind-up, and pitch changes length. Scenes and single notes do not vary at all.
    private static readonly string[] exact = { "Tell", "KiwiRun", "WeigherSquat", "WeigherDraw", "WeigherShadow" }, still = { "Bird", "Flame", "Hearth", "Frost", "GoalNote", "TuneNote", "WeigherEnd", "WeigherTurn", "Arrive", "Rest", "Death", "BurstCharge", "GateShut" };
    private static float Pitch(string q) => exact.Any(q.Contains) ? 0.02f : still.Any(q.StartsWith) ? 0f : q.StartsWith("Voice") ? 0.03f : 0.05f;
```
New in round three: `"KiwiRun"` in `exact`, three names in `still`, `KiwiRun`, `KiwiSkid` and `KiwiTurn` in `gaps`. The habits stay at .6.

What it does, in my mock mixes (share of a wind-up in which the warning stands out, worst case of each): under today's volumes kiwi 44 %, pigeon 76, carrion bird 50, weaver 71, her sweep 55, her pecks 44. With these lines: 62, 82, 61, 71, 73, 56.

## The mixer: three steps in the Editor
I could not open the mixer (it is not in my copy) nor Unity's manual from here, so names of fields are from memory. The numbers I worked out on two mock scenes (30 s of walking and four fights; 34 s of the Weigher with her music).

**1. Head room and a safety net.** As it stands the sum goes to 1.7-1.9 times full scale in a fight (the old sounds: 1.8), and that is clipping.
- Window > Audio > Audio Mixer, click the group `Master`. `MasterVolume` belongs to the settings menu, so do not touch that fader. Add > **Compressor**, as the last effect.
- On the groups `SFX` and `Music` the faders belong to the menu as well. So the 3 dB less go in front of the compressor: Make-up gain of the Compressor at 0, and a new group `All` between Master and its two children (drag `SFX` and `Music` onto it), fader at **-3 dB**.
- Compressor: Threshold **-10 dB**, Attack **10 ms** (the edge of a blow gets through), Release **100 ms**, Make up gain **0**.
- Worked out with 4:1: highest peak .95 (walk) and .93 (Weigher), nothing over full scale; it pulls more than 3 dB for 1.8 % and 6.2 % of the time. Without the compressor -4 dB alone still leaves 1.09 and 1.17.

**2. His blows step back while a warning runs (5 dB).** Two ways, take the first:
- *In code, exact:* new group `Hands` under `SFX`. In `SoundManager.PlayInternal`, what starts with Attack, Swing, Hit, Kill, Clang, Dash, Jump, Land, DoubleJump, DrawCut goes to `Hands`. Right-click the fader's `Volume` > Expose, call it `HandsVolume`. When a warning is played: `HandsVolume` to **-5 dB in 20 ms**, hold for the length of its clip up to its wind-up, back to 0 **in 150 ms**. Only that one clock, a second warning makes it longer.
- *Only in the mixer:* new group `Warnings`, on it Add > **Send** to a **Duck Volume** on `Hands`. Threshold -35 dB, Ratio 300 %, Attack 10 ms, Release 150 ms, and turn the threshold until the meter shows about 5 dB. Less exact, and not worked out.
- Worked out: worst cases go from 62 to 81 % (kiwi under two blows), 61 to 72 (carrion bird), 71 to 88 (weaver), 56 to 78 (her pecks). **Against the Weigher take 8 dB:** at 5 dB her sweep stays at 73 % under one of his blows, at 8 dB it is 91 % and her pecks 89; 10 dB brings nothing more.

**3. Music steps back.** For the sleeping bird 9 dB from 0.0 to 2.2 s, in .4 s, back in 2 s. At the end of the Weigher the music stops with the first iron. For his death -12 dB in .3 s. Expose `MusicVolume` is the menu's; use `MusicDirector`'s own `Level`.

## The two birds are two
| | The **Old Bird**, x 66, a person | The **sleeping bird**, x 147, `HungryLamp` |
| --- | --- | --- |
| 0.0 | `HearthCatch`, instead of LampFeed and of Ignite. Music 9 dB down | `BirdGive`. Music 9 dB down |
| then | 0.17 `FrostRun` (0.72 s, as long as the frost runs) | 0.6 `BirdFeathers`, over before 1.4. **1.4-2.2 nothing** |
| then | 0.89 `GoalNote`, the first picture in which she looks at the far light | 2.2 `FlameCatch`, music comes back. 3.0 `BirdSparks` |
| then | from 2.1 the words, `VoiceOld`. The note has stepped back by itself and goes on very softly. Music comes back over 2 s | roots `RootsBurn`, three blows with `HitUnder`, the words `TuneNote` |

Times are those of تالا's final clips (`OldBird/thaw`, `SleepingBird/wake`), 0 is their first picture.

`CheckPoint.Interact` plays LampFeed and, when the fire is free, goes straight to `BeginRest`, which plays `Rest`: for this first lighting leave `Rest` out, or it lies over the frost and the note. `GoalNote` belongs to the goal of the game and to nothing else: play it again only where he is shown that light (the Boy's "See that light?", the end). It rings 7.5 s with its tail and fits over Ashfall and the air of the town (the first is in A, the floor of the second is a D).

## The kiwi
Warning .75 s, then `KiwiAttack` **and** `KiwiRun` in the first frame of the run. The code runs .66 s: `KiwiRun` is seven feet, one every .1 s (run_0 and run_2); if it runs into something earlier, stop the source. `KiwiSkid` in the frame in which the speed becomes 0. `KiwiStep` is for Walk and Chase only. `KiwiAlert` with Notice, `KiwiTurn` with Turn, `KiwiHurt` with Hurt, `KiwiDeath` with Dead, each on the first picture. The bill is on the floor in `peck_0`, not in `peck_1`.

## The Scavenger's bill is stuck: double blows
Clips and times are تالا's (`Animation/HANDOFF.md`). Put on the film: `scavenger_stuck_sound.mp4`.
- `ScavengerAttack` at the start of `Bite`. It hits him: `HitTaken` in that frame, and nothing when the clip `Free` starts. It misses: `ScavengerStuck` at `Stuck` 0.
- `ScavengerTug` at `Stuck` 240 (loudness .6), 500, 870 and 960 ms, `ScavengerStep` at 820. They hang on the clock of `Stuck`, which runs on under `StuckHurt`; one that falls inside a `StuckHurt` is left out. The last two are 90 ms apart, so the gap of `ScavengerTug` is .05.
- `ScavengerFree` at `LiftOff` 0. Killed while stuck: no `ScavengerFree`.
- **`HitDouble` replaces, it does not lie over.** While a blow counts double it is the only blow sound: not HitDealt or HitBone, not `...Heavy` or `...Last`, and under it only what his tier adds (next section). So the right moment always sounds the same. `Attack` (the swing) and `ScavengerHurt` stay.
- **The double blow also kills:** `HitDouble` **instead of Kill**, in the same frame, and `ScavengerDeath` .04 s later as always: its falls lie on `StuckDead` 230 and 330 within 10 ms, and it was made shorter for that. Both together would be a heap, and Kill alone would hide that it was the right moment. `TakeDamage` has to say that the blow counted double before the sound is chosen.
- AudioBuilder: the volume line gives `HitDouble` 1 by itself (it begins with Hit); three numbers in `gaps`.

## Less life, harder blows: what plays in each tier
One blow is **one blow sound and at most one under it, in the same frame**. Nothing else is added, whatever else is true.

| | whole (over 66 %) | cracked | burning (33 % and less) |
| --- | --- | --- | --- |
| his swing | the weapon's own (`Attack`, `Swing...`) | the same | the same **+ `SwingBurn`** |
| normal blow | `HitDealt` (or bone, wood, stone): **.89** | + `HitUnder`: **1.32** | + `HitBurn`: **1.38** |
| last of a chain, dive, draw cut | `HitFleshHeavy` (or `...Heavy`): **.89** | + `HitUnder`: **1.37** | `HitFleshLast` (or `...Last`) + `HitBurn`: **1.67** |
| double blow | `HitDouble`: **.89** | + `HitUnder`: **1.63** | + `HitBurn`: **1.65** |
| it kills | `Kill`: **.89** | + `HitUnder`: **1.51** | + `HitBurn`: **1.50** |
| a double blow kills | `HitDouble`, no Kill | as double | as double |

So: cracked always adds `HitUnder`, burning always adds `HitBurn`. The numbers are summed peaks without the mixer, without the swing; with it up to 2.0. The head room and the compressor are needed for this.

**Each step is heard as harder.** A-weighted level of the first 150 ms in dB, swing in it, mean of 12 takes; in brackets without everything under 250 Hz (a small speaker); then weight under 120 Hz:
| | whole | cracked | burning |
| --- | --- | --- | --- |
| normal | -14.9 (-15.4) / -16.8 | -13.5 (-13.9) / -15.6 | -12.1 (-12.4) / -13.3 |
| last | -14.4 (-14.9) / -12.3 | -13.0 (-13.4) / -12.2 | -11.3 (-11.7) / -10.0 |
| double | -12.1 (-12.4) / -12.9 | -11.3 (-11.5) / -11.8 | -10.3 (-10.6) / -11.5 |
| kill | -14.7 (-15.2) / -13.9 | -13.2 (-13.6) / -13.2 | -12.0 (-12.3) / -11.9 |

Smallest steps: the double (about 1 dB each) and the weight of a cracked last blow (.1 dB). A double stays a double in every tier: nearest neighbour right in 36 of 36, also through a phone. Three blows .38 s apart get at most 1.9 dB louder.

**The fire on him**
- `FlameUp` (`flame_up` 0) and `FlameDown` (`flame_sink` 0; it is full at .17 and knocks at .2, when `flame_fill` is full). A blow on him, or a gift of life to the bird, takes him **down a tier**: `FlameUp`. First picture of the bigger flame, also in the frame of `HitTaken` (it is 8 dB quieter in the game and still 4 dB over it in its own range). `FlameDown`: healing takes him **up** a tier. Never both, never at loading or respawn. If a blow skips a tier, once.
- `BurnAway`: made for **نور's cinders** (the effect in the game; تالا's `BurnPattern` is dropped). One call in the frame of the burning killing blow, besides `Kill` and the death sound: 0 to .12 s the body goes black (dry ticks), then the fire eats through it, fullest at about .3, over at .6, then loose cinders to 1.2 s. **Not for bosses**, and only when the killing blow was a burning one.
- `track`: no sound of its own, `FlameNear` is there. Burning dash: `FlareDash`, as now.
- `Music/FlameNear.mp3`, loop **48 s**, file 52, for `MusicDirector` like the ember layer, but **as an effect** (SfxGroup), and in every scene and every fight:
  - `Swap(ref flame, "FlameNear", 48f, 0f, 1f, true)` once in `Arrived`; in `Update` `flame.FadeTo(low ? (DialogueManager.IsDialogueActive ? .7f : 1f) : 0f, low ? .6f : .5f, false)`. Level is squared there: .7 is 6 dB less. Start it in the frame of `FlameUp`, end it with `FlameDown`, dead = 0.
  - No beat in it: its level wanders 1.5 dB, the strongest return is .31 (a beat is over .5). It is 2 dB over the air and 4 over Ashfall in its own range (150-900 Hz), 6 dB **under** the Weigher's music: in her fight it is more felt than heard. I left it so, her warnings need the room.

On the film: `tiers_sound.mp4`, 0 to 15.27 s. Three heroes fight at once until 6.47: only air and music there. Then one hero falls through the tiers and heals, with everything, `FlameNear` and `Ember` too. Her blows land in the first frame of the swing, so swing and blow start together. The peak is over full scale before the mixer. `FlameDown` at both healing steps, 13.22 and 13.92 s, 14 dB or more over everything else in its range. The film still shows تالا's old cinders. The sound of healing itself (`Heal`) is left out, so that `FlameDown` can be judged.

**The music layer `Ember`** (72 a minute, 4/4, 8 bars = 26.67 s, drums only)
- **Ordinary fights: yes.** Every region runs at 72 in 4/4; Ashfall is 80 s = 3 rounds of it, with the pause 133.33 = 5 rounds. Its skins lie spread from C2 to G2, the strongest semitone holds 12 %, so it has no key to clash with A.
- **Weigher: no, confirmed.** She has 100 a minute and seven beats (bar 4.2 s), Ember bars of 3.33 s: beats meet every 15 s, bar lines every 210 s. `FlameNear` alone. `Choose` already does this: in a fight with its own music `ember` is null.
- **To change:** today Ember runs whenever he is low, also when he walks alone. It is a heart; for minutes it is an alarm. Condition `low` **and** an enemy in Chase or Attack within 15 units, or less than 4 s ago. Otherwise 0. `FlameNear` carries the rest.

## The sleeping bird breathes before she is woken (x 147)
Breath alone, no heartbeat: a heart says danger, a breath says alive. NOT tried in Unity.
- `SleeperBreath_1.wav` is **one loop of 26.4 s: six different breaths of 4.4 s**. Each begins with the breath OUT: 0 to 1.7 out, still to 2.5, in to 4.1 (feathers at the top from 3.5), held to 4.4. Import: Decompress On Load, no mp3, or the seam gets a hole. It needs its own looping source, `SoundManager.Play` cannot do it.
- **The clock is her clip** (`Clips_sleeper.json`, final): `sleep` and `listen` both begin with the breath OUT, like the sound, so there is **no offset** (earlier text said 1.9 s: wrong now). Whenever one of them begins at T seconds the source goes to one of the six breaths + T.
- **Start rule:** he comes within **14** units while she sleeps: `sleep` from 0 and the source with it. Over 20 units: stop.
- `twitch`: the breath sinks in .45 s, as long as the clip; then `sleep` goes on at 2.5 s, the breath in.
- **Loudness by distance** (hero to bird): -4 dB at 0, -8 at 6, -14 at 14, -26 at 17, -64 at 20, straight lines between (the 4 dB on top are for `listen`). `panStereo` = (bird.x - hero.x) / 10, at most .7.
- **He stays:** after 8 s within 6 units it goes down 4 dB over 4 s, and comes back when he leaves. So it does not tire him.
- `SleeperTwitch` at 0 of `twitch`, and at 0 of **`stir_again`** (a blow while she listens: not `SleeperStir` a second time).
- **Shut roots (x 154) are struck:** `Attack` and `ColdRoots`, **instead of** HitDealt: no HitUnder, HitBurn, spark or pause. Dull dry wood, 7 % of it under 120 Hz (HitDealt 26).
- **`stir`** begins **.2 s after the first blow** (the heat in the floor root runs to her first; our film shows it in the frame of the blow): `SleeperStir` at 0 of the clip, in its own voice, the next blows neither cut nor restart it. The breath fades in .08 s.
- **`listen`**: the same loop from its breath out, with an `AudioHighPassFilter` at 320 Hz and 4 dB more: nearer and lighter.
- **Wake** (`wake`, `wake_right`, `wake_heard`, `wake_heard_right`, same times): in the frame of `BirdGive` the source fades in .08 s and stops for good. Woken or loaded as woken: never start it.

```csharp
// SleepingBird.cs changes the clips and calls: sleep or listen begins -> Breathe; any other clip begins -> Hush.
public class SleeperBreath : MonoBehaviour {
    [SerializeField] private AudioClip breath;
    private const float Cycle = 4.4f;
    private static readonly float[] at = { 0, 6, 14, 17, 20 }, level = { -4, -8, -14, -26, -64 };
    private static float Decibel(float d) { for (int i = 1; i < 5; i++) if (d < at[i]) return Mathf.Lerp(level[i - 1], level[i], Mathf.InverseLerp(at[i - 1], at[i], d)); return -80f; }
    private AudioSource s; private AudioHighPassFilter light; private Transform hero;       // find him as MusicDirector does
    private float near, soft, open = 1f, closing; private bool listening;

    private void Awake() {
        s = gameObject.AddComponent<AudioSource>(); s.clip = breath; s.loop = true; s.playOnAwake = false; s.volume = 0f;
        s.outputAudioMixerGroup = SoundManager.Instance.SfxGroup;
        light = gameObject.AddComponent<AudioHighPassFilter>(); light.cutoffFrequency = 320f; light.enabled = false;
    }
    public void Breathe(float from, bool listen) {          // from: seconds into the clip: 0, or 2.5 after a twitch
        listening = listen; light.enabled = listen; closing = 0f; open = 1f; Level(); s.time = Cycle * Random.Range(0, 6) + from; s.Play();
    }
    public void Hush(float seconds) => closing = 1f / seconds;   // .45 for twitch, .08 for stir, stir_again and wake
    private void Update() {
        if (!s.isPlaying) return;
        if (closing > 0f && (open -= closing * Time.deltaTime) <= 0f) { s.Stop(); return; }
        Level();
    }
    private void Level() {
        if (hero == null) return;
        float dx = transform.position.x - hero.position.x, d = ((Vector2)(transform.position - hero.position)).magnitude;
        near = d < 6f ? near + Time.deltaTime : 0f;
        soft = Mathf.MoveTowards(soft, near > 8f ? -4f : 0f, (near > 8f ? 1f : 4f) * Time.deltaTime);
        s.volume = open * Mathf.Pow(10f, (Decibel(d) + soft + (listening ? 4f : 0f)) / 20f);
        s.panStereo = Mathf.Clamp(dx / 10f, -.7f, .7f);
    }
}
```

Breath out over everything else, dB, best three of 24 bands; middle / worst place in the music:
| units | wind alone | wind and Ashfall | while he holds to heal (`BurstCharge`) | phone (over 300 Hz), wind and Ashfall |
| --- | --- | --- | --- | --- |
| 14 | 25 / 14 | 13 / 6 | **3 / 0** | 14 / 8 |
| 10 | 28 / 17 | 16 / 9 | 6 / 3 | 17 / 11 |
| 6 | 32 / 20 | 20 / 13 | 9 / 7 | 21 / 14 |
| 2 | 37 / 25 | 25 / 18 | 14 / 12 | 25 / 19 |

`SleeperStir` at 6 units over his four blows, wind and music: 6 to 35 dB from .1 to .8 s (the breath in); its first .1 s lies under the first blow and the half breath out under the third. On a phone the same. `listen` is 2.5 dB louder than sleep.

A runner (13.8 units a second) hears it stand out from about .2 s after entering until he is 9 to 10 units past her. The words `Hold to heal` make no sound; if he really holds the button 14 units away, his own breath covers hers. Preview: `sleeper_near.mp3`; on the film: `sleeper_near_sound.mp4`.

## The people
Times are in the table below, from `Clips_people.json`. Two events want half loudness (Boy 5820, Rope Man 7290): `PlayFrom` needs a last argument `loudness = 1f` that multiplies `scale`. Without it leave those two out. `Play` takes any take at random; never the same twice running would help here more than anywhere else, they repeat as long as he stands there.

## Needed in the code
1. **Which blow.** `PlayerCombat` line 412, `LightDive` 100 and `EmberForm` 153 all ask for HitDealt or Kill. They need a small chooser: material (a field on the thing struck, flesh if empty) and strength. What each tier plays: the table in "Less life, harder blows".
2. **Each bird its own sounds.** `BasicEnemyAttack`, `FlyingEnemyAttack` and `EnemyHealth` need SoundId fields (step, alert, tell, attack, hurt, death) that fall back to today's ids.
3. **The Weigher.** In `Weigher.cs` swap the ids at lines 101 (Squat, or SquatShort if not `first`), 110 (Leave), 133 (Fall), 147 (Land), 163 (Draw, or DrawShort), 168 (Sweep), 187 (HopTell), 197 (Leave), 210 (HopLand), 221 (PeckTell), 226 (Peck), 245 (Iron), 262 (IronOff). New calls: Shadow after `Show(false)`, Stuck and Free, Turn, End, PanRise, PanCreak, Hurt.
   **Later parts are faster** (sweep .45 and .41 instead of .50). Give `SoundManager.Play` a second argument `speed = 1f` that multiplies `s.pitch`, and call the warnings with `length of the sound / wind-up`: 1.11 in part 2, 1.22 in part 3. They get shorter and higher together, which is what a harder part should sound like. For the irons: `IronOff` with 1, 1.04, 1.08, 1.12, each lighter than the last. Without this the warnings run up to 90 ms into the blow.
4. **Sounds that must be stoppable:** `BurstCharge`, `WeigherShadow`, `WeigherStuck`. `Play` returns nothing today.
5. **Syllables.** One every third letter is one every 0.1 s, and a syllable is 0.1-0.2 s. Set `lettersToSyllable` to 4 or 5, or leave it to the gaps, which drop every second one.
6. **Ground.** FootstepStone and FootstepWood need to know what he stands on.

## Music and air (`Music/`, mp3, 48 kHz, 160 kbit, each file is its loop + 4 s of ringing), unchanged since round one
| File | Loop | Put it |
| --- | --- | --- |
| Ashfall.mp3 | 80 s (72 a minute, 24 bars) | replaces the same file; Ember fits under it as before |
| BossWeigher.mp3 | **75.6 s** (100 a minute, seven beats to the bar, 18 bars) | new: `loops["BossWeigher"] = 75.6f`, and `music = "BossWeigher"` on the Weigher's RegionEncounter |
| FlameNear.mp3 | **48 s** | new: his own fire while he burns, see above |
| AirAshfall.mp3 | 56 s | replaces the same file |
| AirTown.mp3 | 56 s | new: `places["Town"]` air, instead of AirSpires |

## The table
| id (* = new) | files | seconds | fire it | volume | pitch variance | min interval |
| --- | --- | --- | --- | --- | --- | --- |
| Footstep | Footstep_1..8 | 0.41 | PlayerMovement.TickFootsteps, ash (as now) | 0.6 | 0.05 | 0.12 |
| FootstepStone* | FootstepStone_1..8 | 0.50 | same place, when the ground under him is stone | 0.6 | 0.05 | 0.12 |
| FootstepWood* | FootstepWood_1..8 | 0.39 | same place, when it is planks (the town) | 0.6 | 0.05 | 0.12 |
| Jump | Jump_1..4 | 0.75 | as now | 0.6 | 0.05 | 0.08 |
| DoubleJump | DoubleJump_1..4 | 0.97 | as now | 0.6 | 0.05 | 0.08 |
| Land | Land_1..5 | 0.70 | as now, a fall slower than about 18 units/s (my guess, tune it) | 0.6 | 0.05 | 0.1 |
| LandHard* | LandHard_1..4 | 1.21 | instead of Land when he falls faster | 0.6 | 0.05 | 0.2 |
| WallSlide | WallSlide_1..5 | 0.94 | as now, asked every frame | 0.6 | 0.05 | 0.24 |
| Dash | Dash_1..4 | 0.91 | as now | 0.6 | 0.05 | 0.1 |
| RunStop* | RunStop_1..5 | 0.72 | he was running and lets go of the stick, or turns round at speed | 0.6 | 0.05 | 0.3 |
| ClothTurn* | ClothTurn_1..6 | 0.56 | his facing changes on the ground | 0.6 | 0.05 | 0.12 |
| Attack | Attack_1..6 | 0.68 | ember blade (as now) | 1.0 | 0.05 | 0.06 |
| SwingFist | SwingFist_1..5 | 0.52 | as now | 1.0 | 0.05 | 0.06 |
| SwingSpear | SwingSpear_1..5 | 0.71 | as now | 1.0 | 0.05 | 0.06 |
| SwingKatana | SwingKatana_1..5 | 0.73 | as now | 1.0 | 0.05 | 0.06 |
| HitDealt | HitDealt_1..6 | 1.25 | light blow on flesh (as now) | 1.0 | 0.05 | 0.05 |
| HitFleshHeavy* | HitFleshHeavy_1..5 | 1.59 | third blow of a chain, dive, draw cut | 1.0 | 0.05 | 0.06 |
| HitFleshLast* | HitFleshLast_1..4 | 1.91 | burning: the LAST blow of a chain, dive, draw cut, with HitBurn | 1.0 | 0.05 | 0.06 |
| HitBone* | HitBone_1..5 | 0.95 | bone, shell, armour: the carrion bird, IArmoured | 1.0 | 0.05 | 0.05 |
| HitBoneHeavy* | HitBoneHeavy_1..5 | 1.14 | same, heavy | 1.0 | 0.05 | 0.06 |
| HitBoneLast* | HitBoneLast_1..4 | 1.63 | same, burning, last blow of a chain | 1.0 | 0.05 | 0.06 |
| HitWood* | HitWood_1..5 | 0.87 | crates, boards, pots of wood, KitePeg, TetherPeg, LiftKnot | 1.0 | 0.05 | 0.05 |
| HitWoodHeavy* | HitWoodHeavy_1..5 | 1.09 | same, heavy, or when it breaks | 1.0 | 0.05 | 0.06 |
| HitWoodLast* | HitWoodLast_1..4 | 1.65 | same, burning, last blow of a chain | 1.0 | 0.05 | 0.06 |
| HitStone* | HitStone_1..5 | 1.07 | BreakableWall, GaleStone, bells of stone | 1.0 | 0.05 | 0.05 |
| HitStoneHeavy* | HitStoneHeavy_1..5 | 1.43 | same, heavy, or when it breaks | 1.0 | 0.05 | 0.06 |
| HitStoneLast* | HitStoneLast_1..4 | 1.92 | same, burning, last blow of a chain | 1.0 | 0.05 | 0.06 |
| Clang | Clang_1..4 | 1.30 | iron, a parry, IronWeight (as now) | 0.6 | 0.05 | 0.08 |
| ClangWall* | ClangWall_1..5 | 1.22 | his swing meets solid ground or a wall and nothing living | 0.6 | 0.05 | 0.15 |
| HitTaken | HitTaken_1..5 | 1.07 | as now | 1.0 | 0.05 | 0.1 |
| Kill | Kill_1..5 | 1.72 | as now | 1.0 | 0.05 | 0.08 |
| Death | Death_1..1 | 7.09 | as now | 0.6 | 0.0 | 1.0 |
| Heal | Heal_1..2 | 2.66 | as now | 0.6 | 0.05 | 0.5 |
| ScavengerStep* | ScavengerStep_1..6 | 0.94 | each foot on the ground (frame of the walk) | 0.6 | 0.05 | 0.15 |
| ScavengerAlert* | ScavengerAlert_1..3 | 1.80 | first frame of Chase | 0.6 | 0.05 | 1.0 |
| ScavengerTell* | ScavengerTell_1..4 | 1.55 | instead of EnemyTell. Made for a wind-up of 0.85 s | 1.0 | 0.02 | 0.1 |
| ScavengerAttack* | ScavengerAttack_1..4 | 1.05 | instead of EnemyLunge | 0.6 | 0.05 | 0.1 |
| ScavengerHurt* | ScavengerHurt_1..4 | 1.12 | EnemyHealth.TakeDamage, not dead | 0.6 | 0.05 | 0.1 |
| ScavengerDeath* | ScavengerDeath_1..3 | 1.96 | when it dies, 0.04 s after Kill (or HitDouble). Fits `Dead` and `StuckDead` | 0.6 | 0.05 | 0.1 |
| PegionWing* | PegionWing_1..6 | 0.97 | each down-beat of the wings | 0.6 | 0.05 | 0.12 |
| PegionAlert* | PegionAlert_1..3 | 1.77 | first frame of Chase | 0.6 | 0.05 | 1.0 |
| PegionTell* | PegionTell_1..4 | 1.60 | instead of EnemyTell, wind-up 0.80 s | 1.0 | 0.02 | 0.1 |
| PegionAttack* | PegionAttack_1..4 | 1.35 | instead of EnemyDive | 0.6 | 0.05 | 0.1 |
| PegionHurt* | PegionHurt_1..4 | 1.20 | as above | 0.6 | 0.05 | 0.1 |
| PegionDeath* | PegionDeath_1..3 | 1.97 | as above | 0.6 | 0.05 | 0.1 |
| KiwiStep* | KiwiStep_1..6 | 0.66 | `Kiwi/Walk` at 0 and .50 s, `Chase` at 0 and .30 (walk_0, walk_3) | 0.6 | 0.05 | 0.1 |
| KiwiAlert* | KiwiAlert_1..3 | 1.42 | `Kiwi/Notice`, first frame | 0.6 | 0.05 | 1.0 |
| KiwiTell* | KiwiTell_1..4 | 1.35 | instead of EnemyTell, wind-up 0.75 s | 1.0 | 0.02 | 0.1 |
| KiwiAttack* | KiwiAttack_1..4 | 0.93 | first frame of the run, instead of EnemyLunge | 0.6 | 0.05 | 0.1 |
| KiwiHurt* | KiwiHurt_1..4 | 1.01 | `Kiwi/Hurt`, first frame | 0.6 | 0.05 | 0.1 |
| KiwiDeath* | KiwiDeath_1..3 | 1.67 | `Kiwi/Dead`, first frame: the body is down at .29 | 0.6 | 0.05 | 0.1 |
| WeaverSway* | WeaverSway_1..4 | 1.73 | now and then while she hangs (every 4-9 s, not regular) | 0.6 | 0.05 | 2.0 |
| WeaverAlert* | WeaverAlert_1..3 | 1.56 | when he first comes into her 2.6 + 2 units, before she may strike | 0.6 | 0.05 | 3.0 |
| WeaverTell* | WeaverTell_1..4 | 1.53 | WeaverAI.Stitch instead of BirdScream (a boss's cry, longer than her wind-up). 0.80 s | 1.0 | 0.02 | 0.1 |
| WeaverAttack* | WeaverAttack_1..4 | 1.50 | WeaverAI.Stitch instead of EnemyDive | 0.6 | 0.05 | 0.1 |
| WeaverStick* | WeaverStick_1..4 | 0.94 | new call: when `y` has reached `stop`, before clips.Play("stuck") | 0.6 | 0.05 | 0.1 |
| WeaverHurt* | WeaverHurt_1..4 | 1.20 | as above | 0.6 | 0.05 | 0.1 |
| WeaverDeath* | WeaverDeath_1..3 | 2.11 | as above | 0.6 | 0.05 | 0.1 |
| VoiceSoft | VoiceSoft_1..12 | 0.49 | the traveller (as now) | 0.8 | 0.03 | 0.12 |
| VoiceDealer | VoiceDealer_1..12 | 0.52 | the dealer | 0.8 | 0.03 | 0.11 |
| VoiceBird | VoiceBird_1..12 | 0.63 | the Secretary | 0.8 | 0.03 | 0.11 |
| VoiceSmith | VoiceSmith_1..12 | 0.60 | the old smith | 0.8 | 0.03 | 0.13 |
| VoiceOld | VoiceOld_1..12 | 0.77 | no conversation asset in my copy uses it | 0.8 | 0.03 | 0.13 |
| TextOpen* | TextOpen_1..3 | 0.57 | DialogueManager.StartDialogue, after SetActive(true) | 0.6 | 0.05 | 0.1 |
| TextNext* | TextNext_1..4 | 0.44 | DialogueManager.HandleAdvance, a new sentence | 0.6 | 0.05 | 0.08 |
| TextClose* | TextClose_1..3 | 0.55 | DialogueManager.EndDialogue | 0.6 | 0.05 | 0.1 |
| HitUnder* | HitUnder_1..6 | 0.63 | cracked: under ANY blow of his, in the same frame (table "Less life, harder blows") | 1.0 | 0.05 | 0.06 |
| WeigherTurn* | WeigherTurn_1..1 | 2.41 | Enter(), 1.5 s after "Next.": she turns and puts her feet down | 1.0 | 0.0 | 0.05 |
| WeigherSquat* | WeigherSquat_1..4 | 1.32 | WARNING. Drop(), first fall of a string, instead of BruteTell. 0.50 s | 1.0 | 0.02 | 0.05 |
| WeigherSquatShort* | WeigherSquatShort_1..4 | 0.97 | WARNING. Drop(), every later fall. 0.25 s | 1.0 | 0.02 | 0.05 |
| WeigherLeave* | WeigherLeave_1..3 | 1.78 | she leaves a pan (Drop and Hop), instead of MatriarchGust | 1.0 | 0.05 | 0.05 |
| WeigherShadow* | WeigherShadow_1..3 | 2.32 | WARNING. Drop(), when she is out of the picture and the shadow shrinks. 0.70 s | 1.0 | 0.02 | 0.05 |
| WeigherFall* | WeigherFall_1..3 | 0.98 | Drop(), clips.Play("fall"), instead of MatriarchDive. 0.17 s | 1.0 | 0.05 | 0.05 |
| WeigherLand* | WeigherLand_1..4 | 1.79 | Drop(), scales.Slam, instead of BossSlam | 1.0 | 0.05 | 0.05 |
| WeigherStuck* | WeigherStuck_1..3 | 1.47 | when she is stuck, and again every 0.9 s until she is free | 1.0 | 0.05 | 0.8 |
| WeigherFree* | WeigherFree_1..3 | 0.99 | clips.Play("free") | 1.0 | 0.05 | 0.05 |
| WeigherDraw* | WeigherDraw_1..4 | 1.16 | WARNING. Scoop(), first of a string, instead of EnemyTell. 0.50 s | 1.0 | 0.02 | 0.05 |
| WeigherDrawShort* | WeigherDrawShort_1..4 | 0.93 | WARNING. Scoop(), every later one. 0.26 s | 1.0 | 0.02 | 0.05 |
| WeigherSweep* | WeigherSweep_1..4 | 1.16 | Scoop(), clips.Play("scoop"), instead of MatriarchDive | 1.0 | 0.05 | 0.05 |
| WeigherPeckTell* | WeigherPeckTell_1..4 | 0.94 | WARNING. Pecks(), i == 0, instead of EnemyTell. 0.38 s | 1.0 | 0.02 | 0.05 |
| WeigherPeck* | WeigherPeck_1..5 | 0.73 | Pecks(), each, instead of MatriarchDive | 1.0 | 0.05 | 0.05 |
| WeigherHopTell* | WeigherHopTell_1..4 | 1.25 | WARNING. Hop(), instead of BruteTell. 0.40 s | 1.0 | 0.02 | 0.05 |
| WeigherHopLand* | WeigherHopLand_1..3 | 1.18 | Hop(), end, instead of BossSlam | 1.0 | 0.05 | 0.05 |
| WeigherHurt* | WeigherHurt_1..4 | 1.26 | she loses life (not more than every 0.6 s, or she never stops) | 1.0 | 0.05 | 0.6 |
| WeigherIron* | WeigherIron_1..3 | 1.35 | StruckBy(), instead of Clang | 1.0 | 0.05 | 0.05 |
| WeigherPart* | WeigherPart_1..2 | 2.96 | a part begins, instead of RegionBoss's Break (line 198) and cry (line 267) for her | 1.0 | 0.05 | 0.05 |
| IronOff* | IronOff_1..4 | 1.75 | Ending(), each iron, instead of Clang | 0.6 | 0.05 | 0.05 |
| WeigherEnd* | WeigherEnd_1..1 | 4.55 | Ending(), clips.Play("light") | 1.0 | 0.0 | 0.05 |
| PanCreak* | PanCreak_1..4 | 2.32 | Scales, when `at` changes direction and nothing else happens; always in part 3 (Sway) | 0.6 | 0.05 | 1.4 |
| PanRise* | PanRise_1..3 | 1.70 | Scales.Slam, he is on the pan that goes up | 0.6 | 0.05 | 0.3 |
| VoiceWeigher* | VoiceWeigher_1..8 | 1.05 | her three lines over her head, one syllable every 0.2 s | 0.8 | 0.03 | 0.16 |
| ColdRoots* | ColdRoots_1..6 | 0.48 | his blow on shut roots, INSTEAD of HitDealt and all that goes with it | 0.6 | 0.05 | 0.1 |
| BirdGive* | BirdGive_1..1 | 1.57 | 0.0 s of the scene. Music steps back 9 dB from here to 2.2 | 0.6 | 0.0 | 0.05 |
| BirdFeathers* | BirdFeathers_1..1 | 1.23 | 0.6 s. From 1.4 to 2.2 play NOTHING | 0.6 | 0.0 | 0.05 |
| FlameCatch* | FlameCatch_1..1 | 2.27 | 2.2 s, his flame jumps | 0.6 | 0.0 | 0.05 |
| BirdSparks* | BirdSparks_1..1 | 1.73 | 3.0 s | 0.6 | 0.0 | 0.05 |
| RootsBurn* | RootsBurn_1..2 | 1.77 | the blow that burns them, instead of Break (VineGate) | 0.6 | 0.05 | 0.05 |
| TuneNote* | TuneNote_1..1 | 5.39 | when the words "Less life. Harder blows." appear | 0.6 | 0.0 | 0.05 |
| FlameFall* | FlameFall_1..1 | 3.21 | the opening: the flame is seen. Made for a fall of 1.5 s, then a second of nothing | 0.6 | 0.0 | 0.05 |
| WindowLight* | WindowLight_1..4 | 1.38 | a window or a town lamp goes on | 0.6 | 0.05 | 0.05 |
| HabitAsh* | HabitAsh_1..6 | 0.83 | `OldBird/habit` 2900 and 11280 ms | 0.6 | 0.05 | 0.05 |
| HabitStone* | HabitStone_1..6 | 0.72 | `Boy/habit` 1880 and 11420 ms; 5820 at half loudness | 0.6 | 0.05 | 0.05 |
| HabitLoaf* | HabitLoaf_1..6 | 0.70 | `Baker/habit` 2660 ms | 0.6 | 0.05 | 0.05 |
| HabitRope* | HabitRope_1..6 | 1.38 | `RopeMan/habit` 2960 ms; 7290 at half loudness | 0.6 | 0.05 | 0.05 |
| HabitWring* | HabitWring_1..6 | 1.10 | `Washer/habit` 900 and 1660 ms | 0.6 | 0.05 | 0.05 |
| Interact | Interact_1..3 | 0.68 | as now | 0.6 | 0.05 | 0.15 |
| Pickup | Pickup_1..6 | 1.14 | as now | 0.6 | 0.05 | 0.03 |
| UIClick | UIClick_1..4 | 0.32 | as now | 0.6 | 0.05 | 0.0 |
| UIBack | UIBack_1..2 | 0.32 | as now | 0.6 | 0.05 | 0.05 |
| Buy | Buy_1..2 | 0.93 | as now | 0.6 | 0.05 | 0.05 |
| Ignite | Ignite_1..2 | 2.43 | as now | 0.6 | 0.05 | 0.1 |
| Rest | Rest_1..1 | 6.53 | as now | 0.6 | 0.0 | 1.0 |
| Arrive | Arrive_1..1 | 8.12 | as now | 0.6 | 0.0 | 1.0 |
| GateShut | GateShut_1..1 | 3.16 | as now (the floor is hit at 0.85 s) | 0.6 | 0.0 | 0.05 |
| Break | Break_1..3 | 1.87 | as now | 0.6 | 0.05 | 0.08 |
| DrawCut | DrawCut_1..3 | 1.66 | as now | 1.0 | 0.05 | 0.05 |
| Lance | Lance_1..4 | 1.61 | as now | 1.0 | 0.05 | 0.05 |
| BurstCharge | BurstCharge_1..2 | 2.26 | as now, 1.0 s, as `burstChargeTime`. If he lets go early it has to be stopped | 0.6 | 0.0 | 0.05 |
| Burst | Burst_1..2 | 2.65 | as now | 0.6 | 0.05 | 0.05 |
| DiveFall | DiveFall_1..2 | 1.17 | as now | 0.6 | 0.05 | 0.05 |
| DiveLand | DiveLand_1..3 | 1.64 | as now | 0.6 | 0.05 | 0.05 |
| FlareDash | FlareDash_1..3 | 1.56 | as now | 0.6 | 0.05 | 0.05 |
| HabitWarm* | HabitWarm_1..6 | 1.26 | Old Bird by the fire, `OldBird/warm_habit` 4600 ms | 0.6 | 0.05 | 0.05 |
| BoyHop* | BoyHop_1..6 | 0.77 | Boy without stones, `tall_habit` and `coat_habit`, 2890 and 4250 ms | 0.6 | 0.05 | 0.05 |
| HabitWater* | HabitWater_1..6 | 0.91 | Washer, `Washer/habit` 9470 ms | 0.6 | 0.05 | 0.05 |
| HearthCatch* | HearthCatch_1..1 | 2.39 | `OldBird/thaw` 0 ms, instead of LampFeed (CheckPoint.Interact) and of Ignite | 0.6 | 0.0 | 0.05 |
| FrostRun* | FrostRun_1..1 | 1.01 | `OldBird/thaw` 170 ms, 0.72 s, until she looks up at 890 | 0.6 | 0.0 | 0.05 |
| GoalNote* | GoalNote_1..1 | 7.55 | `OldBird/thaw` 890 ms, first picture in which she looks at the far light. It steps back by itself after 1.2 s, she may speak over it. Later wherever he is shown that light, nowhere else | 0.6 | 0.0 | 0.05 |
| KiwiRun* | KiwiRun_1..4 | 1.03 | first frame of the run, with KiwiAttack. 0.66 s, seven feet; stop it if the run is cut short | 0.6 | 0.02 | 0.3 |
| KiwiSkid* | KiwiSkid_1..4 | 1.01 | `Kiwi/Skid`, first frame (the speed becomes 0) | 0.6 | 0.05 | 0.3 |
| KiwiPeck* | KiwiPeck_1..6 | 0.45 | `Kiwi/Peck` at 0, .34 and 1.10 s, `Kiwi/Skid` at .72 s: every `peck_0`, the bill is on the floor in it | 0.6 | 0.05 | 0.05 |
| KiwiTurn* | KiwiTurn_1..4 | 0.63 | `Kiwi/Turn`, first frame (flipX) | 0.6 | 0.05 | 0.2 |
| ScavengerStuck* | ScavengerStuck_1..4 | 0.53 | its bill misses and goes into the floor: `Scavenger/Stuck` 0 ms, never with `Free` | 0.6 | 0.05 | 0.3 |
| ScavengerTug* | ScavengerTug_1..6 | 0.65 | `Scavenger/Stuck` 240 (loudness .6), 500, 870, 960 ms; not while `StuckHurt` runs | 0.6 | 0.05 | 0.05 |
| ScavengerFree* | ScavengerFree_1..4 | 0.79 | `Scavenger/LiftOff` 0 ms. Not with the clip `Free`: there it was never stuck | 0.6 | 0.05 | 0.05 |
| HitDouble* | HitDouble_1..6 | 0.59 | a blow that counts double, INSTEAD of HitDealt, HitBone, ...Heavy, ...Last, and Kill. HitUnder or HitBurn under it by tier | 1.0 | 0.05 | 0.1 |
| HitBurn* | HitBurn_1..6 | 0.98 | burning: under HitDealt, Kill, HitDouble (and HitBone, HitWood, HitStone, ...Last), same frame | 1.0 | 0.05 | 0.06 |
| SwingBurn* | SwingBurn_1..6 | 0.72 | burning: together with the swing of any weapon | 0.6 | 0.05 | 0.06 |
| FlameUp* | FlameUp_1..3 | 0.92 | he falls a tier: first picture of the bigger flame | 0.6 | 0.0 | 0.5 |
| FlameDown* | FlameDown_1..3 | 1.07 | healing lifts him a tier: first picture of the smaller flame | 0.6 | 0.0 | 0.5 |
| BurnAway* | BurnAway_1..4 | 1.28 | a burning blow kills (not a boss): same frame, 1.2 s with the loose cinders | 0.6 | 0.05 | 0.05 |
| SleeperBreath* | SleeperBreath_1..1 | 26.40 | own looping source on the clock of `SleepingBird/sleep` and `listen`, he within 14 units. Volume by distance | 0.6 | 0.05 | 0.0 |
| SleeperTwitch* | SleeperTwitch_1..4 | 1.02 | `SleepingBird/twitch` 0 and `stir_again` 0 | 0.6 | 0.05 | 0.4 |
| SleeperStir* | SleeperStir_1..3 | 1.56 | `SleepingBird/stir` 0, .2 s after the first blow on shut roots. Once | 0.6 | 0.05 | 3.0 |

## Not made
The bells of the Bell Line and the one that answers (step 7). Full Weight: the rope that tears, the shadow over the whole pan (step 8). LampFeed, LampOut, Shot, RailRide, Ability, Paper, WeaponPull, VoiceKing, VoiceMirror, EnemyTell/Lunge/Dive and every other boss keep the old sounds.

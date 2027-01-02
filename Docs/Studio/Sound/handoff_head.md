# Sound: what to put in, and where (round eleven). For آدم

From Basil. **All of it was measured and looked at as pictures. Nobody has heard it.** Before it goes to players, somebody with ears has to play ten minutes.

**Files:** `Effects/Name_1.wav` ... (<<F>> files, stereo, 44100 Hz, 16 bit). Copy to `Assets/Sound/Effects`. Where a name exists already, **delete the old takes first**. Order matters: first the ids in `SoundId`, then `AudioBuilder.cs`, then `Ashenlum/Build the sound bank`. A file without an id is an error and is left out.

## New ids (<<N>>), add at the END of `SoundId`, in this order
<<NEW>>

**New since round two: the last thirty-eight**, from `HabitWarm` on. Round five: `ScavengerStuck, ScavengerTug, ScavengerFree, HitDouble`. Round six: `HitBurn, SwingBurn, FlameUp, FlameDown, BurnAway`. Round eight: `SleeperBreath, SleeperTwitch, SleeperStir`. **Round ten, the very last thirteen: `WeigherCount` to `IronLand`, and `FireTongue`.** **Round eleven, the very last three: `WeigherEye, NetTremble, NetStruck`.** `WeigherCount` (one iron) and `SwingBurn` are **not used any more** (`FireTongue` took its place; one clang is gone from the fight); ids and files stay, so no number moves. **`ColdRoots` was made again** and has its id already; it is the blow on shut roots ("RootsCold"). `FlameNear` has no id, it is a loop in `Music/`. **Made again in round six: `HitUnder`** (lighter, shorter). Everything before them keeps its place, so no number moves.

Gone since round one: `PegionTellLong`, `KiwiTellLong`. The plain `PegionTell` is 0.80 s now and `KiwiTell` 0.75 s. `ScavengerTell` .85 and `WeaverTell` .80 stay. They have to go in **together with** the new wind-ups: with today's 0.40 s the pigeon would strike in the middle of its own warning.

## `Assets/Editor/AudioBuilder.cs`: what must change
Today it gives .6 (4.4 dB less) to every warning, to `HitFleshLast` and to everything of the Weigher, lets only every second footstep through (a step comes every .18 s, the gap is .3), and bends warnings by 5 %, which makes them up to 40 ms too long or short.

**Lines 13-15**, the numbers in `gaps`. `Footstep`, `Jump`, `Land`, `Pickup`, `WallSlide` change, the others are new; `KingWarn`, `KingBeam`, `WardenFloor`, `Steam`, `MotherReed` stay as they are:
```csharp
<<GAPS>>
```
**Line 18**, `hands`: leave it. **Line 42**, the volume, becomes
```csharp
e.FindPropertyRelative("volume").floatValue = hands.Contains(takes.Key) || takes.Key.StartsWith("Hit") || takes.Key.StartsWith("Weigher") || takes.Key == "FireTongue" || takes.Key.StartsWith("Net") || takes.Key.Contains("Tell") ? 1f : takes.Key.StartsWith("Voice") ? 0.8f : 0.6f;
```
`Contains("Tell")` also lifts the old warnings (EnemyTell, BruteTell ...) by 4.4 dB. That is wanted: they were quieter than the blows that cover them. `HitTaken` is lifted too.

**Line 43**, the pitch, becomes
```csharp
e.FindPropertyRelative("pitchVariance").floatValue = Pitch(takes.Key);
```
and under `Files(...)`:
```csharp
    // A warning is as long as its wind-up, and pitch changes length. Scenes and single notes do not vary at all.
    private static readonly string[] exact = { "Tell", "KiwiRun", "WeigherSquat", "WeigherDraw", "WeigherShadow", "NetTremble" }, still = { "Bird", "Flame", "Hearth", "Frost", "GoalNote", "TuneNote", "WeigherEnd", "WeigherTurn", "WeigherCount", "WeigherEye", "WeigherOutwitted", "Arrive", "Rest", "Death", "BurstCharge", "GateShut" };
    private static float Pitch(string q) => exact.Any(q.Contains) ? 0.02f : still.Any(q.StartsWith) ? 0f : q.StartsWith("Voice") ? 0.03f : 0.05f;
```
New in round ten: `WeigherCount` and `WeigherOutwitted` in `still` (`WeigherCount` covers `WeigherCountTwo`; her sign is always the same note). `WeigherTurn` in `still` also covers `WeigherTurnQuick`. New in round three: `"KiwiRun"` in `exact`, three names in `still`, `KiwiRun`, `KiwiSkid` and `KiwiTurn` in `gaps`. The habits stay at .6.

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
- `ScavengerTug` at `Stuck` 240 (loudness .6), 500, 1200 and 1290 ms, `ScavengerStep` at 1150 (`Stuck` is 1.5 s now). They hang on the clock of `Stuck`, which runs on under `StuckHurt`; one that falls inside a `StuckHurt` is left out. The last two are 90 ms apart, so the gap of `ScavengerTug` is .05.
- `ScavengerFree` at `LiftOff` 0. Killed while stuck: no `ScavengerFree`.
- **`HitDouble` replaces, it does not lie over.** While a blow counts double it is the only blow sound: not HitDealt or HitBone, not `...Heavy` or `...Last`, and under it only what his tier adds (next section). So the right moment always sounds the same. `Attack` (the swing) and `ScavengerHurt` stay.
- **The double blow also kills:** `HitDouble` **instead of Kill**, in the same frame, and `ScavengerDeath` .04 s later as always: its falls lie on `StuckDead` 230 and 330 within 10 ms, and it was made shorter for that. Both together would be a heap, and Kill alone would hide that it was the right moment. `TakeDamage` has to say that the blow counted double before the sound is chosen.
- AudioBuilder: the volume line gives `HitDouble` 1 by itself (it begins with Hit); three numbers in `gaps`.

## The Weigher's whole fight, with her mind
On the film: `weigher_fight_sound.mp4` (0-6 s the old fight with old sounds; the strings, music and mixer from 6.0). Clips are تالا's (`Animation/HANDOFF.md`, last sections). Line numbers are those of today's `Weigher.cs`. NOT tried in Unity.

**The eye in her shadow (كريم, 05_minds b2; holds where it differs from the lines below).** A counted Fall, `WeigherCountTwo`, and the very next string is the Fall that answers it. `count1` is not played any more.
- `WeigherEye`: **one call, in the frame she leaves** (`leave` 0), only when the Fall is an answer. The file holds both moments: 0 to .30 a lid of wicker opens, **at .30 the clang**, with a short breath of the shadow sliding off in it. Do not start it at .30. No pitch variance, speed 1 in every part.
- In an answer `WeigherLeave` at loudness **.6**, or it covers the lid. Shadow, fall and landing as in the table.
- The three irons make one figure: 880, 1175 (question), 880 (answer: back to where it came from, dry and near). Same iron, same recording.
- Heard at 33 places of her music, with shadow, leave and his steps, all three parts: the clang 100 % of its first .25 s, 40 dB over everything else (worst 33), the same on a phone. The lid 45 % (worst 33): it helps the eye, it is no warning by itself. The shadow beside it 74, 86, 78 % by part: nothing lost.
- 97 % of it lies on one frequency, `WeigherCountTwo` 86, every other sound of hers 19 or less. Likeness from the clang on: to `WeigherCountTwo` .66, phone .73 (kin); to the nearest of the others .70 (`WeigherPeck`), phone .66 (`WeigherFree`).
- The eye shuts: no sound of its own, `WeigherOutwitted` as before.

**The net**
- `NetTremble`: from `leave` 0 to her landing, only if he is in the net. 1.29 s; speed **1, 1.15, 1.17** in parts 1, 2, 3. Has to be stoppable: fade .05 s at the landing, or .15 s when he jumps out. Under it her shadow is heard 61, 79, 70 % (alone 74, 86, 78), the trembling itself 54: it grows, its first third is meant to be missed.
- `NetStruck`: in the frame of the landing, when the pan strikes the net. With it `WeigherLand` at **.7**, or they are one heap. It climbs for .3 s: that is him going up. Who takes 12: `HitTaken` in the same frame. Who only dropped in: no `HitTaken`. 82 % heard, 17 dB over the rest. No ring: 3 %.

**Her sign: "I have understood you".** `WeigherCount` = one iron, 880 Hz. `WeigherCountTwo` = the same iron, stopped short, and a second a fourth higher, 1175 Hz.
- `WeigherCountTwo` at **60 ms of `count2`**, one call. (`WeigherCount` at 110 ms of `count1`: not used since round eleven.)
- **The two taps are .14 s apart in the sound, .054 in the picture. The picture stays as it is.** The first iron is in its frame, the second sounds .09 s after its picture, while the irons swing on (.77 s). At .054 the gap is only about as long as the one from his own blow to the first tap (67 ms, as at 20.03 in the film), so blow, iron and iron would run together; that is a judgement from numbers, not heard. With his blow 67 ms before, the level falls 8.9 dB between the two at .14, 6.8 at .054. To change it: `TAP` in `weigher.py`, then `python3 make.py WeigherCountTwo`.
- **Nothing else in the fight rings.** Share of a sound (.06 to .3 s) on one single frequency: Count 93 %, CountTwo 86 %, every other sound of hers 19 % or less. Likeness (1 = the same picture) to the nearest of all her sounds: .58 full (`WeigherStep`), .50 through a phone (`WeigherPeck`). One and two are like each other, .76: meant, it is the same iron. For it `WeigherIron, WeigherHopTell, IronOff, WeigherTurn, WeigherStuck, WeigherPart, WeigherLand, WeigherLeave, WeigherSweep` were made again with irons held by leather: they knock. **Do not use `Clang` in her fight.**
- No pitch variance, and never another ringing iron in her arena. No `WeigherHurt` from .25 s before to .3 s after it.
- `WeigherOutwitted`: **0 ms of `outwitted`** (her breath stops, at 70 ms, where the picture stands still, the irons knock dead). In the same frame: fade `WeigherLand` and `PanRise` out in .06 s, music -12 dB in .05 s, hold .4, back in .5. The quiet is the sign.

| Moment (line of Weigher.cs today) | Sound |
| --- | --- |
| squat, her own pan / `squat_near`, `_turn` (101) | `WeigherSquat`; short: `WeigherSquatShort`. Everything sinks |
| squat, the other pan / `squat_far`, `_turn` (101) | `WeigherSquatFar`; short: `WeigherSquatShortFar`. Rope and air climb. **New: the pan is fixed at this moment, so the ear knows it too** |
| `leave` 0 (110) and `hop` 0 (197, loudness .6) | `WeigherLeave`. Over at .36 now |
| out of sight: `leave` + .42 (after `Show(false)`, 118) | part 1 (.70 s): `WeigherShadow`. Parts 2, 3 (.53, .51): `WeigherShadowShort`, .52 s. Both end where `fall` begins |
| `fall` 0 (133) / `land` 0 (147) | `WeigherFall` / `WeigherLand`, and `PanRise` if he is thrown |
| `stuck` 0 (151) / each round of `stuck_long` | `WeigherStuck` (.55) / `WeigherStuckLong` (1.225: three tugs, then she gasps). Not in the .10 before `free_short`. Stop it when the count or `free` begins |
| `free` 0 (156) | `WeigherFree`. **Not with `free_short`**: the next warning comes .12 s later and would lie under it |
| `count2` 60 (instead of `free`) | `WeigherCountTwo` |
| `leave` 0, the Fall is an answer | `WeigherEye`, and `WeigherLeave` at .6 |
| `leave` 0 / landing, he is in the net | `NetTremble` / `NetStruck`, and `WeigherLand` at .7 |
| `draw` 0 / `draw_short`, `draw_turn` 0 (163) | `WeigherDraw` / `WeigherDrawShort` |
| `scoop` 0 (168) | `WeigherSweep`, over at .32 with the skid of the straw in it: nothing for `brake` |
| `spent` 0 / 700 | `WeigherSpent` (two heavy breaths: NOW) / `WeigherGather` (it closes) |
| `peck_draw` 0 / each `peck`, `peck_b` 0 (221, 226) | `WeigherPeckTell` / `WeigherPeck`. Nothing at `peck_next`, `peck_turn`: the beat of the pecks is the warning |
| `hop_tell` 0 (187) / `hop_land` 0 (210) | `WeigherHopTell` / `WeigherHopLand` |
| `turn` 0 | `WeigherTurnQuick`. Not when a warning begins in the same frame |
| `step`, `step_b` 240 | `WeigherStep`, only if the clip gets that far |
| she loses life | `WeigherHurt`, at most every .6 s, **never while a warning runs**, nor in `free`, `count1`, `count2` |
| `cry` 0 | `WeigherPart` (her cry at .23, stamps at .70 and .94 are in it). Instead of Break and cry of RegionBoss |
| `back_turn` 0 / 360 | `WeigherTurn` / `PanRise` at .6. Her words: `VoiceWeigher`, a syllable every .2 s |
| `StruckBy` (245) | `WeigherIron` |
| `dead` 600, 1200, 1800, 2400 (262) / each + 450 | `IronOff`, speed 1, 1.04, 1.08, 1.12 / `IronLand`, each a little lighter (1, .94, .88, .82). Music stops with the first one |
| `light` (265) | `WeigherEnd`. She does not fall, nothing more |

**Later parts are faster.** `SoundManager.Play(id, speed = 1f)`, which multiplies `s.pitch`. Warnings with `seconds of the sound / wind-up`: 1.11 in part 2, 1.22 in part 3 for `WeigherSquat`, `...Far`, `WeigherDraw`. The short ones, the pecks and the shadow stay at 1.
**The mixer while she fights:** his blows 8 dB down under her warnings, and for .3 s from the start of her sign.
**Heard in the film** (share of a wind-up in which the warning stands 3 dB over everything else in at least 3 of 24 bands; mean, worst): her sign 100, 100; `WeigherSquatFar` 86, 82; `WeigherSquat` 80, **55** (he cuts in the very frame it begins, 45.48); `WeigherDraw` 91, 82; `WeigherDrawShort` 97, 83; `WeigherPeckTell` 86, 78; `WeigherShadow` 90, 87; `WeigherShadowShort` 85, 75; `WeigherSquatShort` 75, 67; `WeigherHopTell` 100.

## Less life, harder blows: what plays in each tier
One blow is **one blow sound and at most one under it, in the same frame**. Nothing else is added, whatever else is true.

| | whole (over 66 %) | cracked | burning (33 % and less) |
| --- | --- | --- | --- |
| his swing | the weapon's own (`Attack`, `Swing...`) | the same | the same **+ `FireTongue`** |
| normal blow | `HitDealt` (or bone, wood, stone): **.89** | + `HitUnder`: **1.32** | + `HitBurn`: **1.38** |
| last of a chain, dive, draw cut | `HitFleshHeavy` (or `...Heavy`): **.89** | + `HitUnder`: **1.37** | `HitFleshLast` (or `...Last`) + `HitBurn`: **1.67** |
| double blow | `HitDouble`: **.89** | + `HitUnder`: **1.63** | + `HitBurn`: **1.65** |
| it kills | `Kill`: **.89** | + `HitUnder`: **1.51** | + `HitBurn`: **1.50** |
| a double blow kills | `HitDouble`, no Kill | as double | as double |

So: cracked always adds `HitUnder`, burning always adds `HitBurn`. The numbers are summed peaks without the mixer, without the swing; with it up to 2.0. The head room and the compressor are needed for this.

**Each step is heard as harder.** A-weighted level of the first 150 ms in dB, swing in it, mean of 12 takes; in brackets without everything under 250 Hz (a small speaker); then weight under 120 Hz:
| | whole | cracked | burning |
| --- | --- | --- | --- |
| normal | -14.9 (-15.4) / -16.8 | -13.5 (-13.9) / -15.6 | -10.7 (-10.9) / -13.2 |
| last | -14.4 (-14.9) / -12.3 | -13.0 (-13.4) / -12.2 | -10.1 (-10.4) / -9.9 |
| double | -12.1 (-12.4) / -12.9 | -11.3 (-11.5) / -11.8 | -9.3 (-9.5) / -11.4 |
| kill | -14.7 (-15.2) / -13.9 | -13.2 (-13.6) / -13.2 | -10.6 (-10.9) / -11.8 |

Smallest steps: the double (about 1 dB each) and the weight of a cracked last blow (.1 dB). A double stays a double in every tier: nearest neighbour right in 36 of 36, also through a phone. Three blows .38 s apart get at most 1.9 dB louder.

**The fire on him**
- `FlameUp` (`flame_up` 0) and `FlameDown` (`flame_sink` 0; it is full at .17 and knocks at .2, when `flame_fill` is full). A blow on him, or a gift of life to the bird, takes him **down a tier**: `FlameUp`. First picture of the bigger flame, also in the frame of `HitTaken` (it is 8 dB quieter in the game and still 4 dB over it in its own range). `FlameDown`: healing takes him **up** a tier. Never both, never at loading or respawn. If a blow skips a tier, once.
- `BurnAway`: made for **نور's cinders** (the effect in the game; تالا's `BurnPattern` is dropped). One call in the frame of the burning killing blow, besides `Kill` and the death sound: 0 to .12 s the body goes black (dry ticks), then the fire eats through it, fullest at about .3, over at .6, then loose cinders to 1.2 s. **Not for bosses**, and only when the killing blow was a burning one.
- `track`: no sound of its own, `FlameNear` is there. Burning dash: `FlareDash`, as now.
- `Music/FlameNear.mp3`, loop **48 s**, file 52, for `MusicDirector` like the ember layer, but **as an effect** (SfxGroup), and in every scene and every fight:
  - `Swap(ref flame, "FlameNear", 48f, 0f, 1f, true)` once in `Arrived`; in `Update` `flame.FadeTo(low ? (DialogueManager.IsDialogueActive ? .7f : 1f) : 0f, low ? .6f : .5f, false)`. Level is squared there: .7 is 6 dB less. Start it in the frame of `FlameUp`, end it with `FlameDown`, dead = 0.
  - No beat in it: its level wanders 1.5 dB, the strongest return is .31 (a beat is over .5). It is 2 dB over the air and 4 over Ashfall in its own range (150-900 Hz), 6 dB **under** the Weigher's music: in her fight it is more felt than heard. I left it so, her warnings need the room.

**`FireTongue`, the tongue of fire (كريم).** A burning blow throws fire 4 units on: one call, same frame as `Attack` and the blow, **instead of `SwingBurn`**, also when the blow hits nothing. Only the burning tier. It is torn off the blade and flies away: its middle sinks from 770 to 440 Hz and it falls 21 dB in .2 s. It leaves `Attack` in place. Every .33 s it has fallen 22 dB before the next. Play it at the hero; if the tongue has an object of its own, still at the hero, the way out is in the sound.
**Against the dry blow after healing:** swing + tongue is 4.7 dB over the plain swing (A-weighted, .15 s; phone 4.7; first .03 s 10.6). With the blow on flesh in it 4.5 dB over the dry blow (phone 4.7, .03 to .2 s 4.8, weight under 120 Hz 3.1). `fire_tongue.mp3`: three burning, three dry. The mixer is needed: a burning last blow sums to 2.7 before it.

On the film (still the old one, with `SwingBurn`): `tiers_sound.mp4`, 0 to 15.27 s. Three heroes fight at once until 6.47: only air and music there. Then one hero falls through the tiers and heals, with everything, `FlameNear` and `Ember` too. Her blows land in the first frame of the swing, so swing and blow start together. The peak is over full scale before the mixer. `FlameDown` at both healing steps, 13.22 and 13.92 s, 14 dB or more over everything else in its range. The film still shows تالا's old cinders. The sound of healing itself (`Heal`) is left out, so that `FlameDown` can be judged.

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
- **`stir`** begins in the frame of the first blow: `SleeperStir` at 0, in its own voice, the next blows neither cut nor restart it. The breath fades in .08 s.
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
3. **The Weigher:** everything in "The Weigher's whole fight".
4. **Sounds that must be stoppable:** `BurstCharge`, `WeigherShadow`, `WeigherStuck`, `WeigherStuckLong`, `WeigherLand`, `PanRise`, `NetTremble`. `Play` returns nothing today.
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
<<TABLE>>

## Not made
The bells of the Bell Line and the one that answers (step 7). Full Weight: the rope that tears, the shadow over the whole pan (step 8). LampFeed, LampOut, Shot, RailRide, Ability, Paper, WeaponPull, VoiceKing, VoiceMirror, EnemyTell/Lunge/Dive and every other boss keep the old sounds.

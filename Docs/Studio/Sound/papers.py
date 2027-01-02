"""Writes SOURCES.md from used.json, and the table in HANDOFF.md from the files themselves."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, bank; from compare import *; H = os.path.dirname(os.path.abspath(__file__))
u = json.load(open(H + '/used.json')); by = {}
for q, fs in u.items():
    for f in fs: by.setdefault(f, set()).add(q)
L = ['# Where every sound comes from', '', 'Written by `papers.py` from what the scripts really opened (`used.json`). Nothing else from outside is in these files; everything not listed is made by our own code (weight under 120 Hz, fire, the folds of a throat, moving air, the room).', '',
 '| Library | Repository | Licence, as read in the repository |', '| --- | --- | --- |', '| VCSL, Versilian Community Sample Library | https://github.com/sgossner/vcsl | `LICENSE`: Creative Commons CC0 1.0 Universal. `README.md`: "This collection is under a Creative Commons 0 license ... no royalties, no credit, no special terms." |',
 '| VSCO 2 Community Edition | https://github.com/sgossner/vsco-2-ce | `LICENSE`: CC0 1.0 Universal. |', '', '**To know:** the older `Readme.txt` of VSCO 2 CE (2016) allows "ANY purpose" and *asks* for credit to Versilian Studios / Sam Gossner and/or Ivy Audio / Simon Dalzell, and asks that the samples are not sold by themselves. CC0 does not oblige us. I suggest one line in the credits all the same: "Orchestral and percussion recordings: Versilian Studios (Sam Gossner), Ivy Audio (Simon Dalzell), CC0". We sell a game, not the samples.', '', f'{len(by)} recordings.', '']
for lib, root in (('VCSL', '/home/user/sgossner/vcsl/'), ('VSCO 2 CE', '/home/user/sgossner/vsco-2-ce/')):
    L += [f'## {lib} (CC0)', '', '| File | Used in |', '| --- | --- |'] + [f'| `{f[len(root):]}` | {", ".join(sorted(by[f]))} |' for f in sorted(by) if f.startswith(root)] + ['']
open(H + '/SOURCES.md', 'w').write('\n'.join(L))
# id: when. Volume, pitch variance and gap come from bank.py
T = '''Footstep|PlayerMovement.TickFootsteps, ash (as now)
FootstepStone*|same place, when the ground under him is stone
FootstepWood*|same place, when it is planks (the town)
Jump|as now
DoubleJump|as now
Land|as now, a fall slower than about 18 units/s (my guess, tune it)
LandHard*|instead of Land when he falls faster
WallSlide|as now, asked every frame
Dash|as now
RunStop*|he was running and lets go of the stick, or turns round at speed
ClothTurn*|his facing changes on the ground
Attack|ember blade (as now)
SwingFist|as now
SwingSpear|as now
SwingKatana|as now
HitDealt|light blow on flesh (as now)
HitFleshHeavy*|third blow of a chain, dive, draw cut
HitFleshLast*|burning: the LAST blow of a chain, dive, draw cut, with HitBurn
HitBone*|bone, shell, armour: the carrion bird, IArmoured
HitBoneHeavy*|same, heavy
HitBoneLast*|same, burning, last blow of a chain
HitWood*|crates, boards, pots of wood, KitePeg, TetherPeg, LiftKnot
HitWoodHeavy*|same, heavy, or when it breaks
HitWoodLast*|same, burning, last blow of a chain
HitStone*|BreakableWall, GaleStone, bells of stone
HitStoneHeavy*|same, heavy, or when it breaks
HitStoneLast*|same, burning, last blow of a chain
Clang|iron, a parry, IronWeight (as now)
ClangWall*|his swing meets solid ground or a wall and nothing living
HitTaken|as now
Kill|as now
Death|as now
Heal|as now
ScavengerStep*|each foot on the ground (frame of the walk)
ScavengerAlert*|first frame of Chase
ScavengerTell*|instead of EnemyTell. Made for a wind-up of 0.85 s
ScavengerAttack*|instead of EnemyLunge
ScavengerHurt*|EnemyHealth.TakeDamage, not dead
ScavengerDeath*|when it dies, 0.04 s after Kill (or HitDouble). Fits `Dead` and `StuckDead`
PegionWing*|each down-beat of the wings
PegionAlert*|first frame of Chase
PegionTell*|instead of EnemyTell, wind-up 0.80 s
PegionAttack*|instead of EnemyDive
PegionHurt*|as above
PegionDeath*|as above
KiwiStep*|`Kiwi/Walk` at 0 and .50 s, `Chase` at 0 and .30 (walk_0, walk_3)
KiwiAlert*|`Kiwi/Notice`, first frame
KiwiTell*|instead of EnemyTell, wind-up 0.75 s
KiwiAttack*|first frame of the run, instead of EnemyLunge
KiwiHurt*|`Kiwi/Hurt`, first frame
KiwiDeath*|`Kiwi/Dead`, first frame: the body is down at .29
WeaverSway*|now and then while she hangs (every 4-9 s, not regular)
WeaverAlert*|when he first comes into her 2.6 + 2 units, before she may strike
WeaverTell*|WeaverAI.Stitch instead of BirdScream (a boss's cry, longer than her wind-up). 0.80 s
WeaverAttack*|WeaverAI.Stitch instead of EnemyDive
WeaverStick*|new call: when `y` has reached `stop`, before clips.Play("stuck")
WeaverHurt*|as above
WeaverDeath*|as above
VoiceSoft|the traveller (as now)
VoiceDealer|the dealer
VoiceBird|the Secretary
VoiceSmith|the old smith
VoiceOld|no conversation asset in my copy uses it
TextOpen*|DialogueManager.StartDialogue, after SetActive(true)
TextNext*|DialogueManager.HandleAdvance, a new sentence
TextClose*|DialogueManager.EndDialogue
HitUnder*|cracked: under ANY blow of his, in the same frame (table "Less life, harder blows")
WeigherTurn*|`back_turn` 0, 1.5 s after "Next."
WeigherSquat*|WARNING. `squat_near`, `_turn`: up and down on her own pan. 0.50 s
WeigherSquatShort*|WARNING. `squat_short_near`, `_turn`. 0.25 s
WeigherLeave*|she leaves a pan (Drop and Hop), instead of MatriarchGust
WeigherShadow*|WARNING. part 1, `leave` + .42, out of sight .70 s
WeigherFall*|Drop(), clips.Play("fall"), instead of MatriarchDive. 0.17 s
WeigherLand*|Drop(), scales.Slam, instead of BossSlam
WeigherStuck*|`stuck` 0, .55 s, three tugs
WeigherFree*|`free` 0, not `free_short`
WeigherDraw*|WARNING. Scoop(), first of a string, instead of EnemyTell. 0.50 s
WeigherDrawShort*|WARNING. Scoop(), every later one. 0.26 s
WeigherSweep*|Scoop(), clips.Play("scoop"), instead of MatriarchDive
WeigherPeckTell*|WARNING. Pecks(), i == 0, instead of EnemyTell. 0.38 s
WeigherPeck*|Pecks(), each, instead of MatriarchDive
WeigherHopTell*|WARNING. Hop(), instead of BruteTell. 0.40 s
WeigherHopLand*|Hop(), end, instead of BossSlam
WeigherHurt*|she loses life (not more than every 0.6 s, or she never stops)
WeigherIron*|StruckBy(), instead of Clang
WeigherPart*|a part begins, instead of RegionBoss's Break (line 198) and cry (line 267) for her
IronOff*|Ending(), each iron, instead of Clang
WeigherEnd*|Ending(), clips.Play("light")
PanCreak*|Scales, when `at` changes direction and nothing else happens; always in part 3 (Sway)
PanRise*|Scales.Slam, he is on the pan that goes up
VoiceWeigher*|her three lines over her head, one syllable every 0.2 s
ColdRoots*|his blow on shut roots, INSTEAD of HitDealt and all that goes with it
BirdGive*|0.0 s of the scene. Music steps back 9 dB from here to 2.2
BirdFeathers*|0.6 s. From 1.4 to 2.2 play NOTHING
FlameCatch*|2.2 s, his flame jumps
BirdSparks*|3.0 s
RootsBurn*|the blow that burns them, instead of Break (VineGate)
TuneNote*|when the words "Less life. Harder blows." appear
FlameFall*|the opening: the flame is seen. Made for a fall of 1.5 s, then a second of nothing
WindowLight*|a window or a town lamp goes on
HabitAsh*|`OldBird/habit` 2900 and 11280 ms
HabitStone*|`Boy/habit` 1880 and 11420 ms; 5820 at half loudness
HabitLoaf*|`Baker/habit` 2660 ms
HabitRope*|`RopeMan/habit` 2960 ms; 7290 at half loudness
HabitWring*|`Washer/habit` 900 and 1660 ms
Interact|as now
Pickup|as now
UIClick|as now
UIBack|as now
Buy|as now
Ignite|as now
Rest|as now
Arrive|as now
GateShut|as now (the floor is hit at 0.85 s)
Break|as now
DrawCut|as now
Lance|as now
BurstCharge|as now, 1.0 s, as `burstChargeTime`. If he lets go early it has to be stopped
Burst|as now
DiveFall|as now
DiveLand|as now
FlareDash|as now
HabitWarm*|Old Bird by the fire, `OldBird/warm_habit` 4600 ms
BoyHop*|Boy without stones, `tall_habit` and `coat_habit`, 2890 and 4250 ms
HabitWater*|Washer, `Washer/habit` 9470 ms
HearthCatch*|`OldBird/thaw` 0 ms, instead of LampFeed (CheckPoint.Interact) and of Ignite
FrostRun*|`OldBird/thaw` 170 ms, 0.72 s, until she looks up at 890
GoalNote*|`OldBird/thaw` 890 ms, first picture in which she looks at the far light. It steps back by itself after 1.2 s, she may speak over it. Later wherever he is shown that light, nowhere else
KiwiRun*|first frame of the run, with KiwiAttack. 0.66 s, seven feet; stop it if the run is cut short
KiwiSkid*|`Kiwi/Skid`, first frame (the speed becomes 0)
KiwiPeck*|`Kiwi/Peck` at 0, .34 and 1.10 s, `Kiwi/Skid` at .72 s: every `peck_0`, the bill is on the floor in it
KiwiTurn*|`Kiwi/Turn`, first frame (flipX)
ScavengerStuck*|its bill misses and goes into the floor: `Scavenger/Stuck` 0 ms, never with `Free`
ScavengerTug*|`Scavenger/Stuck` 240 (loudness .6), 500, 1200, 1290 ms; not while `StuckHurt` runs
ScavengerFree*|`Scavenger/LiftOff` 0 ms. Not with the clip `Free`: there it was never stuck
HitDouble*|a blow that counts double, INSTEAD of HitDealt, HitBone, ...Heavy, ...Last, and Kill. HitUnder or HitBurn under it by tier
HitBurn*|burning: under HitDealt, Kill, HitDouble (and HitBone, HitWood, HitStone, ...Last), same frame
SwingBurn*|NOT USED since round ten: FireTongue. Keep the id
FlameUp*|he falls a tier: first picture of the bigger flame
FlameDown*|healing lifts him a tier: first picture of the smaller flame
BurnAway*|a burning blow kills (not a boss): same frame, 1.2 s with the loose cinders
SleeperBreath*|own looping source on the clock of `SleepingBird/sleep` and `listen`, he within 14 units. Volume by distance
SleeperTwitch*|`SleepingBird/twitch` 0 and `stir_again` 0
SleeperStir*|`SleepingBird/stir` 0, in the frame of the first blow on shut roots. Once
WeigherCount*|NOT USED since round eleven: one clang is gone. Keep the id
WeigherCountTwo*|HER SIGN. `count2` 60 ms: two, both taps in one file
WeigherOutwitted*|`outwitted` 0. Land, PanRise and music step back with it
WeigherSquatFar*|WARNING. `squat_far`, `squat_far_turn`: she jumps to the other pan. 0.50 s
WeigherSquatShortFar*|WARNING. `squat_short_far`, `_turn`. 0.25 s
WeigherShadowShort*|WARNING. parts 2 and 3, out of sight .53 and .51 s
WeigherStep*|`step`, `step_b` 240 ms
WeigherTurnQuick*|`turn` 0, not with a warning in the same frame
WeigherSpent*|`spent` 0
WeigherGather*|`spent` 700 ms
WeigherStuckLong*|each round of `stuck_long`, 0
IronLand*|`dead`: 450 ms after each iron thrown
FireTongue*|burning: with the swing, same frame, instead of SwingBurn
WeigherEye*|an answer: `leave` 0, the clang is at .30 in the file
NetTremble*|he is in the net: `leave` 0 to the landing. Stoppable, speed 1, 1.15, 1.17
NetStruck*|the pan strikes the net: frame of the landing, WeigherLand at .7'''
g = groups([H + '/Effects']); rows = ['| id (* = new) | files | seconds | fire it | volume | pitch variance | min interval |', '| --- | --- | --- | --- | --- | --- | --- |']; seen = set()
for r in T.split('\n'): q, w = r.split('|'); b = q.rstrip('*'); seen.add(b); rows.append(f'| {q} | {b}_1..{len(g[b])} | {np.mean([len(read(f)) for f in g[b]]) / SR:.2f} | {w} | {bank.volume(b)} | {bank.variance(b)} | {bank.gap(b)} |')
assert seen == set(g), seen ^ set(g)
new = [r.split('|')[0][:-1] for r in T.split('\n') if r.split('|')[0].endswith('*')]
stay = {'KingWarn': .12, 'KingBeam': .08, 'WardenFloor': .6, 'Steam': .2, 'MotherReed': .08}; it = [f'{{ "{q}", {float(x):g}f }}' for q, x in {**bank.GAPS, **stay}.items()]; GP = 'private static readonly Dictionary<string, float> gaps = new() {\n' + '\n'.join('    ' + ', '.join(it[i:i + 6]) + ',' for i in range(0, len(it), 6)) + '\n};'
open(H + '/HANDOFF.md', 'w').write(open(H + '/handoff_head.md').read().replace('<<TABLE>>', '\n'.join(rows)).replace('<<NEW>>', ', '.join(new)).replace('<<N>>', str(len(new))).replace('<<GAPS>>', GP).replace('<<F>>', str(sum(map(len, g.values())))))

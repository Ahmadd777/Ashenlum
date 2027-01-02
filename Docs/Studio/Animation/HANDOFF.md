# Hero, new movement: for the programmer (from Tala)

`preview.py`, class `New`, is a working version of everything below; where this text and that class differ, the class is what was filmed.
NOT tried in Unity. `preview.py` has run these rules with sword, fists, spear and katana, also wall, glide, hurt, kneel, up, down, dead (`hero_moves.mp4`, a third of the speed). Never run there: `idle_look`, `dust_step`, `dash_air` (dash in the air), `-drawn` katana blows.
 Made by `python3 hero_flow.py` (35 s). Drawing in `rig.py`, checks in `check.py`, passes in `ITERATIONS.md`.

## Files, all in `hero/`
| File | What |
| --- | --- |
| `Hero.png/.json`, `HeroHot.png/.json` | 1120 pictures each, sheet 2048 wide (import size must be 2048 or more). Same json as `small_hero.py`. Foot point and UP = 19 unchanged |
| `HeroDust.png/.json` | 8 puffs, 512 wide. Foot point as the hero's |
| `Times.txt` | lines for all three sheets. They **replace** every line of `Hero` and `HeroHot`; add those of `HeroDust` |
| `layers.json` | hip offset for each leg picture, and the numbers used below |

Gone: `jump` (now `takeoff`, `air`, `fall`, `land_soft`, `land_hard`). Changed meaning: `strike`, `strike2`, `up`, `down` have **no legs** and begin with the blow: `HitFrame = 0`.
`dead`, `hurt`, `kneel`, `wall`, `glide`, `idle`, `dash` keep their names. Whoever else asks for the move `jump` must be changed too.

## Two renderers
- `legs`: new SpriteRenderer, child of the body, one sorting step **under** it, same material, colour, flipX. On only while a blow is shown.
- `body`: as today. While a blow is shown it holds the upper body **with the arc** and is moved by the hip offset of the leg picture shown: `localPosition = (dx * sign, -dy) / 16`, sign = -1 with flipX. `dy` in the json points down. Otherwise offset zero.
  `body` is the SpriteRenderer of the player himself: do not move his transform. Put the picture on a child, or draw the upper body with the child and the legs with the body.
- `SetDown()` (feet on a roof) has to copy both renderers.
- While the arc lives (140 ms) the offset is at most 1 dot up or down and 0 sideways, so the hit boxes stay as they are. `BlowTime` stays 0.14.

## Which move, first line that fits wins
1. HP <= 0: `dead`.
2. HP fell: `hurt` to its end. Ends any blow.
3. Dash: `dash_in` once (22 ms), then `dash` in a loop while the state lasts. Ends any blow.
4. A blow is running: upper = blow, legs = table below.
5. Burst: `kneel`. WallSlide: `wall`, loop.
6. Gliding: `glide_open` once, then `glide` in a loop.
7. Air, then ground, as below.

Base move (5-7) is **always** kept up to date, also under a blow: the legs need it, and when the blow ends the right picture is there at once.

### In the air (not grounded)
| When | Picture |
| --- | --- |
| just jumped (also in the air, second jump) | `takeoff` 0, 1 (55 ms), left at once when vy < 20 |
| just jumped off a wall | `wall_jump` 0-2 (90 ms) |
| dash just ended | `dash_air` 0-2 (75 ms) |
| vy <= -19.5 | `fall`, loop |
| else | `air` i = first i with vy > limit[i]; limits: 27, 20, 13.5, 8, 3.5, -0.5, -5, -10, -15.5, -99 |
Turning in the air: only flipX, no picture. Walking off an edge goes straight to `air`.

### On the ground
`want` = a direction is held. `v` = speed along x. 5 dots (0.3125 units) of ground = one picture.
| When | Do |
| --- | --- |
| landed, want, moving the way he looks faster than 4 | `run` from picture 0 |
| landed after more than 0.5 s at full fall speed (vy <= -19.5), so never after an ordinary jump on level ground | `land_hard` |
| landed otherwise | `land_soft` |
| dash just ended | want: `dash_run` 0-2, then `run` from 15. No want: `run_stop` |
| facing changed, **last frame's** v against the new facing by more than 4 | `turn`. Ask last frame: one physics step eats most of the speed |
| facing changed, standing | `turn_stand` (56 ms), then `run_start` |
| want, base is anything that does not run | `run_start` |
| no want, base runs (`run`, `run_start`, `turn`, `dash_run`) | `run_stop` from 0 |
| nothing | `idle`, loop. Every 5-9 s, at the end of a round, once `idle_look` |

Cloak catching up: `run_start` 0-3 and `turn` 0-3 go by time. Their remaining pictures (4-7 and 4-8) already run: go on **by distance**, one each 5 dots.
After `run_start` the run goes on at picture **2**, after `turn` at **4**. So no step is broken.
`run`: `way += |v| * dt * 16 / 5; picture = (int)way % 16`. `Stride` = 80 / 16 = 5 units (was 88 / 16). A step is 2.5 units; `stepDistance` is 2.2 now.

All these pictures only show what he does; none of them may hold back a key. `run_start`, `run_stop`, `turn`, `land_*` are left in the very frame another line fits: jump, dash, blow and new direction are never waited for.

## Blows
- Chain: `strike`, `strike2`, `strike3`, then again; a pause of more than 0.7 s starts over. Third blow: **only the look** of a heavy one, same reach. Whether it hits harder is for Ahmad.
- Name: `_run` is added when he moves (|v| >= 3) or is in the air: `strike_run`, `strike2_run`, `strike3_run`, `up_run`. `down` has one version. Then `-weapon`, then `-drawn`. Order: `strike2_run-moonless-katana-drawn`. Missing: take the name without the weapon.
- Chosen at the press, kept to the end. Pictures 0-3 (140 ms) carry the arc, then held, then back.

Legs under it, asked anew every frame:
| State | Leg picture |
| --- | --- |
| not grounded | `legs_air` i, the same i as `air` (takeoff: 0, fall: 9) |
| standing blow, no want, v < 3 | `legs_lunge` / `legs_lunge3` (third), same number as the blow's picture, last one held |
| base `run` | `legs_run`, same picture as the run |
| base `run_start`, `run_stop`, `land_soft` | `legs_` + that, same number (stay on the last) |
| base `turn`: 0-3 / 4-8 | `legs_lunge` 1 / `legs_run` (15 + n - 4) % 16 |
| base `dash_run` | `legs_run` 15 |
| else | `legs_idle` 0 |
Keep `way` counting during the blow: the legs are the run itself.

Cancel:
- a new blow replaces the old one at any picture, from picture 0;
- dash, hurt, dead, kneel, wall: at once;
- standing blow and `want`: from picture 4 on (140 ms) drop it, the run start shows. Before that the legs already run under it;
- blow on the run or in the air: play to the end, its last three pictures bring the blade back to where the run has it;
- jump during a blow: the blow goes on, only the legs change.

## Dust
`HeroDust`, played once where he stood (not a child of him), flipX as he had, in front of the floor, behind him.
| Puff | When |
| --- | --- |
| `dust_start`, `dust_stop`, `dust_turn`, `dust_dash` (on the ground) | first picture of that move |
| `dust_takeoff` | jump from the ground |
| `dust_land`, `dust_land_hard` | landed; hard as above and no want |
| `dust_step` | if wanted: every 8th run picture (0 and 8), above 110 % speed |
Colours: 3c3850 585168 7f7688 a89fa8. They are greys of the first region; other regions may want others.

## Times
| Move | ms |
| --- | --- |
| idle 12 | 90 each |
| run 16 | by distance, 23 each at 13.8 |
| run_start 8 / turn 9 | 4 x 25 + 4 x 23 / 4 x 20 + 5 x 23 |
| run_stop 8 | 25 30 30 35 35 40 45 50 |
| takeoff 2 / land_soft 6 / land_hard 10 | 55 / 170 / 335 |
| hurt 9 | 35, then 8 x 40 |
| dash_in, dash, dash_run, dash_air | 22, 3 x 24 loop, 3 x 22, 3 x 25 |
| strike, strike2, up, down 10 | 35 35 35 35 45 50 35 35 35 40 |
| strike3 11 | 35 35 35 35 60 60 70 50 45 45 50 |

The weapon decides its cooldown, so fast weapons cut the blow early; picture 0 and 1 are therefore the strongest.

Round two: `idle`, `dash` and the first picture of `dash_run` are the hand-drawn ones of `small_hero.py`; `run_stop`, `land_soft`, `land_hard`, `hurt` end in exactly `idle_0`. Every standing blow ends with the blade in front.

# Enemies: Scavenger, Pegion, Weaver
Everything in `foes/`. Made by `foes/foes_flow.py` (10 s), checked by `foes/check_foes.py`, filmed by `foes/preview_foes.py`. NOT tried in Unity. Kiwi: own section below.

- `foes/<Name>/<Name>.png` -> `Assets/Sprites/Pixel/Foes/`, `.json` -> `Tools/art/pixel/sheets/foes/`. Cell, foot point and all older pictures are the same dots in the same places (Scavenger and Pegion: Dima's, so her cells); new pictures follow. Run Dima's `scavenger.py` / `pegion.py` or `town_foes.py` and the new ones are gone.
- `foes/Clips_foes.json`: entries for `sheets/foes/Clips.json`, hundredths of a second. Walk, Chase, Prepare, Bite, Fly, Attack **replace** those with the same clip name (also those of `Clips_walk.json`).
- New clips: `PixelFoes.Write` only fills .anim files that exist. Create them empty first and give them states: `Scavenger/Feed, Notice, Turn, Hurt, Dead, Stuck, LiftOff, Free, StuckHurt, StuckDead`, `Pegion/PullUp, Struck, Tumble, Dead`. Until then leave those entries out, or `Build()` stops with a null.

| Enemy | Warning | Code has to say |
| --- | --- | --- |
| Scavenger | .85 | `attackWindup .85`. Bite: see the next section |
| Pegion | .80 | `windupTime .8` (0.4 in the script's default) |
| Weaver | .80 | nothing, `tellTime` is .8 |

Accent in the warning: Scavenger draws in at .66 and throws wings and beak open at .71, glint .74. Pegion .64 / .69 / .72. Weaver .60 / .65.

**When to play the new clips**
- `Feed`: loop, while it has seen nobody and stands (E1). `Notice` once when it first sees him; hold the walk for .5 s. `Turn`: when facing changes, in the frame of flipX; its pictures are drawn in the NEW direction. It may walk on after .3 s; do not delay a warning for it.
- `Hurt`: on a hit that does not interrupt an attack. During Prepare and Bite keep the attack's pictures (only flash), or the warning lies.
- `Dead`: once, last picture stays.
- `PullUp`: when `DoDive` ends, then Fly. `Struck` then `Tumble` (loop) while it falls dead, `Dead` when it touches: lowest dot is 7 dots (0.44 units) under its middle.

**Weaver colours:** soot with an ochre edge (ديما), no purple. `foes/Weaver/Weaver.png` is the sheet for the game; the table is `foes/src/weaver_colours.json`. Only colours changed.

**Weaver** plays through `SpriteClips`, whose slots are all equally long: `foes/Clips_weaver.json` has the frame list (a picture that stays stands in it twice), frame time and loop for `hang, tell, dive, stuck, climb`, and the new `mend` and `hurt`. `mend`: the thread in her beak is in the picture; play it while nobody is within 15. `hurt` is .18 s; only while she hangs or is stuck.

Distances walked: one round of Walk and of Chase is 24 dots = 1.5 units as before (1.5 u/s and 2.6 u/s). Other speed: end = 150 / speed.

## Scavenger: the bite that hits and the bite that sticks. Programmer: آدم. Sound: باسل
Same sheet, 25 pictures more at the end; `Clips_foes.json` has the clips. Film: `scavenger_stuck.mp4` (`foes/preview_stuck.py`). NOT tried in Unity. `Scavenger/Bite` is now only the strike; the old one of 1.17 is gone.

| Clip | s | When |
| --- | --- | --- |
| `Bite` | .28 | after `Prepare`. The beak is down from .03 |
| `Free` | .24 | it HIT: start it in the very frame of the hit, do not wait for .28. Then stand or walk. Next warning .6 s after the hit |
| `Stuck` | 1.17 | at .28 without a hit. Every blow counts double. It must not turn or be pushed: the beak is fixed to one dot of the floor, 42.5 dots = 2.66 units ahead of its middle |
| `StuckHurt` | .20 | a blow in `Stuck`. Start it from 0 at every blow. The clock of `Stuck` runs on underneath; afterwards `Stuck` goes on at that time: `Play("Stuck", 0, t / 1.17f)` |
| `LiftOff` | .30 | at 1.17, also when a `StuckHurt` is still running. Then it walks on |
| `StuckDead` | .79 | killed in `Stuck` or `StuckHurt`, instead of `Dead`. Last picture stays (the same `dead_0`) |

- Not `Hurt` or `Dead` while it is stuck: both pull the beak out. Push it by 0 there.
- Two rows of the cell lie under the sole line: the split in the floor. Draw it in front of the ground, or the split is hidden.
- Hit shape: in `stuck_*`, `jolt_*`, `pluck_0` slabs and crumbs round the beak are in the picture (from column 59 of the cell). If flesh.py takes them in, no harm for blows on it, but the body must not hurt by them.

**Times for باسل**, ms from the start of the clip
| Clip | ms | What |
| --- | --- | --- |
| Bite | 30 | beak down |
| Stuck | 0 | the beak goes INTO the floor, crumbs fly |
| Stuck | 240 | first tug, small |
| Stuck | 500 | second tug, wings beat (550) |
| Stuck | 820 | a foot is stamped down in front |
| Stuck | 870, 960 | third tug, two pulls with the wings |
| Stuck | 1060 | the floor begins to give |
| LiftOff | 0 | it is out |
| StuckHurt | 0 | blow on a stuck one: should sound different from a plain blow |
| StuckDead | 0, 230, 330 | struck, body down, neck down |
In the film: a starts at 0.00, b 4.50, c (nobody strikes) 7.80; then at 1/4 speed a 11.40, b 29.40, c 42.60. In a and c: bite 1.45, Stuck 1.73, LiftOff 2.90; blows in a 2.02, 2.38, 2.74. In b: bite 1.45, hit and Free 1.53.

**Changed after the first delivery (Karim's wish):** `stuck_0`, `stuck_1` are redrawn: earth bursts up, a jolt goes through neck and wings. In `Clips_foes.json` the list of `Stuck` has other pictures at 190, 380, 430 and 690 ms, so that the burst is seen once; times and number are the same. Take sheet AND clips.

## The spark of a double blow. Programmer: آدم
`hero/HitDouble.png, .json` (made by `hero/hit_double.py`), beside `Hit.png`, which is unchanged. Same rules: pictures `hit_0..3`, 45 50 60 70 ms, 16 dots a unit, Point, no compression, pivots from the json, (px, py) from the lower left. 60-75 dots wide, `Hit` is 40-50. Put it in `Resources/Pixel/`, slice it as `Hit.png`, and add the last line of `hero/Times.txt`: `HitDouble hit 45 50 60 70`.

In `PixelSpark.cs` one argument more, all old calls stay as they are:
```
public static void Show(Vector2 at, bool right, bool vertical, bool twice = false) {
    ...
    spark.move = PixelSheet.Load(twice ? "HitDouble" : "Hit")["hit"];
```
Pass `true` where the blow is counted double (Scavenger in `Stuck` / `StuckHurt`, also the one that kills). Point: where blade and neck meet, not the middle of the body. NOT tried in Unity.
In the film the three double blows have it; a plain blow with today's spark is in b at 2.38 (film 6.88 and 38.92 s). That plain blow is new and has no sound in the track.

## Kiwi (round 4). Programmer: آدم
`foes/Kiwi/Kiwi.png, .json`, `foes/Clips_kiwi.json` (hundredths), made by `foes/kiwi_flow.py`, filmed by `foes/preview_kiwi.py` (`kiwi.mp4`: today's, ديما's, this one, on one path). NOT tried in Unity.
- Built on ديما's new Kiwi: cell 58 x 38, px 22, py 26, her 20 names in her order, then 31 new ones. `walk_1`, `walk_4` are redrawn; `skid_0`, `skid_1` are her last ones (legs braced, `foes/src/Kiwi_dima_fix7.png`); the other 16 are the same dots. This sheet is the one for the game. Running her `kiwi.py` or the old `small_foes.py` over it undoes this. The cell is smaller than the one in the game today (84 x 44): the hit shape has to be made again from the new pictures. **In `skid_0`, `skid_1`, `skid_3`, `skid_4` the hit shape stops at column 42 of the cell (`skid_5` has no dirt): what lies beyond is flying dirt (and the tip of the beak, which need not count).**
- `PrepareAttack/Prepare` .75 = `attackWindup .75`. Beak up and glinting from .21 to the last picture; head goes down to aim at .68.
- `Attack/attack` is now a **loop** of .20 (it was a single run): the code runs for `pictureLead .06 + attackDuration .6` = .66 s, so a clip of .60 would stand still at 16 u/s for the last .06. One round is 51.2 dots = 3.2 units. Another speed: end = 320 / speed.
- `Skid`: start it in the frame in which the speed is set to 0. Both feet stand still in the pictures from .03 to .58 and the body swings over them, so it fits the dead stop of today's code. Do not let him slide along under it.
- `Walk` 100 and `Chase` 60: 24 dots = 1.5 units a round.
- New, need empty .anim files and states first (or `Build()` stops with a null): `Skid, Peck, Turn, Notice, Hurt, Dead`. `Peck`: loop while it stands and has seen nobody. `Notice` (.50) once when it sees him, starts from the beak on the floor. `Turn` (.24): in the frame of flipX, drawn in the NEW direction; never delays a warning. `Hurt` (.26): not during Prepare and attack, there only flash. `Dead` (.82): last picture stays.

## The five people and the Weigher (round 3; both birds corrected in round 4). Programmer: آدم. Sound: باسل

Files: `people/<Name>.png, .json` (OldBird, Boy, Baker, RopeMan, Washer), `people/Clips_people.json`, `foes/WeigherMore/WeigherMore.png, .json`. NOT tried in Unity; `people/preview_people.py` runs the rules below (`people.mp4`, `thaw.mp4`, `sleeper.mp4`).
ديما's pictures stand first in each sheet, same names, cell and foot point (px, py = 13 dots over the sole line). Only the number of columns is new: 12. The sitting Boy is still drawn in front of the deck.

**Clips_people.json.** `frames[i]` stands `time[i]` ms (not hundredths, unlike Clips.json). The times are very uneven on purpose: a player that gives every picture the same time kills the pauses. `loop`, `events` (ms from the start, sound), `stopAt`.

**One person, one small machine**
1. Nobody near: `habit`, loop.
2. He comes near (the preview uses 5.2 units): if the ms lie inside a `stopAt` (`ms` to `until`), keep the ms and play the clip in `then`. If not, run on to the next one with no picture longer than 45 ms. Longest wait: bird 2.1 s, Rope Man 1.7 s, all others under 1 s. Ask for him a little early for these two.
3. `listen` once, then `wait`, loop. While letters are being written: `talk`, loop (head only). Same beginning of the name all the way: `out_listen`, `out_wait`, `out_talk`, `out_resume`.
4. He leaves: `resume` once, then `habit` **from the ms kept in 2**, not from 0.

| Who | State, beginning of the clip name | Notes |
|---|---|---|
| OldBird | cold: none (`habit`, `listen` ...); then `thaw`, `told_`, `to_warm`; after that: `warm_` | sheet looks right; flip her toward the fire. `warm_..._back`: he stands behind her |
| Boy | stones: none; `tall_` (after the Weigher), `coat_` (`birds_3`) | sitting he cannot be flipped. He comes from the left: use `listen_back`, `wait_back`, `talk_back`, `resume_back` |
| Baker | none: loaf on her breast; `out_`: loaf set out | `_back` exists for both |
| RopeMan | none | his listening is already turned back, away from the edge. Never flip him |
| Washer | none, `hold_`, `water_`, by what her hands do | her face is never seen. Never flip her |

**OldBird `thaw`** (round 4; the 4.0 s version of round 3 is gone, those seconds belong to the sleeping bird below). Row 1:20 and 1:25 of 03_story.md: he lights the cold bowl at x 63, she stands at x 66. He loses no life, his flame stays small, nothing crosses to her.
- ms 0 = the picture in which the hearth catches. Frost off, head round and up to the King's light by 890, held about 1 s, turned to him at 2100: the words may appear. Clip 2300.
- Order: `thaw`, then `told_talk` (loop, while letters are written) / `told_wait` (loop, line stands), then `to_warm` (830) when the last line is closed, then `warm_habit`. `to_warm` starts from `told_wait`; do not go to it straight from `thaw`.
- She has to be flipped toward the fire (left): the look goes back over her shoulder, up and to the RIGHT. If she is not flipped it goes left, away from the light.
- Camera: with the camera at x 64 the light is free; at x 70 a tree stands before it.

**SleepingBird** (x 147): `people/SleepingBird.png, .json`, `people/Clips_sleeper.json` (ms), made by `people/sleeper_flow.py`; `sleeper.mp4`.
- Replaces sprite `sleeper` of EmberfallScenery. Cell 105 x 82, pivot in the middle of the lower edge as before; 17 rows higher than the old sprite (room for the neck), so same place, same size. First picture = ديما's new sleeping bird (`sleep_0`).
- `sleep` now breathes, and there are new clips: see "The sleeping bird hears him" at the end. `wake` 4000 once, `awake` loop 12180, for good. After a load with the bird already woken: start with `awake`.
- ms 0 of `wake` = the picture in which he kneels. Sparks that cross (0-600) and the twenty that jump out (3000) are NOT in the sheet: effects. His bigger flame at 2200 is HeroHot.
- The feather edges and the darker gold of the wing arrive with the colour; the grey picture has neither.
- At 5410 of `awake` it looks to the roots (x 164).
- To check in the scene: the raised head is about 77 dots over its floor; in my preview the ledge above lies at about 62. Draw the bird before the ledge, or move it. Its exact place is not checked.

**Sound events, for باسل** (ms inside the clip; the rest is silence)

| Clip | ms | Sound |
|---|---|---|
| OldBird/habit | 2900 | `HabitAsh`: the claw goes through the ash |
| OldBird/habit | 11280 | `HabitAsh`: the claw goes through the ash |
| OldBird/thaw | 0 | `Ignite`: the hearth catches |
| OldBird/thaw | 170 | `BirdFeathers`: the frost runs off; short, .6 s is enough |
| OldBird/thaw | 890 | -: she has found the light: the wind, or one note of the tune of the fire |
| OldBird/thaw | 2100 | -: the words may appear from here |
| SleepingBird/wake | 0 | `BirdGive`: a breath out, sparks cross from him to the bird; the music steps back 9 dB until 2.2 |
| SleepingBird/wake | 600 | `BirdFeathers`: feathers like dry leaves, then one very deep breath in |
| SleepingBird/wake | 1400 | -: from here to 2.2 nothing but the wind |
| SleepingBird/wake | 2200 | `FlameCatch`: his flame jumps to its bigger size |
| SleepingBird/wake | 3000 | `BirdSparks`: twenty sparks jump out from under the wing |
| OldBird/warm_habit | 4600 | `HabitWarm` (does not exist): optional, very soft: dry palms |
| Boy/habit | 1880 | `HabitStone`: he draws the knot tight, the stone knocks |
| Boy/habit | 5820 | -: the stones catch him: a soft clack is enough, HabitStone at half volume |
| Boy/habit | 11420 | `HabitStone` |
| Boy/tall_habit | 2890 | `BoyHop` (does not exist): optional: cloth and a small breath |
| Boy/tall_habit | 3200 | `FootstepWood`: he lands, light |
| Boy/tall_habit | 4250 | `BoyHop` (does not exist): optional: cloth and a small breath |
| Boy/tall_habit | 4560 | `FootstepWood`: he lands, light |
| Boy/coat_habit | 2890 | `BoyHop` (does not exist): optional: cloth and a small breath |
| Boy/coat_habit | 3200 | `FootstepWood`: he lands, light |
| Boy/coat_habit | 4250 | `BoyHop` (does not exist): optional: cloth and a small breath |
| Boy/coat_habit | 5630 | `FootstepWood`: he lands, light |
| Baker/habit | 2660 | `HabitLoaf`: the loaf is set down |
| Baker/habit | 9990 | -: she takes it back: no sound, or cloth |
| RopeMan/habit | 2960 | `HabitRope`: the pull: fibres under load |
| RopeMan/habit | 7290 | -: the rope runs back: HabitRope very soft, or nothing |
| Washer/habit | 900 | `HabitWring`: water runs out of the coat |
| Washer/habit | 1660 | `HabitWring`: water runs out of the coat |
| Washer/habit | 9470 | `HabitWater` (does not exist): optional: a small splash |

When the habit is hurried (rule 2) leave its sounds out. `talk` carries no event: the voice runs on its own clock.

**Weigher** (`WeigherMore`: cw 176, ch 144, px 76, py 132, as her own sheet). Same `flipX` as when she FACES him; in `back_` the body is already drawn turned away.
- `Next.`: her `idle_0` with flipX the other way (back to him), `back_0` 80 ms, `back_1` held to 1.5 s, `back_0` 80 ms, `idle_0` facing him. Later tries: the same inside .8 s.
- The Fall, inside the .50 s of the squat: pan **behind** her: `aim_0` 70 ms, `aim_1` 250 ms, then `squat_1` 90, `squat_2` 90. Pan **before** her: `aim_ahead` 320 ms, then `squat_1`, `squat_2`. `aim_ahead` was not ordered: without it only one of the two pans would be told by the head.
- Only the head tells the pan here; hit boxes (`flesh.py`) were not made for these five.

**Hero:** `idle_look` pictures 4 and 6 have a new front skull (نور). Same names, sizes and times; only Hero.png and HeroHot.png are to be copied again.

## Less life, harder blows: three tiers. Programmer: آدم. Sound: باسل
Film `tiers.mp4`, still `tiers_still.png` (in colour and grey). NOT tried in Unity; the film runs the rules below (`preview_tiers.py`). Everything comes out of `hero_flow.py` (`part=HeroWarm` and so on makes one sheet; `part=rest` last, for the times) and `tier_fx.py`.

| Life | Sheet | Blow, spacing | Pause hit / kill | Spark |
| --- | --- | --- | --- | --- |
| > 66 % | `Hero` (unchanged) | 2, .40 | .03 / .06 | `Hit` |
| 34 - 66 % | `HeroWarm` (new) | 3, .36 | .04 / .07 | `HitWarm` |
| <= 33 % | `HeroHot` (new colours; embers at the end of a blow) | 5, .33 | .05 / .09 | `HitHot` |

**Sheets.** Same 1120 names in the same order in all three. Keep move, picture and clock when the sheet changes; only the sheet is another. The first two arc pictures of `HeroHot` reach as today, 1.22. `HeroWarm` has the reach of `Hero`, 1.00: give its hit box no extra. Dying, his steel goes pale from `dead_6`: not a mistake.

**Burning arc, second version:** core as bright as the bone arc, orange round it, dark red rim outside so that it holds on pale sand. First two pictures of every blow: the same dots as before. The third and fourth are loose embers on purpose (84 pictures have new boxes): copy `HeroHot.png` AND `HeroHot.json`. Still: `tiers_still.png`.

**Sparks.** `HitWarm hit`: like `Hit`. `HitHot` has two moves, start both: `hit` (may be flipped and turned like `Hit`) and `embers` .50 s (flipX only: never turned, never upside down, they fall). Draw the embers behind the floor tiles.
**Double blow:** always `HitDouble`, in every tier. It says "weak place" and must look the same every time. Burning: `HitHot embers` with it, no `HitHot hit`. Cracked: `HitDouble` alone.

**`HeroFire`** (pivot px, py as in `Hit.json`: the point named in the table itself. His foot point lies 19 dots = 1.1875 units under his transform, because the hero's sheets have their pivot that much higher; `places.json` counts from the foot point):

| Move | s | Where and when |
| --- | --- | --- |
| `track`, `track2` | .40 | burning, on the ground, moving: every 12 dots of way one of them in turn, 14 dots behind his foot point, on the floor. Stays in the world. Behind him |
| `dash_fire` | .25 | burning dash: a piece at his foot point .04 s and .08 s after the start and where the dash ends. flipX as he. Stays in the world, behind him. Pieces, so that none goes through a wall |
| `flame_up` | .12 | a tier DOWN in life. At the root of his flame, order one BEHIND him, moves with him. Sheet changes in its first frame |
| `flame_sink`, then `flame_fill` | .15 + .15 | a tier UP (healing). `flame_sink` at the root of his flame, then `flame_fill` at the light in his chest, both in front of him. Sheet changes in the first frame |
| `cinders` | .60 | NOT used, see cinders below; was with BurnAway, 14 dots above his feet, or in the middle of a flyer |

Root of flame and chest light for every picture: `places.json` (`null`: no head, show nothing). For a blow add `hip` of `layers.json`. Facing left: x becomes -1 - x. Never turn these. Two tiers at once: play it once.

**A foe turning to cinders:** use نور's effect only (`Docs/Studio/Art/HANDOFF.md`, last part, `cinder_noise.png`, `Cinders.png`). Ours was dropped so that there is one. باسل's `BurnAway` fits its .6 s. The film still shows our older one.

**Times for باسل** (ms; the clock stands during a pause)
| From | ms | What |
| --- | --- | --- |
| blow lands, cracked | 0 | `HitDealt`, a little lower, a dry crack in it |
| blow lands, burning | 0 | `HitDealt` lower still + a gust of fire, about 200 long. Embers: 250 - 500 soft crackle, or nothing |
| `flame_up` | 0, loudest at 30 | fire catching, over by 120 - 200. Under `HitTaken`, not instead of it |
| `flame_sink` / `flame_fill` | 0 / 150, full at 200 | drawn in, like a breath; at 200 a soft low knock. With `Heal` |
| burning dash | 0 | `Dash` + a torn flame, 250 |
| BurnAway | 0 charred, 100 catches, 300 strongest, 600 gone | dry crackle rising to 300, ash to 600. With `Kill` |
| `track` | - | no sound for each: one quiet loop while burning and running |

In the film: blows of the burning lane at 1.50, 1.88 (kill), 3.06 s (kill); cracked 1.50, 1.91, 2.31 (kill), 3.45, 3.86 (kill). The second part starts at 6.47: bites at 7.92 and 10.42, healing at 13.22 and 13.92.

## The sleeping bird hears him. Programmer: آدم. Sound: باسل
Film `sleeper_near.mp4` (`people/preview_sleeper.py` runs these rules; NOT tried in Unity). Copy `people/SleepingBird.png, .json` and `people/Clips_sleeper.json`: 76 old names in the old order, then ours (her four keys among them: `stir_0`, `stir_4`, `stir_10`, `stir_12`), then ديما's `sleep_0..7`, `twitch_0..2`. When her sheet changes: `python3 people/sleeper_flow.py` (13 s) reads it and `keys.png` from `DIMA` at the top of the script and puts all together again.

| Clip | ms | What |
| --- | --- | --- |
| `sleep` | 4400 loop | out 1700 (`sleep_4..7`, the puff), still 800 (`sleep_0`), in 1600 and held 300 (`sleep_1..3`). Begins with the breath OUT |
| `twitch` | 450 once | 90, 210, 150. Then `sleep` at 2500 ms |
| `stir` | 800 once | `sleep` to ديما's `key_eye` at 0, `key_half` at 240, head swings to the RIGHT at 385, `key_listen` at 540. Body stays dark and ragged: only the ember and the near feathers at the breast warm up. Then `listen` |
| `stir_again` | 500 once | a blow while she listens: the head ducks and comes up, the ember flares. Then `listen` |
| `listen` | 4400 loop | head up, looks right, still DARK; `key_listen_in` and a bright ember on the breath in, `key_listen` on the breath out; blinks at 1950, small nod at 2200 |
| `wake`, `wake_right` | 4000 once | he kneels while she sleeps: to her left, to her right |
| `wake_heard`, `wake_heard_right` | 4000 once | he kneels while she listens: to her left, to her right. Starts dark, on the first picture of `listen`; the colour runs from tail to head at 420-1400, here for the first time |
| `awake` | 12180 loop | after a wake to the left from 0; after a wake to the right from **5690** ms (she looks right there) |

**Rules for `SleepingBird.cs`**
1. `OnStruck`: in `sleep` or `twitch` play سامر's `root_heat_0..3` (.2 s, `samer/roots/roots.json`), **then** `stir`, so .2 s after the blow (the film shows it at once, without the heat); in `listen` play `stir_again`; in `stir`, `stir_again`, any `wake` or `awake`: do nothing. This is what hid her answer until now: every blow began it anew. `stir` itself is not for `listen`: it begins with the head on her back.
2. She never goes back to `sleep` while he is in the area. Not saved: after a load she sleeps, or is `awake` if she was woken.
3. `twitch`: in `sleep`, when he comes within 5 units; once for each approach, again only after he was farther than 5.
4. He kneels: `heard` = now in `stir`, `stir_again` or `listen`; `right` = his x > her x. In `stir` wait for its end first (at most .8 s), then start the kneel clock and the clip together. Events are at the same ms in all four: 0, 600, 1400, 2200, 3000.
5. Never flipX: the side is in the clip.

**Sounds:** `SleeperBreath` at 0 of `sleep` and of `listen`; `SleeperStir` at 0 of `stir`, `SleeperTwitch` at 0 of `twitch` and of `stir_again`. The rules are in `Sound/HANDOFF.md`. Wakes: as before, same times.
**Cutting:** `stir` and every wake may start at once from any picture of `sleep` or `listen`; the breath need not be finished. At most 8 % of her outline changes from `sleep` (into `stir` or a wake), 11 % from `listen` into a wake; steps inside `stir` go up to 15 %. Only from `stir` itself wait for the end (rule 4).
**Scale: exactly 1.** EmberBuilder places her with `Give(... 1.15f)`: make it `1f`, or her dots are larger than everyone else's. The film shows her at 1.
**Scene:** roots set at x 155 in the film, he strikes from 5 units to her right.

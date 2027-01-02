# Hero, new movement: for the programmer (from Tala)

`preview.py`, class `New`, is a working version of everything below; where this text and that class differ, the class is what was filmed.
NOT tried in Unity. `preview.py` has run these rules with sword, fists, spear and katana, also wall, glide, hurt, kneel, up, down, dead (`hero_moves.mp4`, a third of the speed). Never run there: `idle_look`, `dust_step`, `dash_air` (dash in the air), `-drawn` katana blows.
 Made by `python3 hero_flow.py` (35 s). Drawing in `rig.py`, checks in `check.py`, passes in `ITERATIONS.md`.

## Files, all in `hero/`
| File | What |
| --- | --- |
| `Hero.png/.json`, `HeroHot.png/.json` | 1120 pictures each, sheet 2048 wide (import size must be 2048 or more). Same json as `small_hero.py`. Foot point as before. **Pivot: these json files have it 19 dots above his soles, the prefab has it 13 above. `Tools/art/pixel/small_in.py` turns 19 into 13: never import these json files directly, he would sink 6 dots** |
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
Same sheet, 29 pictures more at the end; `Clips_foes.json` has the clips. Film: `scavenger_stuck.mp4` (`foes/preview_stuck.py`). NOT tried in Unity. `Scavenger/Bite` is now only the strike; the old one of 1.17 is gone.

| Clip | s | When |
| --- | --- | --- |
| `Bite` | .28 | after `Prepare`. The beak is down from .03 |
| `Free` | .24 | it HIT: start it in the very frame of the hit, do not wait for .28. Then stand or walk. Next warning .6 s after the hit |
| `Stuck` | **1.5** | at .28 without a hit. Every blow counts double. It must not turn or be pushed: the beak is fixed to one dot of the floor, 42.5 dots = 2.66 units ahead of its middle |
| `StuckHurt` | .20 | a blow in `Stuck`. Start it from 0 at every blow. The clock of `Stuck` runs on underneath; afterwards `Stuck` goes on at that time: `Play("Stuck", 0, t / 1.5f)` |
| `LiftOff` | .30 | at **1.5**, also when a `StuckHurt` is still running. Then it walks on |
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
| Stuck | 750, 910 | out of breath: the body sinks, lifts at 830, sinks again (a breath, if you like; low) |
| Stuck | 980 | a small shove that gives nothing, no sound needed |
| Stuck | **1150** | a foot is stamped down in front |
| Stuck | **1200, 1290** | third tug, two pulls with the wings |
| Stuck | **1390** | the floor begins to give |
| LiftOff | 0 | it is out |
| StuckHurt | 0 | blow on a stuck one: should sound different from a plain blow |
| StuckDead | 0, 230, 330 | struck, body down, neck down |
In the film: a starts at 0.00, b 4.50, c (nobody strikes) 7.80; then at 1/4 speed a 11.40, b 29.40, c 42.60. In a and c: bite 1.45, Stuck 1.73, LiftOff 3.23; blows in a 2.02, 2.38, 2.74. In b: bite 1.45, hit and Free 1.53.

**`Stuck` is 1.5 s now, not 1.17.** .33 s are new between the second and the third tug (four pictures `gasp_0..3`, at the very end of the sheet; the 108 before them stand where they stood). Until .74 and from the stamp to the end nothing changed but the .33. باسل: `ScavengerTug` at 240, 500, 1200, 1290, `ScavengerStep` at 1150; the gap of .05 stays right. `StuckHurt` and `StuckDead` do not hang on the length. Take sheet, json AND clips. Film `scavenger_stuck.mp4` is new; `scavenger_stuck_sound.mp4` still has the old length.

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
- **Replaced** by the last section of this file, "The Weigher's whole fight": `WeigherMore` is no longer needed.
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

**The `HeroHot` in the game (284 pictures, md5 f7053cc5) cannot be replaced by this one alone.** Ours has 1120 in another order, 44 old names are gone (`jump`, `dash_3`, `up` and `down` of the drawn katana), the blows have no legs and hit in picture 0, not 2. It comes in together with `Hero`, `HeroWarm`, `Times.txt`, the `legs` renderer and the new move list, through `small_in.py` (which knows only `Hero` and `HeroHot`: add `HeroWarm`). The arcs themselves reach exactly as far as the old ones, so `tongue_places.json` is right for both.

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

## The Weigher's whole fight. Programmer: آدم. Numbers: كريم. Sound: باسل
**Her mind has changed after round 7: 05_minds.md (b2), film `weigher_eye.mp4`, `foes/weigher_mind.py`; its rules are at the end of this section and go before everything else here.** Film `weigher_fight.mp4` is right for her moves, clips and times, NOT for her mind: 0-6 s the first fight, then the new one. `foes/preview_weigher.py`, class `She`, runs every line below; where this text and that class differ, the class is what was filmed. **NOT tried in Unity.**
Made by `python3 foes/weigher_flow.py` (20 s), her puppet is `foes/weigher_rig.py`; with the old numbers it draws the old poses (35 of 40 dot for dot; the other five lost only what hung through the floor, or one loose dot).

**Files**
- `foes/Weigher/Weigher.png, .json` -> her old places. Cell 176 x 144, foot 76, 132, colours: as before. 536 pictures, sheet **4048 x 3456: import size must be 4096**. `take` and `throw` are gone: take them out of TownAssets.
- `foes/Clips_weigher.json`: every clip with its pictures and **uneven times** (ms). `M.Clips` gives one time to all pictures of a clip and finds them by name: it cannot play these. Read this file instead; pictures are shared between clips.
- `way`: units forward at the end of each picture, read between them. `struck`: twin pictures, see below.
- `foes/Weigher/WeigherStraw.png, .json` (`python3 foes/weigher_straw.py`): splinters, cell 144 x 72, foot 72, 66: `straw_land`, `straw_hop`, `straw_skid`. In front of the pan, moving with it.
- `foes/weigher_events.json`: 398 events of the film in seconds of the film (pauses of blows included), with x.

**Three rules for everything**
1. `Play(clip, seconds)` stretches the whole clip: every picture times seconds / `ms`.
2. **Delete every `Squash` and `LateUpdate` stretch in Weigher.cs** (102, 105, 149, 166, 188, 196, 212, 225): weight is in the pictures now, both together would be double. `Trail()` stays.
3. The box that hurts opens with the first picture of `scoop`, `peck`, `land`, `hop_land`, never before; `facing` flips at the first picture of a turn. Inside a `turn`, `draw_turn`, `peck_turn`, `back_turn` her body is still drawn turned away: draw with the NEW facing from the start.

**Clip per moment**
| Moment (line in Weigher.cs) | Clip | Seconds |
| --- | --- | --- |
| Between strings, `Rest()` (.28 / .20 / .12) | he is behind her: `turn` in min(rest, .14). What is left over .05: `step`, `step_b` in turn, x += facing * `way`, clamped with `Inside`. She never plays `idle` in a fight | as they are |
| Fall, squat (103) | the pan is fixed at this moment. On her own pan: `squat_near`; the other: `squat_far`. She has to turn for it: the same name + `_turn`, with the NEW facing from the start. Second Fall of A3: `squat_short_near`, `squat_short_far`, + `_turn`. (`squat`, `squat_ahead`, `squat_behind` still exist and are these.) | .50 .45 .41 / .25 |
| leaves (109-117) | `leave`. y = floor + 22 * (t / .42)^1.35. Shadow is there from the first moment | .42 |
| falls (132-144) | `fall`, as today | .17 |
| lands (149-150) | `land`, box .12, `straw_land`, then | .15 |
| stuck .9 (153) | `stuck` (three tugs, each stronger), then `free`; after a counted Fall `count2` instead of `free` | .55, .20 / .30 |
| stuck 2.8, he was thrown | `stuck_long` twice, `free` | 2 x 1.225, .20 |
| stuck .12 (A2) / .22 (A3) | `free_short` .12 / `stuck` for .10, then `free_short` .12 | |
| Sweep, first (164) | `draw`. If he is behind her: `turn` .10 first, taken OUT of the same warning | .50 .45 .41 |
| Sweep, later, or after a Fall or hop | he is before her: `draw_short`; behind her: `draw_turn`, low, she does not get up | .27 / .25 |
| sweeps (167-178) | `scoop` in **.24 whatever the way is**: x = start + (end - start) * way(t) / 8.625, so she pushes off, races and brakes instead of 36 at once. Shortest way: from the rim she has less to run and is slower | .24 |
| between sweeps (179) | `brake`, `straw_skid` at its start | .08 |
| opening (180-181, 237-238) | `spent`. At .70 she gathers: wings up, head up. Its name switches `contact` off by itself | .90 |
| Pecks (222-236) | `peck_draw`; `peck`; `peck_next`; `peck_b`; `peck_next_b`; `peck`. He got behind her: `peck_turn` instead of the `next`. x by `way`, 2.375 each | .38 .11 .27 .11 .27 .11 |
| Hop (189-214) | `hop_tell`, `hop`, `hop_land`, `straw_hop`; then the SHORT warning of the string | .40 .48 .12 |
| Part change | `cry`; shake at .23, stamps at .70 and .94 (`straw_hop`, small shake); sway from .94 of part 3 | 1.20 |
| Start | `back` with facing away from him (her face towards the hall: -1 in the film), `back_turn`; her 4 weight on the pan at **.36** of it. Later tries: `back` from 940 ms on | 1.50, .60 |
| End (258-264) | she turns to the OTHER pan, `dead`; at .6, 1.2, 1.8, 2.4 one iron leaves her bill and flies .45 s in an arc (`iron.png`, one turn, 5.5 high) onto the other pan, 4.4, 2.9, 1.4 before its middle and .1 past it. Her weight -1 when it leaves, +1 on the other pan when it lands: the scale does the rest | 3.0 |
| goes (265) | after the words `lightly`, she leaves the pan at .30 of it; then `light` in a loop, speed 1 + 3.6 t, at most 9, until she is out of the picture | .79, loop |
| Asleep, waiting | `idle` | 2.8 loop |
Old names still there: `idle walk squat rise fall stuck free draw scoop lift stagger cry dead light`. `rise`, `lift`, `stagger`, `walk` are made of the new pictures.

**When a blow lands on her** in `spent`, `stuck`, `stuck_long` (also under `lift`, `stagger`): for .09 s show `struck[i]` instead of `frames[i]`. The clip's clock runs on; nothing waits. Elsewhere only the white flash as today.

**Boxes.** Landing 5 x 2.4, sweep **5.5 x 1.6 at 2.75** (0 to 5.5 before her middle, b2): under her belly it is no longer safe; the last .6 of the bill does not hurt. Run `flesh.py` again for what can be hit: it goes by the pictures. In `STRIKES` her line must be `'Weigher': ('scoop', 'peck_0', 'peck_1', 'peck_2', 'peck_b')`, or the pecks do not hurt: today they are `scoop` pictures. `peck_draw`, `peck_next`, `peck_turn` must not be in it.

**For كريم, measured in this film, nothing changed by me**
- She is out of the picture 13 % of the fight, .85 s at the longest. He needs .79 s from her leaving until he stands on the other pan if he runs at once and lets the jump go; with .22 s of reaction 1.01. Holding the jump to the end costs 1.3 s and **misses the 1.29 by a hair**: this may feel unfair, please look at test 6.
- **Settled: from leaving to landing 1.29 / 1.12 / 1.10 s by part.** That is `leave` .42, then out of sight .70 / .53 / .51, then `fall` .17. **No clip changed its length**, only the time she is out of sight. The shadow lies still for the last .62 in part 1 and .50 in parts 2, 3 and in the second Fall of A3, landing counted from. (The films before this one held it still .17 longer than they said.)
- After a hop onto his pan the pan sinks up to 6 units while he is in the air: a full jump lasts longer and he comes down in the third sweep of B3. A short jump clears it.
- The irons now fly onto the other pan, so the scale obeys itself. They lie on the RIGHT pan, as your page says, only if she dies on the left one. If Full Weight needs them on the right always: let her hop left first when she is on the right.

**Not in the film's sum:** her body hurting him (`contact`, 12), healing, dash, walls. Her life is the real 135; he comes in cracked (64 of 100).

### Her mind, second version (b2). For آدم
`foes/weigher_mind.py` (`She.choose`, `string`, `fall`, `pit`) is what was filmed and tested, with كريم's answers in it. **Her life: 150.** NOT tried in Unity. **Gone: `count1`, 1.5 aside (`lead`), `fooledTime` 1.4, `seen`, "two of the same", the double Fall of part 3 as a rule.**

**Order.** Fight begins: Fall, not counted. Then `need` other strings (1 in part 1, 2 later), counted Fall, and if he was not hit and did not lie in the net: `count2`, **and the very next string is the answer**. After an answer the count of others is 0. After a counted Fall that hit: one other string, then counted again. Part 3: a second Fall only after an answer he fell for.

**Seconds of an answer, from `leave`.** The pan is fixed at the squat as before (`squat_near`, `squat_far`).
| s | Shadow | Eye |
| --- | --- | --- |
| 0 - .15 | under him, on HIS pan, also when she wants the other | `open` 35 35 35 45 ms |
| .15 - .30 | follows him, 40 | step: `up`, straight up at HIM; it turns in the same frame in which the shadow leaves (`go_left` / `go_right`). Cross: `far_left` or `far_right`, over the gap |
| .30 - .42 | clang. Runs to its new place by shares 0 .12 .5 .88 1 of the way (at 0 .25 .5 .75 1 of the .12); over the gap its height runs along from pan to pan. The strip is 104 dots long meanwhile | `go_left` / `go_right` 4 x 30 ms, and 3 pale copies of 1, 2, 3 frames ago (.6 .4 .22), as `Trail()` |
| .42 - still | 3.2 beside him, kept within 4.3 of the pan's middle; cross: the MIDDLE of the other pan, and under him once he is over it | `there` 50 ms, then `ahead` |
| still - landing | lies still, full strength | `still` |
| landing - .15 | gone, as today | `still` stays open under her. He is hit, or did what she expected: `gone` 2 x 17 ms at once |
| fooled: .15 - .55 | | `fooled` 70 60 80 90 100 ms, together with `outwitted`: it stares, goes dull, the lid falls |

**`foes/Weigher/WeigherEye.png, .json`** (`python3 foes/weigher_eye.py`): cell 128 x 40, point 64, 4 = middle of the shadow on the upper edge of the pan. 28 pictures, clips and times in the json, time 0 = held. `up_0` is new and last: all others keep name and place. `left` and `right` are not used any more. **Order: in front of the pan, behind her and him.** It lies on the FRONT of the pan, under his feet: so nothing ever covers it. Never flipped: left and right are both drawn. Full strength always, whatever the shadow's strength is. It goes up and down with the pan. A plain Fall has none. Test picture `weigher_eye.png`.

**Side of a step answer.** There is always an eye. Habit side, if 3.2 to that side is within 4.3 of the pan's middle; else he stands at the rim and can only run the other way, so the shadow goes 3.2 to the OTHER side.
- **Decide it at .30, when the shadow leaves him, NOT at `leave`.** Until then she does not know it, and looks up at him. Decided at `leave`, he may still run to the other rim; the shadow is then stopped by the 4.3 and comes down on the man who stands still.
- What she expects = the way the shadow went (`left`, `right`, `cross`), not the old habit. Fooled = not hit and not gone that way.

**Openings:** 2.8 crossed or thrown, **2.0** fooled by a step, .9 else.
**Crossed** = over the other pan at the landing, or in the air between her pan's middle and the gap and faster than 3 towards it.
**`count2`** .30 in place of `free`, rings at 60 and 114 ms, no white flash in it. Irons swing on after it: `WeigherIrons`, `irons_two`, at `belt`, .77 s.
**Facing in the squat:** `far` to the gap. `near`: to him if he is on her pan; else away from the gap, or to the middle when she stands more than 2 outside it. Shadow of a plain Fall: under him; he is not on that pan: its middle.

**The net:** whoever touches it is thrown up (`ThrowNet`, .14 as it is) and his heal breaks at the touch. Nothing else: no Fall into the net, no damage, no trembling. A Fall she counts is not counted when he was in the net at the landing.

**Tests, life 150, 40 fights each** (`python3 foes/weigher_mind.py test NAME 20 7`, and seed 21; names `still turn blind_cross blind_left blind_right mix good middling net`; he reacts in .17-.28 s, no dash; half of them whole, half cracked; he may stand anywhere on the pan, also at the rim). `runs` behind it = worst case, he is running right across the pan while the eye opens.
| He | Hit in answers | of these at the rim |
| --- | --- | --- |
| stands still when he sees the eye (`still`) | **0 of 198**; `runs` 0 of 198 | 0 of 30; `runs` 0 of 44 |
| falls for it, turns .25 s after the shadow left (`turn`) | **0 of 207**; `runs` 0 of 206 | 0 of 47 |
| always crosses, never looks (`blind_cross`) | 101 of 228 | |
| always steps left, never looks (`blind_left`) | 168 of 236 | 58 of 122 |
| always steps right, never looks (`blind_right`) | 190 of 245 | 45 of 96 |
| mixes (`mix`) | 37 of 212 | 7 of 56 |
| good (`good`) | 0 of 203 | |
| middling (`middling`: .25-.32 s late, misses 45 % of his blows, falls for two answers in three) | 78 of 350 | |
Nothing against the order in any: two clangs, then the answer; never two running; none without an eye. 3-7 answers a fight, 4.2-4.8 per 60 s. `net`: wants to heal there for 60 s, 40 times: no heal finished.
| Length, s (10 / 50 / 90 of 100) | cracked | whole |
| --- | --- | --- |
| good | 49 / 54 / 58 | 83 / 86 / 91 |
| mixes | 50 / 54 / 59 | 81 / 85 / 90 |
| middling | 76 / 91 / 110 | 124 / 142 / 158 |

**Weak points.** At the rim, always stepping the old way fools her by chance about half the time: she looks the other way.

**Film `weigher_eye.mp4`, 24 s, the game's camera:** he steps and steps again, hit; he stands still, fooled; after a crossing he stays, fooled, and is thrown; at the left rim, the shadow goes right, fooled.

**باسل:** events of the new film in `foes/weigher_eye_events.json`. New sounds: the eye opens (at `leave`), one clang at .30 as the shadow leaves him, the eye shutting with `outwitted`. Nothing new for the net. `weigher_events.json` stays true for `weigher_fight.mp4`.

One thing stays for آدم: the landing hurts for .12 s; who runs straight back in is caught. The box must not stay open longer.

## The tongue of fire (burning only). Programmer: آدم. Sound: باسل. Numbers: كريم
Film `fire_tongue.mp4` (runs the rules below, `preview_tongue.py`). NOT tried in Unity. Made by `tongue_fx.py`, which reads `HeroHot` for the places: run it after `hero_flow.py`.

**`FireTongue`** (pivot px, py = the start). Every tongue 50, 35, 40, 55 ms = .18 s, full 64 dots in the first picture.

| Blow | Move |
| --- | --- |
| strike / strike2 / strike3, also `_run` and every weapon | `side1` / `side2` / `side3` |
| up / down | `up` / `down` (already turned: never rotate them) |
| at a wall | `splash` 45, 55, 70 ms, wall on its right. Left wall: flipX. Ground: turn 90 clockwise. Ceiling: 90 the other way |
| the tongue alone touches a foe | `lick` 45, 50, 60 ms on him, instead of any `Hit` |

**Start:** `tongue_places.json`, as `places.json`: picture 0 of the blow, plus `hip[i]` of `layers.json`, foot point, y down. Sword: side 47,-19; up 0,-55; down 0,15. **From his TRANSFORM (13 dots above his soles, measured on real screens): side 47,-6; up 0,-42; down 0,28.** NOT 19: the first version in the game took 19, so every tongue lies 6 dots too low, and striking down a gap opens between arc and fire. In `down_0` the fire runs into the arc, in `down_1` its frayed ends touch it. 1-2 dots come and go with his own movement, that is right. Looking left -1 - x and flipX.
**It stays in the world** from the first frame. Never a child of the hero, not ended by a dash, a hurt or a landing. It stops with the clock when the blade's pause stops it.
**Wall:** ray from his middle, as in `ThrowLance`. L = dots from the start to the wall. L under 64: cut the sprite's rect at L dots from the start (`cut()` in `preview_tongue.py`; `Sprite.Create` with a smaller rect), a picture that begins beyond L is not shown, and `splash` at the wall in the same frame. L of 0 or less: `splash` alone. No set of lengths is needed.
**Order:** hero and arc over the tongue, tongue over the foes. **Did the blade itself touch somebody: tongue UNDER the foes.**
**Goes (settled by كريم):** an ordinary burning blow starts no `HitHot` at all, neither `hit` nor `embers`; the plain `Hit` with its orange chips stays, so that the contact is seen. `HitHot` only with `HitDouble`. The film still shows `HitHot hit`. The tongue adds no pause and no shake.
**Hurts (settled by كريم): 1**, not 2, for the first **.085 s** (its two pictures at full length), each foe once, and only whom the blade did not touch. The film says 2.
**Lumen Spear (settled):** no longer picture. It shows this tongue for the first 4 units and its old streak to the end, with its own damage.

**Dry brush: use نور's**, set into the place at x 161.9 to 166.1. Ours lies in `hero/unused/` and is not for the game; the film shows ours.

**For باسل**, from the key: tongue 0 to .18, loudest 0 to .05, torn at .085, splash at 0 (same frame). Brush: catches 0, whole .19, full .27, dies 1.35, out 1.59 (three rounds).

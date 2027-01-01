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
Everything in `foes/`. Made by `foes/foes_flow.py` (10 s), checked by `foes/check_foes.py`, filmed by `foes/preview_foes.py`. NOT tried in Unity. Kiwi: not touched.

- `foes/<Name>/<Name>.png` -> `Assets/Sprites/Pixel/Foes/`, `.json` -> `Tools/art/pixel/sheets/foes/`. Cell, foot point and all older pictures are the same dots in the same places (Scavenger and Pegion: Dima's, so her cells); new pictures follow. Run Dima's `scavenger.py` / `pegion.py` or `town_foes.py` and the new ones are gone.
- `foes/Clips_foes.json`: entries for `sheets/foes/Clips.json`, hundredths of a second. Walk, Chase, Prepare, Bite, Fly, Attack **replace** those with the same clip name (also those of `Clips_walk.json`).
- New clips: `PixelFoes.Write` only fills .anim files that exist. Create them empty first and give them states: `Scavenger/Feed, Notice, Turn, Hurt, Dead`, `Pegion/PullUp, Struck, Tumble, Dead`. Until then leave those entries out, or `Build()` stops with a null.

| Enemy | Warning | Code has to say |
| --- | --- | --- |
| Scavenger | .85 | `attackWindup .85`. Bite: picture 0 (30 ms) is the neck on its way down, the beak is on the floor from .03; lift off the floor at .48, head back at .69, standing at .88, clip 1.17 |
| Pegion | .80 | `windupTime .8` (0.4 in the script's default) |
| Weaver | .80 | nothing, `tellTime` is .8 |

Accent in the warning: Scavenger draws in at .66 and throws wings and beak open at .71, glint .74. Pegion .64 / .69 / .72. Weaver .60 / .65.

**When to play the new clips**
- `Feed`: loop, while it has seen nobody and stands (E1). `Notice` once when it first sees him; hold the walk for .5 s. `Turn`: when facing changes, in the frame of flipX; its pictures are drawn in the NEW direction. It may walk on after .3 s; do not delay a warning for it.
- `Hurt`: on a hit that does not interrupt an attack. During Prepare and Bite keep the attack's pictures (only flash), or the warning lies.
- `Dead`: once, last picture stays.
- `PullUp`: when `DoDive` ends, then Fly. `Struck` then `Tumble` (loop) while it falls dead, `Dead` when it touches: lowest dot is 7 dots (0.44 units) under its middle.

**Weaver** plays through `SpriteClips`, whose slots are all equally long: `foes/Clips_weaver.json` has the frame list (a picture that stays stands in it twice), frame time and loop for `hang, tell, dive, stuck, climb`, and the new `mend` and `hurt`. `mend`: the thread in her beak is in the picture; play it while nobody is within 15. `hurt` is .18 s; only while she hangs or is stuck.

Distances walked: one round of Walk and of Chase is 24 dots = 1.5 units as before (1.5 u/s and 2.6 u/s). Other speed: end = 150 / speed.

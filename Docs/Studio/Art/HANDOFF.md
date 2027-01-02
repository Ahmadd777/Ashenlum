# Art handed over, 2027-01-01 (نور; drawn by ديما and سامر)

Seen only in mock-ups built from the real screens, NOT in Unity. Nothing in Assets was changed.

## ديما: Scavenger and Pegion (`dima/`)
- Replace `Assets/Sprites/Pixel/Foes/<Name>.png` and `Tools/art/pixel/sheets/foes/<Name>.json`. Frame names and order are the old ones.
- Cells and foot points changed: Scavenger 76x56 at 26,41 (foot point as before); Pegion 54x48 at 29,28. Third round: walking Scavenger 28-31 dots high, the hero is 31.
- Put the entries of `Clips_walk.json` into `sheets/foes/Clips.json` (Walk 100, Chase 58), or the feet slide.
- Bodies are fuller: run `flesh.py` again and check the hit boxes, walking and standing ones too. Bite reach stays 50 / 12 / 2.
- `small_foes.py` / `foes.py` would draw the old ones again: do not run them for these two.

## سامر: Emberfall (`samer/Emberfall/`)
- 6 back sheets and `LedgesEmberfall.png`: same names and sizes, replace.
- `back_open_1` has to follow 0.8 (was 0.9), in `world_Emberfall.json` and in the scene. The landmarks are placed for that.
- `supports.json` + `support_*.png`: what holds the 10 platforms. Units, lower left corner; tiled pieces repeat upward. Behind ground and ledges, before the back sheets. Pictures only, no colliders.
- `world.py Emberfall back`, `ledges.py` would bring the old ones back.

## سامر: Town (`samer/Town/`)
- 14 files for `Assets/Sprites/Pixel/Places/Town/`, same names and sizes, replace. `town.py` would bring the old ones back.

## Look at it in the game
Hero in front of the torn house and the lit house; the Scavenger in the dark arcade; the first screen after the fall. Send نور real screens of these.
Still weak: bridges, nets and the great branch of the town keep the old colours; the Scavenger's hanging arm is small and blurs in the bite.

# Second delivery: people and story pieces, 2027-01-01
Seen only in mock-ups and on two real screenshots. For كريم's steps 2, 4, 5 and 6. Step 2 needs only OldBird and the King's light.

## FIRST: four backgrounds changed again
`samer/Emberfall/back_open_1.png`, `back_open_2.png`, `samer/Town/back_1.png`, `back_2.png`. Import them again: a tree and towers stood before the King's light. Same names and sizes.

## The King's light (`samer/story/king_light_0..2.png`, .45 s each). These places win over 01_maps.md
| | Emberfall | Town |
|---|---|---|
| Centre | 76.15, 17.75 | 95.64, 46.8 |
| Follow | .8 / .959 | .881 / .770 |
| Anchor | 64 / 12.75 | 79.6 / 39.8 |
| Order | -59, just before `back_open_1` | -57 |

It needs `back_open_1` to follow at .8. Near the right edge of the picture at the top of the lift (x 577 of 640) and at the upper fire (607).

## People (`dima/people/`, png + json each)
OldBird (frozen, rise_0, rise_1, up, warm), Boy (sit, sit_tie, tall, coat, coat_hop), Baker, RopeMan, Washer (two each). px, py = 13 dots above the sole line. The sitting Boy's line is the deck; his legs hang below it, so he is drawn in front of the deck. RopeMan's rope falls 13 dots ahead of him. `warm` faces right: flip her toward the fire.

## The rest (`samer/story/story.json` has file, place, size, scene, order)
- Hall: counter, nails (36x66; `nails_close` is a big one for later), stones, coats, stool. Take away the carved birds at 118.5 and 124.7.
- Rope Man's window: deck +.54, not +.39.
- Wax door: .25 s a picture, `wax_gone` stays. Lamps, lit windows, broken bridge ends, grain, her shadow in two strengths.

# Third delivery: the town in one palette, and Kiwi, 2027-01-01
Seen only in mock-ups, not in Unity. The owner left the town's colour to us: dusk, warm below, mauve above. This is the final palette.

## Town: take the WHOLE folder `samer/Town/` again (82 pictures)
- It replaces everything from the first two deliveries, the sky and far houses too. Sizes are unchanged; 9 `hang_*` lengths are new, for كريم's step 3.
- **If `town.py` is run (step 3), it paints old pictures over these. Copy `samer/Town/` in again afterwards.** For other rope lengths take the colours of our `hang_*`.
- `samer/Town/throats/Emberfall_Town.png` and `Town_Glass.png` go to `Places/Throats/`, or the old bark shows at both ends.
- The hall wall is inside `branch_1` and `branch_2`; the carved birds at 118.5 and 124.7 are already gone.
- `money_*` is unchanged.

## Emberfall: `samer/Emberfall/thorns.png`
One picture for the new pit of 01_maps.md b (x 107-111, floor -7). Taller, uneven, pale tips: the new player walked into the old ones unseen.

## Kiwi (`dima/Kiwi.png`, `.json`, `Clips_kiwi.json`)
- Cell 58x38, px 22, py 26. The 12 old names in the old order, then run_0..3, skid_0..1, peck_0..1. Reach 28 / 7 / 6 as before.
- New clips to wire: run inside the attack, `Kiwi/Skid`, `Kiwi/Peck`. Times in `Clips_kiwi.json`. Hit shape again with `flesh.py`.
- `small_foes.py` would draw the old one again: do not run it for Kiwi.

# Fourth delivery: main menu, shop, merchant, icons, 2027-01-01
Seen only in mock-ups, not in Unity.

## Main menu (`samer/menu/`)
- `Temp-MenuBG.png` (1920x1080) replaces `Assets/Sprites/Background/Temp-MenuBG.png`. The save slots and options panel use the same picture.
- Optional movement: `layers/` + `layers.json` (680x380, laid at -20,-10; hero 4 pictures of .14 s, light 3 of .45 s).

## Shop (`samer/shop/`, 7 files)
- Same names and sizes, replace in `Assets/Sprites/Pixel/World/Shop/`. Transparency is NOT the same: the haze is gone, the amber panes are solid, wall edges moved a few dots. The floor is unchanged.
- If old smooth pictures of `Sprites/World/Shop` still show in the scene, switch them off.

## Merchant (`dima/people/traveller_0..2.png`)
- Replace `Assets/Sprites/Pixel/Things/One/traveller_0..2.png`. Same 64x100 cell, but he is now 50 dots high: lower the talk prompt above him if it floats.
- His lowest row is one dot lower than the old one: check that he stands on the floor line.
- `traveller` in `Tools/art/pixel/singles.py` would draw the old one again.

## Icons (`dima/icons/`, same folders as `Assets/Sprites/Icons/`)
- `Items.png` (same cell order), 10 single pictures, and `Health/Icon_Health_Shell.png` for the save slots.
- 32x32 dots enlarged 8 times. Set Filter Mode to Point and compression to None, or they blur.
- The coin is now a pale spark, not a flame. Sparks that fly to the hero should take its colours.
- The slots of the inventory may be too close together for the new frames.

## Look at it in the game
Menu, save slots, shop with the merchant, inventory. Send نور real screens of these four.

## Added to the third delivery, later the same day
- `dima/Kiwi.png`: only `skid_0` and `skid_1` changed (legs braced ahead). If `flesh.py` makes their hit shape, cut it at column 42 of the cell: what lies beyond is flying dirt, not the bird.
- `samer/Town/`: `house_wicker`, `house_torn`, `house_lit`, `house_clay`, `market`, `door_post`. Lighter behind the hero, whose cloak was lost there. Same names, sizes and transparency. Import these six again if the town is already in.
- **Kiwi: the sheet for the game is the one in `Docs/Studio/Animation` (يزن), not `dima/Kiwi.png`.** It holds ديما's pictures and تالا's new movements. Ours over it would lose them.

# Fifth delivery: corrections from the first real screens, 2027-01-01
Judged on `Docs/Studio/Test/real_screens_1`. The new pictures are composed, not yet seen in Unity. See `samer/real_fixes_before_after.png`.

## Town: take `samer/Town/` again, together with delivery three
- **Ropes: replace all `hang_*` and `near_dark*` in one go from `samer/Town/ropes.json`** (`was` -> `file`, place, order). Some old names now mean another rope, so a half replacement hangs the wrong ones. Decoration ropes are paler, the ones he uses stay dark (`used`).
- The old ropes stopped up to 1.8 units short. In `town.py`, `und()`: 64.2 becomes 66.2. Three new ropes at (56.06, 41), (108.06, 48), (78.6, 44).
- `house_lit`: the lit window now stands above the stone wings of the fire. The roof is higher, and it is picture only: **delete `roof house_lit 62.0`** (كريم, 01_maps.md part c, step 4), or a jump from the ridge skips part of the Bell Line.
- Take away the washing at (18.5, 18.94): its left end hangs on nothing.
- The Washer is partly hidden by the left wing: she stands at (58.5, 36), as far left as the deck allows (كريم).

## The fall into the town
- `samer/Town/throats/Emberfall_Town.png` -> `Places/Throats/`. Same size and place, after كريم's numbers: roots readable to d -17, pure night, the town's light from d 10. Goes with the earlier loading of the town.

## Weaver
- Purple is gone: soot body, pale ochre edge. Colour table: `dima/weaver_colours.json`. The sheet for the game comes from يزن with these colours.

## Added 2027-01-01, late: `side_net`, the upright net at the ends of the ground (`samer/Town/`, كريم's 01_maps.md part c)
- `side_net.png` 16x64, pivot top centre, repeats downward. It begins 32 dots under the top edge of the top piece and ends 13 dots above the bottom edge of the foot.
- `side_net_top.png` 16x32, pivot in the middle across, 8 dots down. `side_net_foot.png` 16x16, pivot bottom centre, drawn over the net.
- At x 34 `way_rope` shows through the mesh: shorten that rope to end above, or put it behind. Composed only (`samer/side_net_look.png`), not seen in Unity.

# Trial, NOT to put in yet: less life, more light (with كريم, after bundle A's replay), 2027-01-01
Composed on real screens, not seen in Unity. Exact rules are in the json files and `life.py`, `cinders.py`, `samer/scripts`.
- **His glow** (`samer/light/`): stepped rings, additive, scale 1, order -1 (behind the foes), centre 22 dots above his feet. Whole: none. Cracked: `glow_cracked`, 44 dots, (.23, .14, .05). Burning: `glow_0, 1, 0, 2`, 72 dots, (.31, .19, .07). `PixelWorld` switches his old lamp off, so there is nothing to multiply.
- **World while burning:** tint the back sheets only. Forest (.85, .93, 1), arcade (.77, .86, .98), town untouched. Cracked: half of it.
- **Sleeping bird** `bird_warm_left/right` over her. **The fall** `fall_warm` under a sprite mask `fall_mask_*`, no glow.
- **Life bar** (`dima/life/Life.png`, `.json`): cut life and coal by width, never stretch, snap to dots. At 20 life or less a slow red rim.
- **Cinders** (`cinder_noise.png`, `Cinders.png`, `.json`): shader with the foe's rectangle and the struck side; time = 74 % distance + 26 % noise, 8 steps in .6 s. The body turns black before the fire. 16-36 cinders. Not for bosses.

# Sixth delivery: corrections from the second real screens, 2027-01-02
Judged on `Docs/Studio/Test/real_screens_2`. Composed on those screens, not yet seen in Unity. See `samer/real2_before_after.png`, `samer/fall_new.gif`, `dima/real2_before_after.png`.
- **The fall:** `samer/Town/throats/Emberfall_Town.png` (768x992, same place) goes straight into `Places/Throats/`. **Do not run `Docs/Studio/Code/shaft_walls.py` any more**, it would paint over it. It is drawn from top to bottom now, no black.
- **King's light:** it looked like a lamp floating in the air. Two sets now, `samer/story/king_light_forest_0..2` and `king_light_town_0..2`, 96x168. Lower left corner: forest (73.15, 8.2188), town (92.64, 37.2688). Follow, anchor, order and the centre of the light as before; `story.json` is up to date. Take the old `king_light_*` away.
- **First net of the town:** its ends hung on nothing. Lower left corners: `hang_855` (-.625, 12.375) order -9; `net_end` (-.8125, 9.375), `net_tie_0` (32.875, 11.1875), `net_tie_1` (31.8125, 8.0625), all order 5.
- **Key prompts** (`dima/keys/Keys.png`, `.json`): replace the smooth grey boxes and the blurred shadow. Slices repeat, never stretch. Capitals on the caps. Mouse and gamepad are in the same sheet. Point filter, no compression.
- **Knot to strike** (`dima/knot/knot_tied`, `knot_loose`): same size. The game's rope stands 1-2 dots right of the knot's middle, so two ropes show above it: move the rope.
- For the later light trial: `samer/light/fall_warm.png` was made again, because the roots moved.

# Seventh delivery, FIRST IN LINE: the sleeping bird and the cold roots, 2027-01-02
Composed on a real screen, not yet seen in Unity. See `samer/roots/roots_look.png`, `roots.gif`, `dima/bird/bird_look.png`, `keys_look.png`.
- **The bird's sheet comes from يزن** (ديما's drawing in `dima/bird/`, تالا's clips). The bird stands in the scene at scale 1.15 (`EmberBuilder`, `Give("ember_bird", ... 1.15f ...)`): that breaks the dots. Set it to 1 and keep the range box of كريم's table in world units.
- **Floor root** (`samer/roots/`, sizes, places and times in `roots.json`): `root_cold` always there, lower left corner (148.5, -6.125), in front of bird and gate, behind him. A blow plays `root_heat_0..3`, 50 ms each, instead of the running light in `SleepingBird.Answer`. After she wakes: `root_hot_0/1`.
- **Hot gate:** `gate_hot_0/1`, 900 ms each, instead of the orange tint in `LampSleeper.Update` (tint stays white). Tiled downward like the cold one, so height 17.5 is no problem, nothing is stretched.
- **Gate behind him:** its order is 5 today and covers him.
- **Dust** `dust_0..3`, 60 ms each, for a blow on the shut gate.
- **Move:** the hanging bird house to x 141.5, the swords to x 160.5; they crowd the gate.

# Eighth delivery: corrections from the third real screens, 2027-01-02
Judged on `Docs/Studio/Test/real_screens_3`. Composed on those screens, not yet seen in Unity. See `samer/real3_before_after.png`, `samer/shop/shop_live.gif`, `dima/letters/real3_before_after.png`.
**Same name, size and place, only replace:**
- `samer/Town/throats/Emberfall_Town.png`: the stones no longer end in a straight cut under the ground.
- `samer/Emberfall/back_open_0.png`: the moon was cut by its own cloud.
- `samer/menu/layers/far.png`, `king_light_0..2.png`: the towers stand in the haze instead of floating.
- `samer/shop/g_01_00, g_01_01, g_02_00, g_02_01.png`: the still fire and candles are out of the wall. Put these in together with the next point, or the shop has no fire.

**New pieces, shop** (`samer/shop/shop_pieces.json`: places, times, sizes): `lamp_0..3`, `candles_a_0..2`, `candles_b_0..2`, `counter`. Right in front of the wall, behind hero and merchant, no collider.

**Places and code:**
- **Trade prompt:** it hangs on the big lamp. Lower it to just above the merchant's goods, about 54 dots (3.4 units) above the floor.
- **Hanging bird house** to x 137.5 (not 141.5 as the seventh delivery said): it stood on the King's light.
- **Menu picture** is shown at 1.15 times, so its dots are uneven: show it at whole dots (1.0). The layers hold 20 spare dots sideways and 10 up and down for the movement.

**Lettering, buttons, panels** (`dima/letters/`, for menu, pause, options, shop and dialogue headings):
- `title.png` (211x36) in place of the written title.
- `letters*.png` with `letters.json` (11 dots high), `letters_big*.png` with `letters_big.json` (22). Each in bone, ember (chosen) and dim (disabled). Next pen = pen + width + gap + kern. Capitals only, no accents: turn words to capitals. Running dialogue text keeps its present font.
- `plates.png`, `plates.json`: four button states 24 high, growing only in width; panel frame, at least 51x51, by slices; `mark_0/1`, the skull beside the chosen word, 180 ms each; `rule` under a heading.
- Point filter, no compression, whole dots, scale 1. Take away the blurred bars, white lines and old frame.
- This is the larger piece of work: it can come after the rest.

# Ninth delivery: the living menu (one piece of work with the lettering), and one shop picture, 2027-01-02
**Model to copy: `samer/menu/menu_live.mp4`** (24 s, one whole round, made by `samer/scripts/menu_live.py` with exactly the numbers below). Composed outside Unity.

**Shop, only replace:** `samer/shop/back_open_1.png`, same name and size. The far street lamps were too large and black, and a cut one looked like a broken lamp in the room. Now small and pale.

**Menu, picture** (all measures in dots of 640x360; one dot = 3 canvas units on 1920x1080):
- Take `Temp-MenuBG.png` away. One Image per layer of `samer/menu/layers/layers.json`, 680x380 dots = 2040x1140 units, centred, in the order given there. Scale 1, point filter, no compression. Files 1:1, never stretched to the screen.
- **Sway by itself:** `dx = 8 * sin(2 pi t / 24)`, `dy = 3 * sin(2 pi t / 12 + 1)`, t in real seconds (unscaled time). Each layer stands at `-dx * move, -dy * move`; `move` per layer: sky 0, far .15, king_light .2, mid .5, near 1, hero 1. near and hero must always have the same offset, he stands on the skull.
- Round each offset to whole SCREEN pixels, not to whole dots: at this slow speed whole dots would jerk.
- Optional, mouse or right stick: add up to 6 dots sideways and 3 up and down, followed softly in about .4 s. Together never more than 20 and 10, or the edge shows.
- **Pictures that change:** hero 4 x .14 s, king_light 3 x .45 s, in a circle.
- **Ash:** three tiled sheets of 320x180, orders 15, 35, 55, over the whole screen. Fall 5, 10, 18 dots a second, drift to the left 2, 5, 9. In whole dots. They take no part in the sway.

**Menu, words** (stand still, they never sway):
- `title.png` 211x36, upper left corner (215, 52).
- Five buttons 164x24, left edge 238, upper edges 151, 184, 218, 251, 284. Word centred on x 320, its capitals begin 6 below the upper edge. Skull `mark_0/1`, 180 ms each, its left edge 21 left of the word, 4 below the upper edge.
- Exactly one button is chosen at all times, `Continue` at the start (`New Game` if there is no save, then `Continue` is disabled). Mouse over a button chooses it, so mouse and gamepad never light two. The change is at once, no fading.
- Pressed: plate `pressed`, word 1 dot lower, for 90 ms, then act.
- The same buttons and the frame serve the pause panel: frame 240x192 from (200, 84); heading in `letters_big`, centred on x 320, capitals from y 104; `rule` at (260, 132); buttons at 150, 184, 218. See `dima/letters/real3_before_after.png`.

# Tenth delivery: the town after round 4, settled with كريم, 2027-01-02
Composed on the newcomer's screens, not yet seen in Unity. See `samer/Town_end/look.png`.
- **Shop square on the map (code):** there is no shop in the town. The square stands on the rope to the Street (35, 13), because `MapBaker` marks every `SceneDoor` as a shop, and `RopeWay` is one. A `RopeWay` gets the mark `Door` (way out), drawn only once its event (`town_rope`) has been seen: `MapUI` draws doors even in the dark, so it needs that check. `Shop` only for a `SceneDoor` whose `sceneToLoad` is `Shop`. Bake the map again.
- **Boarded doors, only replace:** `samer/Town/house_wicker.png`, `market.png`, same names and sizes. Rule for the town: a curtain or a light only where he can enter or someone answers.
- **The one who fell** (`samer/Town_end/fallen_0, fallen_1`, 700 ms each, `place.json`): lower left corner (122.625, 7.5), in front of `upright_125`, behind him, no collider, no prompt. `town_after.py` copies only `samer/Town`, so add this folder and the piece there.
- **15 sparks** on the lower net between x 121.1 and 122.6, taken once (`town_money_3`).

# Eleventh delivery: the wick and the dry brush, for part (i) of `Design/04_hook.md`, 2027-01-02
**Goes in together with the tongue of fire, NOT before, and not in the next build** (كريم). Composed on real screens, not seen in Unity.
- **Wick on the life bar** (`dima/life/Wick.png`, `.json`; see `wick_look.png`, `wick.gif`): takes the place of the notch at 33 %. Mark at dot (58, 13) of the screen, for today's bar and for the later ember bar. Life above: `cold`. The pictures `near_0, near_1` are NOT used (كريم): only cold and burning. Falls to the mark or below: `catch` once, then `burn` in a circle. Healed above it: `out` once, then `cold`.
- `catch` starts in the same frame in which his own flame jumps, with one shared sound, `FlameUp`; `out` goes with `FlameDown` (يزن). Alone it is hardly seen by someone who looks at the hero: ديما and نور both say so.
- **Dry brush** (`samer/brush/`, places and times in `brush.json`; see `look.png`, `brush.gif`): `brush_cold` lies there until a burning blow or the tongue touches it. Then hide it and show the three tufts, the struck side first, 150 ms apart; `burnt_2` stays, also after coming back to the scene. Hurts nobody, stops nobody. 1.86 s. Needs the swords at x 160.5 (seventh delivery).

# Look at `real_screens_4`, 2027-01-02: no new pictures needed
- **Weaver and Kiwi in the game are still the OLD, purple sheets.** `Assets/Sprites/Pixel/Foes/Weaver.png`, `Kiwi.png` differ from `Docs/Studio/Animation/foes/<name>/<name>.png` (يزن's masters); `step2/apply.py` copies only Scavenger and Pegion. Put both in with their json and clips.
- **One prompt at a time:** at the first altar "Light the fire" and "Hold to heal" stand one above the other. Show the healing hint only when no E prompt is open.
- Good as they are: shop, Trade sign, menu picture, boarded huts, the fallen bird, moon, bird house, map without the false shop.

# Twelfth delivery, FIRST IN LINE: the lift of the town, 2027-01-02
Belongs to "The lift" and "Right end" in `Design/01_maps.md` (c). Composed on a real screen, not yet seen in Unity. See `samer/lift/look2.png`: he walks in, strikes, the rope is cut, it goes up. Sizes, lower left corners while it waits at y 14.5, and orders: `samer/lift/lift.json`. Everything of it is drawn behind the hero.
- **Left basket:** `lift_basket` (52x28) for `basket_open`, `lift_hooks_0..2` (lamp, .18 / .12 / .15 s in a circle) for `basket_hooks`, `lift_rope` (tiled upward) for `rope`. Collider and standing line as they are; the picture is only wider than the collider.
- **Knot:** `lift_knot_tied`, `lift_knot_loose`, turning point top middle (79.9, 16.4). Picture and box are a CHILD of the left basket and rise with it: it is wound round the basket's post. Otherwise a loose knot hangs in the air.
- **Rope to the net:** `hold_tight` / `hold_slack`, 40x104, corner (78.6625, 7.6375), stays below. Changes in the same frame as the knot, back to tight when the knot is tied again.
- **Right basket:** `right_basket` (40x22, grey, worn) for `basket_open`; its hooks, its rope and the jar stay. It moves at x 82.4, clear of the knot.
- **Take away** the old rope from above at x 80.5 (the knot's ROPES entry) and the old knot picture there.
- **Boards:** `samer/Town/tray.png` is replaced, same size and standing line, in all places. `samer/lift/tray_b.png` is a second version: use it in every other place.
- **Out again:** the fallen bird and its sparks (tenth delivery). Upright nets as `town_after.py` builds them, with كريم's new lines.

# Lift, correction after the real screens, 2027-01-02
All else of the lift: yes, as built. Only the clamp of the rope floated 9 dots over the net. `hold_tight`, `hold_slack` are new, **40x118** (14 dots longer), lower left corner **(78.6625, 6.7625)**. Nothing else changes.

# Look at `Test/tongue`, and "who hit me?", 2027-01-02
- **Tongue, wick, dry brush: yes, as meant.** The pictures `f1_001`, `br_000`, `br_003` still show the old flat bar on the ground; one real picture of the new small flames is wanted.
- **Who hit me (settled with كريم: one answer for all places, no orange):** for the .12 s the foe is drawn in two colours only. Ink `0e0b12` everywhere, bone `e8dcc0` on its one-dot edge and on its own bright dots (beak, skull, ribs), so the drawing is not lost. In front of everything as now. Left the orange, right the new one: `samer/who/look.png`.
- In `Foe.shader`, for the blow line (colours here are linear, as `half3(1, 0.195, 0.045)` was). NOT compiled or run by us, only the picture is tested:
  `half light = dot(own.rgb, half3(0.3, 0.59, 0.11));`
  `half rim = step(0.5, EdgeAt(input.uv, a, 3.0));` (`Edge` with its width as an argument: 3 pixels at 1080 lines are one dot; `a` is the alpha it reads today)
  `half3 mark = lerp(half3(0.0044, 0.0033, 0.006), half3(0.807, 0.716, 0.527), max(rim, step(0.3, light)));`
  `c.rgb = lerp(lerp(c.rgb, mark, _BlowAmount), 1, _FlashAmount);`
  and in `BlowMark.cs` `Strong = 1`. Leave `own` as it is, without the lamp.
- **Card of the new power (`card.png`):** the "A D walk" prompt shines through behind its line. Hide prompts while a card is open.

# Thirteenth delivery: after round 8, 2027-01-02
Agreed with كريم; his numbers are in `Design/`. Composed on real screens, not seen in Unity. The gap beside the lift comes FIRST.

**1. Beside the lift** (`samer/lift/look4.png`, places in `lift.json`)
- Bottom: `lift_fence` (18x78, corner (79.7375, 14.325)) with `lift_fence_rope`, 2x16, tiled upward from (80.2375, 19.2) to y 34. Order 1, behind knot and basket. Stands still when the basket goes up. Solid x 80.3, y 14.5 to 18.5.
- Top: bridge (80.2, 34) to (84.5, 34), existing `strip_bridge`. The counterweight is only a picture now and looked like a pot standing on that bridge: use `right_basket_far`, `jar_far`, `basket_hooks_far`, `rope_far` for `right_basket`, `jar`, `basket_hooks`, `rope` of the RIGHT side, all the way, order -3, no collider.

**2. The knot asks to be struck** (`samer/lift/look3.png`, `lift_strain.gif`; times in `lift.json`)
- `lift_knot_tied` and `lift_hooks_0..2` are new (old cut, sword scars): copy them again. He steps in: `lift_knot_strain_0`; .5 s: `_1`; 2.0 s: `_2`; 3.5 s: `_3`, then `_3` and `_3b` in turn. Steps out: `tied`.
- With each strain `hold_strain_0/1` in turn for .6 s, and fibres `lift_fibre_0..2`.
- Sign with the ATTACK key at (82.79, 15.23), after 2 s in the basket or at once when he presses E there; the key only, no word (كريم). Gone for good once he has cut it. E must do nothing else.
- In `st_005` the knot stands 2 dots left of its rope: top middle of the knot belongs at (79.9125, 16.3875).

**3. Life bar:** `dima/life/Wick.png` is a small sword now, iron above a third, ablaze below. Same json, same places: only replace.

**4. Fire hurts more** (`dima/burnhit/`, `look.png`, `burnhit.gif`; marks and times in the json files)
- BLADE while burning: `burst` once at the wound, `burst_0` held through the hit pause, flipped for a blow to the left; then two `onfoe` on chest and back for .6 s, then `onfoe_end`.
- TONGUE: `burst_small` and one `onfoe`. Not burning: as now. The white flash stays in both.
- Who dies by a burning blow goes to cinders (`dima/life/Cinders`, rules in the trial section above): brought forward by كريم. Not for bosses.

**5. Who hit me:** the HERO turns ink and bone in the same .12 s as the foe, only his flame keeps its colour. Two figures together cannot be taken for a warning.

**6. Feeding vulture:** the clip exists, `feed_0..2` and `rise_0..3` in يزن's Scavenger sheet. `samer/carrion/carrion.png` (30x13) lies before it, left edge 15 dots in front of its feet, mirrored with it, behind it.

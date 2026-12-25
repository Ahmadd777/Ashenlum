# Why our pixel picture looks worse (2026-12-25)

**No new video was watched for this page.** The browser tools were missing in this session and no frames of other games are on disk. So:
*seen* = measured today, by script or on an enlarged cut-out, in our 42 pictures (`Temp/foes`) and our sheets. *noted* = a number an earlier team took from video; video and second stand in
`pixel_picture.md` (P) or `art.md` (A). *guess* = nobody measured it. An empty cell (-) means not measured.
The pictures are 2560x1440, so **one dot is 4 screen pixels in them, not 3**. Brightness is 0 black to 100 white. "Hero" as a measure = his body without flame.

**Verdict: do not ship.** The three worst: figures made of tiny specks (gap 1), figures as dark as the wall behind them (gap 2), light that lights nothing (gap 3).

## 1. The table

| Game | Hero body, share of height | with hat or flame | Ordinary enemy, in heroes | Boss, in heroes | Ledge edge: brightness, step above the air | Unrest of the screen |
| --- | --- | --- | --- | --- | --- | --- |
| **Ours (seen)** | **12-13 % (43-46 dots)** | **14.4 % (52 dots)** | **small 0.6-0.8, middle 1.2-1.4, heavy 1.4-1.7, witch 2.8** | - | **76-87, step 40-64 (dark regions)** | **1.4** |
| Hollow Knight | about 10 % (noted A) | - | - | - | - | 2.0 (noted A) |
| Silksong | about 15 % (noted A) | - | - | - | - | 1.4 (noted A) |
| Moonscars | 10-11 % (noted P) | - | - | 3.5 (noted P) | 20, step 15-17 (noted P) | 1.4 (noted A) |
| Blasphemous 2 | - | 17-19 % (noted P) | - | 3 (noted P) | 33, step 22 (noted P) | 1.7 (noted A) |
| The Last Faith | 14-17 % (noted P) | - | - | 1-2.5 (noted P) | 25, step 10 (noted P) | - |
| Owlboy | 10 % (noted P) | - | - | - | 57, step 17-22 (noted P) | - |
| Dead Cells | 15 % (noted P) | - | - | 1.2-2 (noted P) | 44, step 19 (noted P) | 1.6 (noted A) |
| Animal Well | about 5 % (noted P) | - | - | - | 42-78, step 23-59 (noted P) | - |
| Rain World | about 5 % (noted P) | - | - | - | - | - |
| Death's Gambit (extra) | 14 % (noted P) | - | - | 2.5 (noted P) | - | - |
| Celeste, a second extra | - | - | - | - | - | - |

Measured only for ours (seen), so there is nothing to compare yet:
- Air over his head: 1.7 heroes (`CinderWorks cinder_grub__1`) to 4.4 (`Start_Harpy_0`), elsewhere open to the top of the view.
- The view is 12 hero widths wide, because cloak and blade make him 52 dots wide. He fills a **square of 52 x 52**.
- Ledge edge 4 dots (0.09 heroes), hanging platforms 14-16 dots (0.3 heroes).
- Quiet part of the picture (blocks of 8 x 8 dots with almost no difference inside): 63 % on average, 51 to 84.
- Whole-screen middle: five dark regions 15-21. Mirror Lake 50, Right 54, Spires 74: these three break rule 4 of `art.md` (5-15).

What it says: **our picture is not too busy.** Its unrest is as low as theirs. It is empty where it is quiet and speckled where it matters.

## 2. The verdict on size

By height alone he is not too big: 12-13 % lies between Moonscars (10-11) and Dead Cells (15). He **looks** big for four reasons, all seen:
1. He is drawn bigger than he is. His box in the physics is 2.18 units = **35 dots**; the drawing is 43-46 plus flame.
2. Skull and flame are 18 of 52 dots, a third of him. With cloak and blade he is as wide as he is tall.
3. Most upright enemies are 56-79 dots, and the archive lamps are 63. Little stands beside him that is small enough to give a scale.
4. Big plain rooms with one figure in the middle read like a close-up (guess).

| | Today, dots | New, dots | In new heroes |
| --- | --- | --- | --- |
| Hero body / with flame / width with cloak and blade | 43-46 / 52 / 52 | **36 / 42 / 38** | 1 |
| Small (bat 27, pigeon 30, kiwi 26, moth 37) | 26-37 | 20-26 | 0.55-0.7 |
| Middle (archivist 64, crane 57, drowned knight 56-60) | 56-64 | 38-46 | 1.05-1.3 |
| Grub, height x length | 33 x 102 | 26 x 70 | 0.7 x 1.9 |
| Heavy, one in a view (golem 66, sentinel 63, harpy 79) | 63-79 | 58-64 | 1.6-1.8 |
| Witch | 127 | 64, or keep her size and make her a boss | 1.8 |
| Boss | not in these pictures | 110-160, in a wide shape | 3-4.5 |

- Why 36: it fits his physical box, so no room and no jump changes. It is 10 % of the height, where Hollow Knight, Moonscars and Owlboy stand (noted). Below 10 % are the games about being lost.
- Golem and sentinel keep their size and become heavy by themselves. **640x360 stays**; no number here speaks against it.
- Redraw, do not shrink: his drawing is already specks of 2 dots (gap 1). Enemy hit boxes must change with the pictures. Look at the reach of the blade again.
- **How sure:** the choice of 36 is a guess built on one video per game, read by eye. First put a 36 and a 46 hero into the same room picture and show both to Ahmad on his phone. Redraw 17 enemies only after that.

## 3. The ten gaps, worst first

"They" is noted in P or A, or marked guess.

**1. Figures are shaded tubes, not clusters.** `Right_Witch_0`, `Start_Harpy_0`, the statue in `mire_gulper__0`. Seen: the standing hero has 259 patches of colour in 925 dots, the middle patch is 2 dots, a quarter of him is specks of 1-2 dots, 31-33 colours.
Every feather, arm and leg has its own light stripe. They: a few big flat patches, detail only on face and weapon (guess).
*Change, in `puppet.py`:* light the whole outline as one body (0.7) and the single bone only a little (0.3); 3 tones a part, a fourth only on skull and blade; merge every patch under 5 dots into its neighbour; at most 16 colours a figure; feathers only as 5-7 uneven tufts on the outline, flat inside.

**2. Bodies are as dark as the wall, and as each other.** `Start_Harpy_0`, `Start_Pegion_1`, `cinder_bat_b_1`, `mire_moth__0`. Seen through the mask: in the dark regions every one of 10 enemies lies only 1-13 from what is round it; rule 3 asks for 20. Hero, kiwi and harpy all have the middle 19 and the same blue grey.
His skull is fine (40-48 ahead), his body is lost (3-10). Mirror Lake, Right and Spires are better (17-67 apart). They: bodies brightest, or black in fog (A).
*Change:* air behind the walking band 32-36, smooth, from the floor to 70 dots above it. Hero's cloak down to 6-10 with a 1-dot edge of 55 on the lamp side only. Enemies' middle 50-58 in bone and dirty feather (`#5E5E5D` to `#B8B0A2`). No enemy may use the hero's cloak colours.

**3. Light lights nothing.** `ascent_wraith__1`: the ledge under the burning lamp is 90, away from it 87. `cinder_bat_a_0`: lava of 46 lifts the wall above it by 6. The hero's flame throws no light. They: cones and beams from lamps (B2), fire that lights the floor (DC), in P.
*Change:* each fire gets a pool on the floor in 3 flat steps, 24, 48 and 72 dots wide, +20, +12, +6, and the same in the air. Lava: +25 at its edge fading over 60 dots, orange on the side walls of the pit. Hero's flame: +10 within 32 dots. Lit things one side warm.

**4. The ledge edge is a ruled white line.** Every picture. Seen: brightness 76-87 in dark regions, up to 99 in Spires, 4 dots, straight and unbroken. It is brighter than any body. They: 20-57, a step of 10-22 (P; only Animal Well is brighter).
*Change:* 50-55 in the light, 35-40 outside it. 2 dots thick. Broken every 20-45 dots by a chip, a 1-dot step, a heap of ash or a tuft. This corrects "good: as clear as the best" in P section 2: it is too much.

**5. Nobody stands on the ground.** Seen: the edge has the same brightness under his feet and beside them, so there is no shadow in the four regions measured. The kiwi stands 5 dots inside the floor (`Start_Kiwi_0`). Harpy 20 and witch 14 inside, but both sheets were made again after the pictures.
*Change:* a contact shadow in the two upper rows of the ledge at half brightness, 3 dots wider than the feet, narrower when he is in the air. The lowest dot of the foot is the anchor of every sheet. A tuft or a little ash over the toes.

**6. Platforms are one stamp.** `Start_CeilingShooter_0`: five platforms, each 64 dots wide, held by nothing, each with the same cone of fog behind it, cut off in a straight line at the height of the board. Thorns in `Start_Kiwi_0` repeat every 64 dots.
They: long slabs with broken ends and brackets, no visible repeat (P 4). *Change:* three widths (40, 72, 112); three builds (stump of a wall, hung on two chains that reach the ceiling, root out of the rock); two of three touch a wall or hang from something; no fog cones; thorns in 4 clumps of different height with gaps.

**7. Solid ground is a picture frame.** `spires_kite__0`, `cinder_bat_b_0`, `mire_gulper__0`: three darker rectangles inside each other, so a block looks like a doorway one could enter. They: nearly flat inside, only the ragged outline drawn (DC, MS in P 4).
*Change:* drawn stone 8-18 dots deep, uneven, then **one** flat dark, no rings. Two or three big things cross it: a crack, a root, a fallen beam.

**8. No depth.** `Start_Pegion_0`, `spires_kite__0`, `cinder_golem__1`: cut-out paper shapes with the same hard edge at every distance; grey smears beside the blocks in Spires; nothing overlaps the stage. They: one big mass behind, farther is paler with fewer colours (P 3, A rule 6).
*Change:* far sheet 2 tones, middle sheet 3, 8 brighter for each step back; one landmark in a room, off the middle, larger than half the view; a bank of fog between two sheets; one low black thing in front in a corner, under 18 dots. Shadow of the blocks only in the region's own dark colour and at most 6 dots wide.

**9. The bar.** Every picture. Seen: 184 dots long (29 % of the width), 7 thick, brightness 90-100, and a blank white square of 100. In the usual picture 58 % of all very bright dots are in this strip. This strip and the words on the screen are the only things off the grid (soft letters "M MAP").
They: 12-16 % of the width (P 6). Asked for in P (fault 9) and `PIXEL_PLAN.md` (fault 5), still not done. *Change:* 88 x 4 dots, `#A89C86`, end marks 1 dot; the white square gone (it looks like an image without a picture: guess); letters in dots; the MAP hint only until it was used once.

**10. Rooms are empty, and the few things are as big as he is.** `Start_Harpy_0`, `ascent_wraith__0`, `archive_heron__0`: jars, rocks, lamps in one row, all standing free on the line. The lamp is 63 dots, he is 52. The witch wears a storybook hat, which breaks table C of `art.md` (a job as fancy dress).
*Change:* lamps 34, jars 8-14, books 4-6, candles 7. Groups of one big, two middle, five small that overlap; one group in a view, at the foot of a wall, the other two thirds of the floor free. One trace of what happened in each room, dim and behind.

Already cured since the pictures, needs a new picture to be sure: the straight cut through the sky at the middle of the screen (Mirror Lake, Spires), commit 7486f39.

## 4. What a phone shows first

I made nine pictures 160 dots wide and grey. In most of them the bar is the strongest shape; in Mirror Lake and Spires it is the moon (99, should be 75 at most). In three (`Start_Harpy_0`, `archive_wraith__1`, `spires_kite__0`) hero and enemy are one lump. The kiwi looks like one more stone. (This is a rehearsal: only a stranger can pass it.)

1. **Figures smaller, calm and apart from the wall** (gaps 1, 2 and the new size). 2. **Fire that lights floor and wall, and a ledge edge that is dim outside it** (3, 4). 3. **The bar at half the length and a third darker, no white square** (9). The bar is also the cheapest.

Do these in **one** room, `Start` with the kiwi, and measure again: enemy 20 apart, middle patch of the hero 6 dots or more, edge under 55, before any other region is touched.

## 5. Not checked

- Everything marked "-": ordinary enemy sizes, air, floor and quiet part in other games; Celeste and a second extra game at all. All "noted" numbers are one video a game, good to 1-2 points.
- How the others draw clusters, outlines and contact shadows: written from general knowledge of the craft, not measured. The first thing to watch when a browser is there.
- Movement, sound, the state of the game after commit 7486f39, and whether a stranger finds hero and way out.

## 6. Watched afterwards in the browser (2026-12-25 17:01-17:05Z, by the director)

Read by eye off stills, give or take a point. Videos (youtube.com/watch?v=): Moonscars m5X2-Nhf3R4 (900, 1700, 2100, 2500), Hollow Knight PYINIXlZWGk (600, 900, 1500, 2400), Blasphemous 2 woAoZgqa26o (1100, 1900, 2700).

| | Hero, share of height | Beside him | What makes the picture |
| --- | --- | --- | --- |
| Moonscars | about 13 % | same height | nearly black room, figures the brightest things in it |
| Hollow Knight | 11-12 % with horns, about 8 % without | the shaman 1.3 | black uneven masses at all four edges, one pool of light behind the hero |
| Blasphemous 2 | 19 % with hat, about 12 % without | same height | columns, arches, bricks in HIS size |

1. **The floor is not a line.** It is a walking surface seen a little from above, about 8 dots deep, then one lit front edge, then block faces of about 8 dots, then dark. The feet stand in the middle of the surface (B2 1100; MS 900: even deeper).
2. **The shadow under the feet** is a hard black oval, as wide as the body and 3-4 dots thick (MS 2100); in B2 a darker patch of the floor.
3. **A figure is three or four big patches, each of its own colour**: MS white hair, dark red dress, pale blade. B2 green iron, brown hood, red sash, violet cloth. The room behind is one hue and darker.
4. **Share of the height is not what makes a hero look big.** B2's is bigger than ours. He looks right because the room is built for him: door, column, brick, ladder. Ours stands alone in a big plain space and is the only thing with detail.
5. **The picture has an edge.** HK lets black stone and leaves grow in from every side; the light is in one place. Ours is equally visible into every corner.
6. **Every room says where it is**: a shell for a house, a bench, poles with skulls (HK 600); a man bound to a post (B2 2700).


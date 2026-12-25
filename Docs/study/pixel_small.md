# Small figures (2026-12-25)

The hero is 32 dots with his flame, 9 % of the screen. Tool: `Tools/art/pixel/small.py`. Pictures: `Temp/shots/small_methods.png`, `small_rounds.png`, `small_final.png`, `small_scene.png`.
Drawn and shown as stills in a mock-up. **Not tried yet: any movement, and Unity.**

## A. What was wrong with ours
Measured on the standing hero (`count` in `small.py`, a piece is a patch of one colour): 31 colours in 129 pieces, 51 of them under three dots. Now 15 colours, 42 pieces, 20 under three.
1. **The kit shades every bone from dark to light**, so a limb is four strips side by side. That is banding, and it says "tube".
2. **Nobody decides about a dot.** Shrinking does, so folds and feathers turn into crumbs.
3. **His outline was a cone on a cone**, and the flame a party hat.
4. **Everybody wore the same blue.** Hero and harpy ran into one lump.

## B. What was learned, and where to see it
*Heard* or *seen* with the second. AY = Adam C Younis, BG = Brandon James Greer.

| Lesson | From | In our picture |
| --- | --- | --- |
| How big: 10 % of the height in Celeste, 12 % Eagle Island, 14 % Insignia and Momodora, 16 % Sonic | AY, [scale](https://www.youtube.com/watch?v=Gwrpw1YtuGo) 217, 362, 454-501, 534, heard | hero 9 %, he was 15 % with his flame |
| Dark, lighter, lighter, lighter, four dots in a row, is banding and only noise | same, 1083-1099, heard | no cloth steps through all its tones; the edge lies hard on the body |
| Outline first. Gaps in it tell the parts apart | AY, [engaging sprites](https://www.youtube.com/watch?v=mdoycEGHye0) 62-108, 838-854, heard | the air between the harpy's arm and her belly; the hero's legs |
| One colour until it cannot get better, then a second, then a third | same, 871-886, heard | round 1 to 8 in `small_rounds.png` |
| Two bright dots in the eye make a somebody | same, 1691-1706, heard | one amber dot in a black socket; red for beasts |
| Most dots in one middle tone, very few in the darkest and the lightest | AY, [light](https://www.youtube.com/watch?v=u7v4uEDwW9o) 276-326, heard | `d` is the body, `l` only the back edge |
| A tone in between makes an edge round, leaving it out makes it hard | same, 407-454, heard | blade: pale straight on black |
| Flat colours, pieces of dots, no detail in the hand | The Game Kitchen, [Blasphemous 2](https://www.youtube.com/watch?v=v2nMNzCX8o8) 128-143, heard | his hand is seven dots, two tones |
| Dark cloth in few tones, lights as big patches, the hem as dark strokes | The Game Kitchen, [Acolyte](https://www.youtube.com/watch?v=yS3whb9kNZY) 10, 135, seen | the witch's robe |
| Must be readable in two tones; cut-outs do it. Then one grey for each part | BG, [workflow](https://www.youtube.com/watch?v=2kqOUWjYbHg) 219-250, 295-311, heard | skull light, cape middle, body dark |
| Push shadow and light apart in hue; draw on a neutral ground | same, 433-466, 527, heard | shadows violet, edges cyan or ash |
| A line has even steps: 2, 2, 2, never 2, 1, 3 | MortMort, [mistakes](https://www.youtube.com/watch?v=gW1G_FLsuEs) 158-190, heard | blade: 2 to the right, 1 down; in the blow 4 and 1 |
| One dot makes a point sharp | same, 411-426, heard | tip of the beak, claws |
| Loose dots are noise | Cotufa, [clusters](https://www.youtube.com/watch?v=lbBH2vuGY34) 36, 90, seen | the only loose dots are sparks of the flame |
| Smear the weapon, not the body | AY, [attack](https://www.youtube.com/watch?v=nJbzBSVy1u0) 1668-1700, heard | three flat pieces, widest at the blade |
| Far limbs get their own darker colour; what is hidden is left out | AY, [run](https://www.youtube.com/watch?v=LPBvrdJ_1a8) 1500, seen; [Slynyrd 64](https://www.slynyrd.com/blog/2026/9/25/pixelblog-64-ninja-platformer), read | far foot `H`, near foot `h` |

## C. Three ways, one chosen
- **a, our kit made smaller:** still a cone with a hat, eye and hand become mush. 24 colours in 32 dots.
- **b, flat shapes:** reads at once and is quick, but slants break. The blade turns into dashes, the socket crumbles.
- **c, dot by dot in a table of letters: chosen.** The same flat shapes, only every edge is meant. Correcting is changing one letter.

Eight rounds of the hero: 1 tent with a dashed blade. 2 toy eye, penguin body. 3 legs and gap found, beak of a toucan. 4 second beak, narrow eye, feathers like sticks. 5 eye right, ruff full of holes.
6 one clean cape, but a hunchback. 7 the cloak sweeps back. 8 slimmer, quiet hem.

## D. Recipe for the others
1. **Height:** old one times 0.58, rounded to even. Guess: SparkBat 16, Gloommoth 18, Pegion 20, GaleKite 28, FurnaceGrub 32, CeilingShooter 34, GlassCrane 40, Scavenger 42, StoneSentinel and InkWraith 46, DrownedKnight, BellowsGolem and Archivist 48, Gulper 50.
2. **One word for the outline** (harpy: arms). Fill it with `d` only, look at 1x. Not told apart from the others: start again.
3. **Four cloth letters** in `PAL`: `k` 4 % bright, `d` 11, `m` 24, `l` 55, dark towards violet, one hue for each creature and never the hero's blue. Bone, legs and fire stay as they are.
4. **`m`** where it faces up and back, as one patch. **`k`** under arm, belly and wing, as one patch. **`l`** one dot wide on the back edge only. Two or three folds, each of another length.
5. **Then the dots that mean something:** eye, claw, tip of the beak, one light of a lamp (`v` on the witch's brim and sleeve comes from her staff).
6. `py -3 small.py Name` shows it big with a ruler and at 4x, 2x, 1x on three grounds. Write down what is wrong, change letters, three rounds at least.
7. **Moves:** skull, hand and foot are stamps that never change size; the body table is drawn anew for each strong pose. All of today's pictures are 248 for the enemies and 67 for the hero, so draw fewer: strong poses, held longer.

## E. Not good yet
- Hero, harpy and witch share one cream beak. Only outline and flame keep them apart.
- On the darkest ground his front is lost; he needs the fog behind him.
- The harpy's far arm is thin and its hand is a knot. The witch is still the witch of the fairy tale, for an adult game her hat is too neat.
- Vases, mushroom and skulls keep the old size and look huge beside him. Hit boxes, reach of the blade and jump were not touched.

## F. Movement
Tool: `Tools/art/pixel/small_hero.py`, 72 pictures as letter tables, the same 72 again for near death. Shown in `Temp/small_hero/` (`film.gif`, `all.png`). **Judged by strips only: not in Unity yet, no person has seen it move.**

**What worked**
- Outline of a pose first by a throw-away script (limbs of fixed length, cloak as a polygon), frozen into letters, then corrected by hand. All flames but the small standing one began as a formula too.
- Skull, flame, chest light and arc are stamps. Five skulls (level, up, down, open, thrown back) do more for a pose than anything in the body.
- Filled black, the strong pose of every move is told apart from the others. Being hit is the only one with the beak to the sky, both feet off the floor and the cloak before him.
- Cloak in two sheets that wave one after the other; brown shins, near leg with a lit thigh, far leg black and maroon.
- The big chest light throws two rings on the cloth (`s`, `H`), only on cloth.

**Numbers**
- Run: **88 dots a round**, 11 a picture, 50 ms at 13.8 units a second. Each foot stands for three pictures, then one picture in the air; soles compared by `feet()`, none slides. `PixelHero.Stride` must become 88.
- Blow: lands on picture 2. Arc full 70 ms, thin 35, slivers 35, gone at 140; held 110, back 60. Feet stand still from the hit to the end of the hold.
- Reach from the foot point: ahead 39 (both blows), up 49, down 9 under the feet and 34 ahead.
- Standing: 940 ms a breath. Chest, blade and skull one dot, the skull one picture late, back one dot wider, hem up to two.
- Near death: the flame reaches 9 to 14 dots further than the small one when he stands, 4 to 12 in the other moves; loose sparks fly beyond that.

**Not good yet**
- If he strikes while running, the lunge slides over the ground. A blow with running legs is missing.
- The run has the same skull and arm for both steps. Dash pictures 1 and 2 differ only in flame and hem, and the blade covers a foot there.
- In the fall and the blow downwards the skull sits loosely on the neck. The open beak of the kneel is hard to see at 1x.
- No dust at start, landing and dash, no turning picture, no heavy blow.
- `wall` looks away from the wall, which stands at x = 8 on his right: check it against the turn in the game.

# Art school (2026-12-25)

> The way we draw is now pixel art: `pixel.md`. The lessons here on light, fog and what must stay bright still hold.

Question of the night: how dark is a dark game really, and what does it keep bright?
Marks: *seen* (picture or number from the footage), *heard* (what the person says), *read* (article), "guess" (nobody checked).

## In one breath

1. Our darkness is not the fault. Darkest Dungeon, Inside and Moonscars are as black as we are, and everyone can read them.
2. The fault is that **our walls shout and our hero whispers**. Round our hero the wall is brighter than he is, and restless at 8-12, where the 13 games are mostly at 1-4 (the worst, one place in Hollow Knight, 6.5).
3. Their plan is always the same three steps: **ground black and quiet, air dim and smooth, bodies brightest (or, in fog, blackest).** We have it upside down.

## A. The measurements

Taken with `look`/`body`, the same arithmetic as `values()` in `Tools/watch/watch.js`; ours with `Tools/art/study_values.py`. 0 is black, 100 white, on the screen's own scale.
Ordinary play only: menus, talk boxes, films and adverts left out. One no-commentary video per game, pictures spread evenly over it, so nothing was picked for its beauty.

### The whole screen (middle value of all pictures)

| Game (video) | Pictures | Middle | Brightest tenth starts at | Nearly black (under 8) | Restlessness |
| --- | --- | --- | --- | --- | --- |
| Dead Cells (fpCX5TzsGQU) | 10 | 15 | 48 | 3% | 1.6 |
| Limbo (8Vs1VWlmNdM) | 16 | 14 | 50 | 41% | 0.6 |
| Blasphemous (CKpLsU7P4l4) | 14 | 13 | 29 | 24% | 1.6 |
| Hollow Knight (G1atkq4C1KU) | 11 | 9 | 39 | 46% | 2.0 |
| Ender Lilies (c-ic-180oTM) | 14 | 9 | 22 | 45% | 1.4 |
| Blasphemous 2 (EwIcJeZXSU0) | 15 | 9 | 21 | 46% | 1.7 |
| Nine Sols (B6I_IsdxRko) | 9 | 7 | 27 | 53% | 2.3 |
| Salt and Sanctuary (ld6lZVOm2XA) | 14 | 7 | 25 | 55% | 1.4 |
| Silksong (RKoR3OGUzZM) | 15 | 7 | 26 | 55% | 1.4 |
| Inside (fYQh1RBdhsk) | 16 | 3 | 12 | 78% | 0.5 |
| Grime (mttP9LHz_KM) | 14 | 3 | 22 | 62% | 1.4 |
| Darkest Dungeon (l51I0wS_hlQ) | 13 | 3 | 17 | 73% | 2.5 |
| Moonscars (m5X2-Nhf3R4) | 10 | 3 | 14 | 76% | 1.4 |
| **Ashenlum now (all of `Temp/tour`)** | 109 | **2** | **28** | **74%** | **3.1** |

*Restlessness*: how much a dot differs from its neighbours, averaged over the screen. A flat wall is 0. We squeezed our own pictures as hard as a bad video does and the number did not move, so it is not the video that makes theirs calm.

### The hero against what is round him

"Brightest tenth" = the lightest 10% of the dots in a tight box on the body, and in the ring round that box.

| Game | Hero's brightest tenth | Same for the ring round him | Hero ahead by | Restlessness of the ring |
| --- | --- | --- | --- | --- |
| Silksong (5 places) | 71-100 | 27-51 | **+35 to +67** | 1.8-3.1 |
| Ender Lilies (5) | 68-75 | 25-34 | **+34 to +50** | 1.4-3.0 |
| Nine Sols (5) | 66-77 | 25-42 | **+32 to +49** | 2.0-3.6 |
| Hollow Knight (6) | 68-99 | 35-69 | **+16 to +50** | 3.3-6.5 |
| Moonscars, lit room (2) | 33-75 | 9-39 | +24 to +36 | 1.7-5.9 |
| Grime (4) | 40-56 | 15-49 | +6 to +28 | 0.9-3.7 |
| Dead Cells (4) | 21-69 | 23-68 | -2 to +28, and a hero of another colour | 1.1-4.6 |
| Blasphemous 1 and 2 (11) | 22-40 | 14-41 | -9 to +15, held by red and a sharp hat | 1.1-3.7 |
| Inside (5) | 9-61 | 8-56 | -6 to +5: level, but the picture round him is almost still | 0.7-2.5 |
| Salt and Sanctuary (3) | 67-88 | 69-90 | level, a dark figure in light fog | 2.5-3.5 |
| Darkest Dungeon (2 heroes, 2 enemies) | 24-32 | 14-21 | +3 to +16 | 2.6-3.6 |
| Limbo, Moonscars in fog | hero 1-7 | air 45-80 | black on light, 40 to 70 apart | 0.6-2.5 |
| **Ashenlum (8)** | **62-78** | **74-99** | **-3 to -33** | **8-12** |

### What sits at which brightness

| | Solid ground and wall you cannot enter | Air beside the hero | Ground and air apart? |
| --- | --- | --- | --- |
| Hollow Knight | 0-4 | 25-44 | yes, always |
| Silksong | 0-5 | 7-29 | yes |
| Ender Lilies | 1-4 | 9-24 | yes |
| Grime | 0 | 6-19 | yes |
| Limbo | 0-1 | 38-80 | yes |
| Dead Cells | 4-14 | 16-52 | yes |
| Blasphemous 1 and 2 | 5-12, but with a lit stone edge | 5-23 | by the edge |
| **Ashenlum** | **2** | **12-75, jumping between 2 and 95 inside a hand's width** | the ground yes, the air is not air |

### What follows

- **We do not have to become a bright game.** A middle of 5 to 12 is normal. What a dark game needs is one calm, dim, *readable* step between black and light: air at about 15-30. We have almost only black (74%) and glare.
- **Dark games hide the unimportant, not the important.** Their 50-75% black is ground, ceiling and frame: places where nothing can happen. Ours is also enemies, gaps, ledges and the whole edge of the room.
- **Bright is a word that may be said once.** In their pictures the lightest thing beside the hero is the hero. In ours it is the scratched wall.
- Darkest Dungeon is as black and nearly as busy as we are, and gets away with it because nobody moves, the bodies are a third of the scene high, and the player has all the time in the world. We have a bird 8% of the screen high (without his flame) and half a second.
- Hero's height on the screen: Hollow Knight about 10%, Ender Lilies 15%, Silksong 15%, Blasphemous 17-20%, Limbo 13%. Ours 8% without the flame, 13% with it (*measured by hand on the pictures, give or take 1*).

### The same rooms before the ink and with it

`Docs/study/art_trial.jpg`: left before, middle now, right the old picture with **one tone curve** over it (no blur, no mask, nothing redrawn). Three rooms.

| | Middle | Nearly black | Restlessness, screen | Restlessness round the hero | Hero / ring, brightest tenth |
| --- | --- | --- | --- | --- | --- |
| Before the ink | 27-41 | 7-13% | 2.0-2.3 | 4-5 | 54-56 / 69-80 |
| Now | 2-6 | 53-74% | 3.2-4.8 | 11-12 | 75-80 / 83-94 |
| Old picture, one curve | 8-15 | 29-51% | 1.2 | 3 | 23-24 / 34-45 |

- Dark can be had for the price of a curve, and then every thing in the room still has a name. That is the whole distance between "dark" and "I see nothing".
- The curve does **not** cure the hero (still under his surroundings) and does **not** cure the drawing (still an owl in an apron). **We have two faults, not one: the ink hides, and what it hides is a children's drawing.**
- Not a clean test: between left and middle the hero and the lights were changed as well, the rooms are reduced pictures, and the right column never ran in Unity.

## B. Rules that can be checked

Measure with `py -3 Tools/art/study_values.py` (whole screen) and `--box picture.png x0,y0,x1,y1` (a body against its ring). Limits marked * are drawn by us from table A; no maker states them.

**Light and dark**
1. **Three groups, never mixed:** solid 1-8, air 15-40, bodies and what matters 55-100. Every dark of a lit thing stays darker than every light of a dark thing. (*heard* xcCJ2CU-bFw 62, 119-145; numbers*)
2. **The hero's lightest tenth is at least 25 above his ring**, or he is the black figure and the air is at least 25 above him.* Test it with the picture turned grey. (*heard* Dm24XyRPMwg 725-750, 1075)
3. **Every enemy's middle is at least 20 away from its ring's middle.*** Danger must be told at a glance. (*heard* Dm24XyRPMwg 230, 374-431)
4. **Whole-screen middle 5-15, black under 60%, no enemy, ledge edge, gap or way out inside the black.***
5. **The air is never pure black.** Hollow Knight's darks are a tinted dark, not zero. (*heard* lbntkG4X6pk 719-748, a fan's analysis)
6. **Far is lighter, softer, with less in it; near is dark and sharp.** Each plane back: about +8 lighter*, darks lifted first. (*heard* OvQ4X0bpZio 748; lbntkG4X6pk 227-255; RdN06E6Xn9E 259-290)
7. **One light per screen that is the brightest, and it stands where the player must look.** Yes or no. (*heard* lbntkG4X6pk 109-138, 658-690)
8. **Nothing without a use is brighter than the ledge edges:** not the frame, not the dust, not a sign.* If a thing shouts, turn the background down first, then the props, then touch the body. (*heard* Dm24XyRPMwg 1168-1230)

**Rest and unrest**
9. **Restlessness of the screen at most 2.5; of the ring round the hero at most 4.*** Detail belongs to the bodies. (*heard* Dm24XyRPMwg 459-491, 1010-1075)
10. **No pattern over the picture.** The makers of Inside say the eye forgives noise but not a pattern. (*heard* RdN06E6Xn9E 638-689)
11. **Three planes; only the middle one is the stage,** the others get a few marks. Two details that overlap: one goes black. (*heard* NaiGf8xm4Hs 114-200, 317-376, 458-516)

**Line and edge**
12. **At least three widths of line on one body:** thick away from the light and where parts meet, thin toward the light, **gone** where the light hits. No closed outline of one width. (*heard* GE7bWfPeYSI 27-53, 117-148; OvQ4X0bpZio 25-84)
13. **The sharpest edge on the screen is on the hero, the threat or the ledge.** The eye goes to the sharpest edge; edges with near values on both sides read as lost. (*heard* uySiJQWiXM8 396-421, 593, 730)
14. **Strokes only inside a body, along its form.** Straight crossed strokes make a thing look flat. (*heard* KCd5a07CxSU 271)
15. **Texture as broken groups of marks, not as symbols:** no two stones, feathers or gaps next to each other of the same size. More near, less far. (*heard* OvQ4X0bpZio 84-143, 395-451, 569-598)

**Birds**
16. **Count the body in heads.** Two heads long is a chick. Hero at least 3, anything that threatens at least 4*. (*heard* AmC5agJaveU 1017-1129; the 3 and 4 are ours)
17. **Eye small:** a plover's is about a quarter of the head's width and that is what makes it sweet. Hero at most 1/6, threat at most 1/8*. (*heard* AmC5agJaveU 728-854, 1160-1241)
18. **No round eye with a ring.** Birds of prey have a ridge of bone over the eye that cuts it off from above and throws a shadow; owls lack it. (*read, in search summaries only*: Raptor Center, poweredbybirds)
19. **Posture first, by the air behind the back**; eye and beak on one line; feet under the point of balance. (*heard* AmC5agJaveU 879-991, 1642, 1784-1814; N6zFa_nt21Y 2258-2350)
20. **Beak carves the face:** measure it against the head. Raven: long heavy bent beak with bristles, ragged throat feathers, wedge tail. (*heard* AmC5agJaveU 1268-1456; *read, summary only*: Cornell)
21. **Feathers wrap the body:** wide in the middle, closer at the edge, split and never mirrored. (*heard* P6QjocU17wU 66, 169, 194-256, a hobby teacher)
22. **Ten bodies, ten silhouettes.** Black shapes side by side must be told apart; different basic shapes do it fastest. (*heard* v6n9OYtaWZs 130-158, 389)

**Fear and sorrow**
23. **Fear is something nearly right:** real bones, one thing wrong. A stare without a blink over a scowl, a straight row over fangs. (*heard* nMhGT4CNH9I 86-141, 338-399)
24. **Blood gives disgust, not fear.** Skull, ribs and spine under the skin do more. (*heard* nMhGT4CNH9I 399-496)
25. **Leave a gap the player fills,** but only in what a thing *is*, never in *where* it is or what it will do. (first half *heard* k4ETK1C1KNs 833-908; second half ours)

## C. Childish or grown-up

| Looks like a children's drawing | Looks grown-up | Said where |
| --- | --- | --- |
| Head as big as the body | Body 3-5 heads long | Dm24XyRPMwg 1107-1168, AmC5agJaveU 728-854 |
| Big round eye, white or ringed | Small eye, cut off by the brow, sometimes only a glint | the same; rule 18 |
| One outline, same width, closed all round | Line that swells, breaks, and vanishes in the light | GE7bWfPeYSI 27-148, OvQ4X0bpZio 25-84 |
| Remembered signs: W for a feather, triangle for an icicle, circle for a cobble | Groups of uneven marks, a few drawn, the rest hinted | OvQ4X0bpZio 84-143, 569 |
| Equal sizes, equal gaps | One big, some middle, many small | OvQ4X0bpZio 395-451 |
| Mirrored front view, standing still | Weight on one leg, a bent back, seen from the side | P6QjocU17wU 169; AmC5agJaveU 879-991 |
| Smooth, clean, sharp corners on old things | Worn, chipped, uneven silhouette | OvQ4X0bpZio 25-84, 395 |
| A bird **wearing** a job: apron, glasses, witch's hat, crown | The job has changed the **body**: burnt wing, worn claw, bald neck | "guess", ours |
| Teeth, scowl, blood | Stillness, thinness, bone, something missing | nMhGT4CNH9I 338-496 |
| Everything shown equally clearly | One place finished, the rest left out | NaiGf8xm4Hs 458-516, 658-748 |

## D. Verdict on our game

**The ink effect goes.** `Assets/Shaders/Ink.shader` as a full-screen pass should not stay and cannot be tuned into the right thing: it sees only colours, so it cannot know wall from bird, and lays the same strokes over both.
It breaks rules 1, 2, 4, 9, 10, 13 and 14 at once. What it did right, keep: only fire has a colour, and the hero is found by his flame. Hatching may live on, **drawn into bodies by hand**, along the form.
In its place: one soft tone curve (see `art_trial.jpg`, right) and a flat tinted air behind the stage. *Not tried in Unity.*
The rule "everything else stays black" in the skill `ashenlum-dark` has to go too, or the next artist rebuilds the same fault.

`art_squint.jpg` shows four pictures small, and beside them grey and blurred: in none does the hero stand out as a shape, nor the king or the stork. In `BossFinish_5` the light on the wall shows roughly where he is; in colour the flame helps.

| # | Worst first | Where | Smallest change that would cure it |
| --- | --- | --- | --- |
| 1 | Strokes over everything; the wall is brighter and more restless than the hero (ring 74-99 against 62-78) | every room; worst `Mire_2`, `Spires_1`, `MirrorLake_2` | Switch the pass off, put the curve in. As a first try inside the shader: no pen, only the wash; `_Black` 0.17 down to about 0.03; the ×1.45 near the hero off for walls ("guess") |
| 2 | The hero is a flame without a bird: his black body lies on black strokes, 8% of the screen high | `Emberfall_1` middle, `BossFinish_5` at the hem, `BossMire_7` under the beak | Smooth air at 30-38 behind him, body wholly black, light only in flame, cracks and beak edge. Then camera nearer or bird larger, to 12-15% |
| 3 | Bosses that cannot be seen: king 1.3 from his background, matriarch 2-3 | `BossFinish_5` middle, `BossSpires_5` top, `BossSpires_3` | Lift the air behind the boss to about 30 and give the body one light side. Not another outline |
| 4 | No step between black and glare: 74% black, below the ground nothing at all | `Emberfall_1` lower third, `Start_1` | The curve; plus a worn lit edge 2-3 dots thick on every ledge, 50-60 bright |
| 5 | White outline of one width round every enemy: a sticker | `BossMire_3`, `BossSpires_5`, `BossCinderWorks_2` right | Take the line off; light from one side, line only in the shadow and where parts meet. Keep a white edge for the moment of the blow |
| 6 | Sweet faces: round ringed eyes, big heads | smith and forge bird `BossCinderWorks_2`; owl `BossDimArchive_1`; mirror knight `BossMirrorLake_4`, a penguin with goggles; bird statues | Eye to half its size with a brow over it, head down by a third. The owl: eyes shut, or one gone |
| 7 | The hero himself: head nearly as big as the body, one big white disc for an eye, sword longer than he is. On `Docs/concept/dark_game/hero.jpg` the crack in his chest looks like a **little dancing man** | `Emberfall_1`, hero sheet | Longer neck and body, eye a slit or glint; cracks as a net that starts at the chest and thins out, no arms and legs |
| 8 | Fancy dress: apron, spectacles, witch's hat, stove for a belly with rivets, crown | `BossCinderWorks_2`, `BossMire_3`, `BossSpires_5` | Take the dress off, let the body tell it (section C, row 8) |
| 9 | Signs instead of things: rows of W on the owl, cones for icicles, zigzag hems, equal cobbles, equal grass, barred door | `BossDimArchive_1`, `BossFinish_5` hem (a Christmas tree), `Emberfall_1` cones, old rooms in `art_trial.jpg` | Leave out two of three, make the rest unequal |
| 10 | Frame and writing beat the world: crack border, square dots, "E - GIVE LIGHT (25)" is the largest and brightest thing | `Emberfall_1`, every room's rim | Border off, dots off or round and under 40, prompt half as large, near the thing it means |

1 to 4 are about seeing and can be done without a new drawing. 5 to 9 are drawing: patching will help a little, but these creatures were thought up as picture-book animals and the bosses should be drawn anew.

## E. A direction for Ashenlum

**Ash fog.** The air is full of pale ash, so it is never black. In front of it stand black things. In the black things there is a little fire. Dark, because everything is burnt out and cold; readable, because it stands against fog. It is the picture `GAME.md` section 1 already asks for. All of this is our proposal, a "guess" until a stranger has looked at it.

| What | Brightness | Colour | |
| --- | --- | --- | --- |
| Solid ground, ceiling, near frame | 3-8 | `#07080C` `#121419` | quiet, almost no marks |
| Wall behind the stage | 13-19 | `#1E2127` `#2E3136` | big soft shapes only |
| Air behind the hero | 30-38 | `#4A4C50` `#626261` | smooth; the calmest place on the screen |
| Worn edge you can stand on | 55 | `#8F8B84` | broken line, the same in every region |
| Farthest thing and sky | 38-42 | up to `#6B6A68` | one big shape: the tree; always under the ledge edge |
| Hero's body | 4 | `#0B0A0C` | black coal, whole |
| His cracks, flame, beak edge | 59-90 | `#FF7A1A` `#FFB347` `#FFE2A8` | **nobody else gets orange** except hearths and what he woke |
| Enemies | 55-82 | `#B8B0A2` `#D9CFBC`, shadows `#5E5E5D` | bone, bald skin, dirty feather |
| Danger, only while it threatens | 88 | `#CFE4F2`, rim `#7FA6BF` | frost-white: the cold that stole the fire. Warm is mine, cold hurts; differs in light, not only in colour |

- **Regions** change the tint of the air and the one big far shape, never the brightness plan.
- **Line:** none on the background. On bodies a torn brush line, in the shadow only.
- **Texture** in the lit third of a body, nowhere else. Stone: chipped edge, few cracks. Cloth: heavy folds from one point, torn hem of unequal strips. Bone: smooth, with a dark seam. Rust: eats the edge, runs down. Feather: split, gaps, bare quills.
- **Light:** one source per screen. It lies on the way on, or on what he can save.
- **Birds** are real birds first: vulture, marabou, shoebill, raven, stork, each from its skull and its way of standing. Then one thing wrong. Sorrow is a bird with missing feathers sitting too still, not a skull on a stick.
- **His three states** must be told apart in black silhouette with the light on: whole = black with one glint; cracked = net of light; burnt down = more fire than bird.
- Still to answer: a small black figure before pale fog is also near Limbo and Hollow Knight. The fire in the cracks has to be seen in the first picture, or we look like a copy again.

### Five tests before anything is drawn for the game again

| | Exercise | Passed when |
| --- | --- | --- |
| 1 | **Three values.** Ten photographs of ruins, woods and birds as three flat greys, shapes only, no line | The groups lie at 1-8, 20-40, 55-90 with nothing between; a stranger names the subject in 8 of 10 |
| 2 | **Silhouettes.** Ten birds in pure black, as high as in the game (150 dots of 1440) | Shown half a second each, a stranger tells all ten apart and says for each "danger" or "harmless"; 8 of 10 as meant |
| 3 | **Bones.** Raven, vulture and stork: skull, foot, standing. Measured from a photograph, then drawn | Head to body, beak to head, eye to head all within 10% of the measure; feet under the balance point |
| 4 | **Five stuffs.** Stone, cloth, bone, rust, feather as a ball or a fold, same light from the left | Named without colour, 5 of 5; no closed outline; three widths of line; no two marks next to each other alike |
| 5 | **One room, still picture.** Ground, air, a ledge, a gap, a way out, hero, one enemy, one danger | Rules 2, 3, 4, 9 by the script; the hero found in the blurred picture; a stranger points to hero, enemy, ground and way out within 3 seconds |

"A stranger" is a person. Claude looking at his own picture is a rehearsal, not a pass.

## What was not checked

- One video per game, 9 to 16 pictures each, compressed; boxes round the bodies set by hand, two to six per game. Good for "we are far away", not for a difference of 3.
- Restlessness was measured on pictures shrunk to 320x180. Nobody has shown that 2.5 or 4 is where people stop seeing; the limits come from what the others do.
- Dark does not excuse everyone: a review of Moonscars complains that figures are hard to make out in its muted colours (*read*, nintendoworldreport.com 61816). So the darkest in our table is not a model.
- What people say comes from automatic subtitles, and long lessons were read in the passages that mattered, not whole. lbntkG4X6pk and P6QjocU17wU are by amateurs.
- No subtitles, so not used: Inside background study qIKN0CCon-c, Bucci on merging shapes alo6hAOjGJE, raven lesson ZjsGpde7tqw. No lesson found on moult, decay or grief; what stands here about them is ours. Vulture and raven anatomy still has to be learnt from photographs (test 3).
- Nothing was tried in Unity, no living person has looked at `art_trial.jpg`, and moving pictures were not judged at all.

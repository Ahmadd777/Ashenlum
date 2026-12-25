---
name: ashenlum-dark
description: How Ashenlum looks and sounds - dark in theme and mood, for adults, and always clear at a glance; heavy low sound like Souls and Resident Evil. Use whenever something is drawn, coloured, lit, recoloured or given a sound or music, when a place is too dark or too light, when something cannot be seen, or when the hero is changed.
---
# The dark look and sound

**Since 2026-12-25 the game is drawn in pixel art: `Docs/study/pixel.md`, tools in `Tools/art/pixel`.** Fog, light and sound below still hold; brushes and painted bodies do not.

Ahmad asked for DARK (2026-12-24). We laid black ink strokes over everything, and he saw nothing any more. On 2026-12-25 he corrected us: **dark is the theme, for adults, not a picture nobody can see, and not a children's drawing.** The study behind this page: `Docs/study/art.md` (13 dark games measured, 25 rules).

## The picture: ash fog

**Solid rock is black and quiet. The air is dim, smooth ash. What lives or matters stands in front of it, lightest of all.**

- `Assets/Shaders/Ash.shader` lies over the finished picture (`InkBuilder`, menu Ashenlum > Lay the dark over the game). One calm curve: wide places are pressed under 36 of 100, small light things may reach 86, only small flames keep their full colour. A gold sky is a wall like any other. It replaced `Ink.shader`, which is kept only as a record.
- `Assets/Shaders/Foe.shader` on the one material of all enemies: they keep a little of their own colour in the darkest corner (`_Own`) and a thin edge (`_EdgeLight`, not over 0.5: a full white line all round is a sticker).
- `Warmth.cs` sends the numbers (they still carry the name Ink): `_InkHero` place, reach, heat; `_InkLife`; `_InkGain`; `_InkView`; `_InkDoors`.
- Colour is fire, and the light of the next region in a way out. Orange belongs to the hero and to what he woke. Never purple.
- The weaker the hero, the wider and hotter his light. That is the hook of the game, seen.
- The hero is redrawn with `Tools/art/practice/hero.py` and `hero_move.py` (then copy to `Resources/Player/Body1..3`, `HeroBuilder.Build()`). Fire is never cream: the shader turns pale fire grey. Lessons in `Docs/study/art_practice.md` 5 and 6.

**Measure it:** `Playtest.Begin()`, `Playtest.Tour("Mire,Spires", 0.5f)`, `py -3 Tools/art/study_values.py Mire_ Spires_`. Middle 5-15, nearly black under 60 %, restlessness (`busy`) at most 2.5. `--box picture x0,y0,x1,y1` for a body against its ring: hero 25 above, enemy 20 apart. Bosses: `Playtest.Bosses()`.
**Look at it for half a second:** where am I, where can I stand, what wants to hurt me, where is the way out?

**Grown-up drawing** (table C of the study): body 3-5 heads long; eye small and cut off by the brow; line that swells, breaks and vanishes in the light; uneven groups of marks instead of rows of signs; weight on one leg; the job has changed the body, it does not wear a costume (no apron, no glasses, no witch's hat). Fear is something nearly right, not blood.

**Traps**
- A pattern over the whole picture cannot know wall from bird. Darkness is made with one curve and with light, never with marks.
- Smoothing may only take light away. Lifting the dark beside a light edge leaves specks round every body.
- `unity_OrthoParams` is wrong inside a full-screen pass. World places come from `_InkView`, set for each camera in `beginCameraRendering`.
- Words in the world go on the layer "Words" with `WorldWords.LiftOverInk(go)`, drawn after the dark; `WorldWords.Plate` lays soft dark behind them.
- The game's camera has no MainCamera tag: `Camera.main` is null. Until 2026-12-25 no `ParallaxLayer` moved because of it. Fall back to `FindFirstObjectByType<Camera>()`.
- Props: `Tools/art/practice/props.py` paints into the old rectangles of the sheets, so scenes stay as they are. Far shapes keep a quarter of the contrast, or they look near.
- A new game begins with a fall of 27 units. Whatever belongs to the place where he wakes waits until he has landed (`ControlsHint`).

## The sound

Measured on Souls, Elden Ring and Resident Evil 7 (`Docs/STUDY.md` 13). Written in `Tools/audio/effects.py` and `music.py`, tools in `kit.py`.

- A blow is a body: most of it between 30 and 90 Hz, then a tail of half a second to two. Nothing of it whistles.
- Voices are throats, not flutes. No chirps, no melody in an effect, nothing pure and high.
- A place is a low room tone, and now and then *one* thing far away: a creak, a drop, a chain. Every 10-15 seconds, never in time.
- Walking around has almost no music. A tune comes, goes, and stays away for about a minute. So the boss is loud because everything before was quiet.
- Boss music: low choir and strings, drums under 80 Hz, a slow chord that does not resolve.
- Check: `Watcher.Watch("name", 30f)` in play mode, then `sheet.py`. In the first room 73 % lies under 120 Hz and less than 1 % over 1 kHz.

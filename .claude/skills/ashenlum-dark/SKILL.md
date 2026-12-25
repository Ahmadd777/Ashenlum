---
name: ashenlum-dark
description: How Ashenlum looks and sounds since 2026-12-25 - black ink with light scratched out of it, and heavy low sound like Souls and Resident Evil. Use whenever something is drawn, coloured, lit, recoloured or given a sound or music, when a place is too dark or too white, when something cannot be seen, or when the hero is changed.
---
# The dark look and sound

Ahmad (2026-12-24): the game must be DARK, no strange sounds, sounds like Elden Ring, Souls and Resident Evil, and all the drawing darker too.

## The picture

**Black is the paper. Light scratches things out of it.** Nothing is grey by itself: a grey is strokes on black.

- `Assets/Shaders/Ink.shader` lies over the finished picture (`InkBuilder`, menu Ashenlum > Lay the ink over the game). It turns brightness into strokes. So a room is lit as before; the ink does the rest.
- Who may be bright: the hero, lamps and hearths, what can be hit or used, the edge you stand on, a way out. Everything else stays black.
- Colour is only fire, and the light of the *next* region in a way out (`DoorSign.Tint`). Never purple, never a second glow for beauty.
- `Warmth.cs` sends the shader what it needs: `_InkHero` (place, reach, heat), `_InkLife`, `_InkGain` (a scene that is too dark: Shop 2.3, Start 1.5), `_InkView`, `_InkDoors`.
- The weaker the hero, the wider and hotter his light. That is the hook of the game, seen.
- New art: `Tools/art/dark/` (`hatch.py` strokes, `player.py` hero, `menu.py`; story pages in `Docs/concept/last_spark`). Big black shapes, one light from one side, strokes that follow the form, one bright eye.

**Traps**
- `unity_OrthoParams` is wrong inside a full-screen pass. World places come from `_InkView`, set for each camera in `beginCameraRendering`. Without it the strokes slide over the world and the light lies beside the hero.
- A bright wall goes white all over. `_Wide` holds down places that are bright *and* wide; small lamps stay.
- The ink also covers words that stand in the world. Put them on the layer "Words" with `WorldWords.LiftOverInk(go)`: the renderer leaves that layer out and draws it again after the ink. `WorldWords.Plate` lays soft dark behind them, for lit walls. The HUD is an overlay and is not inked.
- A new game begins with a fall of 27 units. Whatever belongs to the place where he wakes has to wait until he has landed (`ControlsHint`); for weeks the key hints had switched themselves off in the air, and nobody saw them.
- The hero is unlit (`HeroFire` does it) and keeps his own colours near himself, or the strokes tear him up.

**Look at it, always:** `Playtest.Begin()`, then `Playtest.Tour("Mire,Spires", 0.5f)`, then `py -3 Tools/watch/tour.py Mire_0,Spires_0 2 900`. Ask of every picture: where am I, where can I stand, what wants to hurt me, where is the way out? If one has no answer, it is too dark.

## The sound

Measured on Souls, Elden Ring and Resident Evil 7 (`Docs/STUDY.md` 13). Written in `Tools/audio/effects.py` and `music.py`, tools in `kit.py`.

- A blow is a body: most of it between 30 and 90 Hz, then a tail of half a second to two. Nothing of it whistles.
- Voices are throats, not flutes. No chirps, no melody in an effect, nothing pure and high.
- A place is a low room tone, and now and then *one* thing far away: a creak, a drop, a chain. Every 10-15 seconds, never in time.
- Walking around has almost no music. A tune comes, goes, and stays away for about a minute. So the boss is loud because everything before was quiet.
- Boss music: low choir and strings, drums under 80 Hz, a slow chord that does not resolve.
- Check: `Watcher.Watch("name", 30f)` in play mode, then `sheet.py`. In the first room 73 % lies under 120 Hz and less than 1 % over 1 kHz.

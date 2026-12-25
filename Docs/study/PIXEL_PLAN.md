# The whole game in pixel art: the plan (2026-12-25)

Ahmad, 2026-12-25 11:47 UTC, before he went away: change **everything** to pixel art, learn everything about pixel art, everybody in the company watches the
pixel art metroidvanias there are, and ours has to beat them. No question to him is open. How we draw: `pixel.md`. What the teams saw:
`pixel_picture.md` (pictures), `pixel_motion.md` (movement), `pixel_rivals.md` (what players say).

## What there is (counted in all scenes)

10 tile maps, about 4500 decoration pieces out of some 60 painted sheets, 16 kinds of enemies, the bosses, about 25 kinds of things one touches
(hearth, door, lantern, mushroom, spikes, breaking floor and wall, gate, lumen rock, prize, people), 910 lamps, bar, map, bag, shop. All scenes are filmed
with a lens of 100 degrees from z -10: about 42 x 24 units, so 40 x 22.5 in dots changes hardly any room.

## The way

The **shape of the rooms stays** (tiles, ways, places of things). Everything that is only seen is drawn anew **from that shape**:

1. `Assets/Editor/PixelGeo.cs` writes every scene as a list: tiles, rooms, things one touches (`Temp/geo/<Scene>.json`).
2. `Tools/art/pixel/world.py` draws from it, region by region: the ground in pieces of 32 x 32 units, and for every room its far sheets.
   A region is a **theme**: a shape word, a stone, a main colour, a fog colour, a light, what grows, what hangs, what moves.
3. `Assets/Editor/PixelWorldBuilder.cs` puts it into the scene: painted decoration out, lamps out, new ground and sheets in, flat camera, `PixelWorld`.
4. Things one touches and enemies: a new sheet for each, put into its **prefab**, so that it changes everywhere at once.
5. What is not drawn yet goes through `Tools/art/pixel/dots.py`: the old picture on the same grid with few colours. Only a stand-in, listed below until it is gone.

Every scene is changed by one call and can be built again. The painted scenes stay in git.

## Order

| # | What | Who | State |
| --- | --- | --- | --- |
| 1 | Learning: three teams | picture-, movement-, rivals-team | running |
| 2 | Shape list, world painter, builder; first region Emberfall | director | next |
| 3 | The other nine places, one theme each | director, art-lead signs | |
| 4 | Things one touches | artist | |
| 5 | Enemies, two at a time | animator, animation-lead signs | |
| 6 | Bosses | animator | |
| 7 | Bar, map, bag, shop, words, title | artist, coder | |
| 8 | Whole run `Playtest.Story()`, tour of all scenes, cold test with newcomer and veteran | qa-lead | |

## Stand-ins still in the game

(everything, until its line above is done)

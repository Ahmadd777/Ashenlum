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
| 1 | Learning: three teams | picture-, movement-, rivals-team | done |
| 2 | Shape list, world painter, builder; first region Emberfall | director | done, played in Unity |
| 3 | The other ten places, one theme each | director | drawn and built into every scene (commit 241c613), only Emberfall played |
| 4 | Things one touches | artist | |
| 5 | Enemies, two at a time | animator, animation-lead signs | |
| 6 | Bosses | animator | |
| 7 | Bar, map, bag, shop, words, title | artist, coder | |
| 8 | Whole run `Playtest.Story()`, tour of all scenes, cold test with newcomer and veteran | qa-lead | |

## How to do it (tools that stand)

- `PixelGeo.Write()` (Unity) -> `Temp/geo/<Scene>.json`. `py -3 Tools/art/pixel/world.py <Scene> [ground] [back]` (one at a time: ten at once ran out of memory).
  Themes: `themes.py`; stones and plants: `stones.py`; shapes of the far sheets: `airs.py`. `py -3 Tools/art/pixel/look.py <Scene> x,y x,y` shows what the camera would see
  -> `Temp/shots/look.png`. `PixelWorldBuilder.Build("<Scene>")` puts it into the scene (safe to run again).
- `PixelAir` moves the sheets, `PixelLamp` turns every Light2D into a glow over the dots, `PixelFrame` holds the camera on the room (measures the tiles), `FollowsEye` carries the drifting ash.
- The camera draws everything at 640 x 360 (UpscaleRenderTexture), so nothing falls off the grid, not even an old picture.
- **The shortcut for everything else:** the old sheets were cut by name from `Tools/art/<Sheet>.json` (world size = pixels / ppu). A new sheet with **the same names,
  the same size in units and the same feet**, at 16 dots per unit, imported over the old png with `ArtSheetImporter` (it keeps the ids), changes the whole game
  without touching a scene, a prefab or a script. Old ppu: Gulper 88, Gloommoth 100, MireMother 80, FurnaceGrub 88, SparkBat 130, BellowsGolem 118, ForgeWarden 84,
  Region foes: see `RegionFoes.cs`; all `*Scenery`, `World`, `Life`, `GroundDepth` (= Depth.png) 64 with scale 1.5.
- Enemies that are single files with an Animator: Kiwi and Scavenger (22 of them), Pegion, Harpy, Witch, CeilingShooter, Secretary bird, King.

## Known faults and what comes next

1. Platforms are stretched (scale 0.4 to 1.2). Every width needs its own picture (`ledge_2` to `ledge_10` per region), then scale 1 and the box set anew.
2. Hearth (Checkpoint0000 with `HearthFire`, fire from Resources/Player/Fire), jars (a and b, three looks, 230 of them), lumen rock 41, oil lamps 35, spikes, bog, slag, hot floor, gates, doors
   (Resources/Door), graves, hungry lamps, breaking floor and wall, moving platform, hanging lantern, mushroom, seal gate, people.
3. In Finish the floor is not tiles: `extender` 33 pieces and three pillars must be drawn (or put under boxes of new ground).
4. Movement (pixel_motion.md 8): hurt pose, two different blows, weight in the walk, longer warning in three parts, dust, what stays after a death.
5. Bar, map, bag, shop, words, title; the life bar is too bright and too long (pixel_picture.md 8).

## Stand-ins still in the game

Every thing, enemy and boss in the list above is still the painted one, seen through the grid of dots.

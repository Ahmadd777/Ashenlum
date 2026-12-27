---
name: ashenlum-game-design
description: How to design, draw, build and test new content for Ashenlum - metroidvania maps and rooms, new enemies and their attacks, bosses, and art drawn as code. Use whenever the task is to build or enlarge a region, room or level, invent or fix an enemy, attack or boss, draw creatures, scenery or props without outside art, or playtest a level by script. Also use when something in the game feels unfair, boxy, empty or unreadable.
---

# Designing for Ashenlum

What was learned building the Witch's Mire twice. The first version was flat boxes joined by corridors,
and it had to be thrown away. The second followed the steps below.

**Newer than this page:** `Docs/study/PLAN.md` (what comes next, and what is not built before it) and `Docs/study/maps.md` (six openings taken apart, 25 rules, how a room, a region and a join are made). Where they differ from what follows, they win.

**Read `Docs/DESIGN_RULES.md` first.** It holds the rules themselves (rooms, enemies, bosses, drawing),
our measured numbers, and the sources. This file is how to apply them. `Docs/MIRE.md` is a finished
example, and `Docs/WORLD_MAP.md` says which region comes next and what gates it.

The game's hook is that you get stronger as you near death. Ask of every idea how it touches that.

## Order of work

1. **Plan in words.** A table of rooms: name, job, shape. Mark the loops, the secrets, the rest points
   and the way back out. If a room has no job, cut it now.
2. **Choose the region's identity**: base colour, one glowing accent, a shape language, a landmark.
3. **Creatures.** For each, one question it asks the player. Then its attacks, then its drawing.
4. **Draw**, look at the sheet, fix, draw again. Expect three passes.
5. **Build by code**, look at it whole, then play every path.
6. **Fix, and re-test what the fix touched.** Then docs, commit, push.

## How a place is made since 2026-12-26 (wins over everything about tiles below)

- **A place, not a recolour.** Six answers no other region shares: what it is, what he stands on, what holds it up, where the light comes from,
  how the picture lies, and its toy, the one thing he does only there. `Docs/study/WORLDS.md` decides.
- **Drawing and building are one file**: `Tools/art/pixel/<place>.py` draws the pieces and writes `place_<Name>.json` (solids, rooms, doors, foes,
  toys); `PlaceBuilder.<Name>()` makes the scene from it. No tiles. Look at `Temp/places/<Name>.png` before Unity. No `#` comment inside a long `;` line.
- Then always: `MapBaker.Bake()`, `DoorCheck.Run(false)`, saves kept, play, saves back.
- What can be stood on is the darkest or the reddest thing in the picture. Far is lighter. Nothing in the background lies level.
- **Passages** (`throat.py`, `Throat.cs`, `book['throats']`): one opaque picture 52 units long in both scenes, floor 4 under the middle, material changes
  on the way. Draw both ends in the coordinates of the place they meet, and stones and feathers run on without a seam. Leaving to the right means arriving
  from the left: check that before drawing.
- **Walk through every door in both directions**, and once turn round in the middle. One door sent him straight back for a week.
- **Play with `Route.Play(file)`**: `scene`, `put`, `run`, `leap`, `leave -1 Scene`, `strike`, `up`, `mind s`, `eat s`, `film`, `stills`. Read the numbers and look at
  the pictures; either alone lied. If the test player fails, first ask whether a person would have done that.
- Bosses: the toy decides the fight. A weak moment lasts until he can be there. Her body does not hurt while she lies. The camera stands still.
  Four fights at least, and the last two are won or lost by the player, not by a fault.
- A moving thing he rides on implements `ICarries`; `Throws` is true only for what may throw him into the air. Try it with a ride from bottom to top.
- Fight rooms: floor 3.5 units above the lower edge of the still camera, or the boss bar covers the fight.
- `np.roll` wraps: near the rim of a picture use `off()` (engine.py). Water and coals behind a wall need a `SpriteMask`.
- When a new region takes an old one's place, look through the old builder for what else stood there (smith, weapon, chart, ids) before switching it off.
- A sprite cell needs three empty rows and columns all round, or the outline wraps to the other side.
- Every word goes through `DotLetters`. A name is one line.
- Unity that does not answer has a dialog open. Look from outside, press Cancel. Never bake the map while a scene is unsaved.
- The finished game is measured, not the editor: `GameBuild.Test()`, then `-walk`, `-throat`, `-tour`.

## Maps

- Layout is numbers in an editor script (`Assets/Editor/MireBuilder.cs`): `Carve`, `Fill`, `Ledge`. Changing
  a step is one edit and one menu click. Copy that file's shape for a new region.
- A jump rises 7 and the body is 2.2 tall, so a full jump needs **9.2 of clear height**. In a climbing
  shaft, the ledge two above usually cuts the jump at about 5.3. Then a step of 5 works only when the next
  ledge is close. Where the gap is 3 or more, make the step 3.
- A shaft you climb must also let you fall: leave at least 3 clear units between the two columns of ledges.
- Leave more than the player's exact width everywhere. A gap equal to the body is a wall.
- Spike or bog pits need a landing bank of 5 or more on both sides, and a put-back point well clear of the edge.
- After painting tiles from code call `TilemapDresser.RebuildCollision`, or the player falls through the floor.
- `SceneEntrance` sits a few units inside the room, away from the `SceneTransition` trigger.
- A new scene also needs: Build Settings, `CheckpointDirectory`, the area name in `MainMenu`, and unique
  ids on every enemy, box, wall, gate and rest point.
- Nothing taller than the player's knees is drawn in front of him.

### Making it look like a place, not like tiles

Mike compared the second Mire with professional games and it lost. What fixed it:

- **Rock, not squares.** `TerrainDresser.Skin(map, moods)` puts `TerrainSkin` on the tilemap: rock lit at the
  surface and near black inside, grass only on floors, stone on walls, roots under roofs. A mood is a
  rectangle and a colour, so one region can have several.
- **Something behind every room.** `TerrainDresser.Cave(parent, room, mood, seed, shafts, open, extras)`: back
  wall, two depths of stone, light shafts, and one landmark at most. `Strew` lays small things on floors.
- `open: true` for a room with sky. It hangs nothing from above, because stone hanging from the sky was a bug.
- Nothing starts with a straight edge in mid-air: light fades in, back walls blend into each other.
- Colour of the far layers stays under the play layer in brightness, or fossils look like platforms.
- Look with `Playtest.Photo`, but judge light and parallax only from a picture taken in play.
- **Measure it**: `Playtest.Cost()`. The first pass doubled the frame time. Lights were half of it, and light
  maps at quarter size (`URP_Renderer`, 0.25) look the same. Big airy drawings are imported cut to outline.

## Enemies and attacks

- Write the question first. "Do you look where you land?" gave the Gulper its leap; "can you back off when
  told?" gave the Gloommoth its flash.
- Finding new attacks: list the player's habits (standing still, mashing, dashing blindly, hugging walls,
  waiting far away), pick one, and make the attack that punishes only that.
- A warning must tell the truth. The Gloommoth's ring is the exact size of its flash.
- Aim when the attack starts, not when it lands, so moving is always an answer.
- An enemy the player cannot see must not hurt him.
- Contact damage 10-15, attacks 15-20, against 100 health.
- `SpriteClips` plays a clip stretched to a length, so a wind-up lasts exactly as long as its warning.
- The hurting area is wider than the solid body (about 0.15 a side). Equal or smaller, and touching never hurts.
- Iron things get a heavy `mass`, or the player pushes them down the road.
- In a group only the one attacking may hurt, and it must be the bright one (`SparkBatAI` takes turns).
- Armour and weak moments go through `IArmoured.Soak`: 0 is a clang, more than was dealt is a weak moment.
- Run `Playtest.Duel` three ways: `stand` (is it fair?), `push` (does it hold?), `fight` (what does mashing cost?).
- Implement `IRespawnReset` when there are coroutines. Put `PersistentObject` on the object with the health.

## Bosses

- Five attacks over three phases is enough: three simple ones, then two that move the danger to the floor,
  then combinations and a change to the room itself.
- Give it one secret that rewards attention (the Mire Mother's own light, struck back, staggers her), and
  hint at it only if the player has not found it after two chances.
- The first attack of the fight is always the simplest.
- Whatever an interrupted attack left switched on (hitboxes, warnings) must be cleaned in one place.
- Use the lists: `MireMother.cs` for the brain, `MireEncounter.cs` for gates, saving and the prize.
- Sound is made as code too (`Tools/audio`): give every new attack its own sound and every region a track, by the lines in `Docs/DESIGN_RULES.md`.

- (2026-12-27, the last phoenix) A boss can be a place: nobody is hit, he puts out joints while it stands up under him. It costs one leading script and four small ones, each playable alone in grey first.
- Steps that move come one second apart (one jump = one second). Every step at its own speed is luck, not skill.
- Fire that rises stops BELOW the last step and what hangs on it. A pull of 5 can be beaten, 6 burned the test player every time.
- A floor that switches the next one on must be put to sleep at the end, or it puts it back every frame. Waking at the hearth must not start the fight: first he has to have stood away from it.
- A boss that ends a region stands IN the region (pieces of its own file moved by a fixed step), never behind a door.
- The test player with .25 s of reaction losing nothing says "possible", not "right". Do not make it harder before a person has played.

## Drawing as code

- `Tools/art/kit.js` has the parts: feathers, cloaks, tubes, glows, smooth outlines, sheets. A creature is a
  function of a pose, and a clip is a list of poses, so frames share one ground line and can be blended.
- `Tools/art/render.ps1` turns a sheet into a transparent PNG with the browser already on the machine.
- Preview on a mid-blue background at low scale and look at the picture. Check: does the silhouette read,
  is anything cropped by its cell, does any part go below the ground?
- Our look: dark blue bodies, rim light on the upper left, bone beaks, one lime accent.
- `ArtSheetImporter` slices the sheet from the JSON beside it. `MireAssets.cs` shows the prefab side.
- For art made by an outside generator use the `ashenlum-art-pipeline` skill instead.
- Log every asset in `Docs/ASSET_LOG.md` (Steam disclosure).

## Testing: play it, do not assume it

`references/playtest-by-script.md` has the working script. What it taught:

- Walk **every** path, both ways, with only the abilities needed to enter.
- When the scripted player gets stuck, find out why before blaming the script. Half the time the level was wrong.
- After **any** ledge edit, walk that part again. Two "small" fixes broke the climb.
- Always log on failure and on timeout, or a stuck test looks like silence.
- Test enemies by standing still in front of them and logging pose, time and damage.
- A boss beaten with refilled health proves the fight works, not that it is fair. Say so.
- Never edit a script while the game is playing: Unity recompiles, references go null, and every result after that is
  rubbish that looks like a broken level.
- When a route fails, first ask what is overhead and whether the save has the gate open.
- Look at real in-game screenshots. Black boxes, hidden players and cut edges never show up in logs.
- If a command was refused, none of it ran. Check the files before believing the next result.

## Keep this skill alive

When something new is learned, or mike rejects something, add it here or in `DESIGN_RULES.md` in the same
session, in one line, with the reason. Remove what turns out to be wrong.

## A new region in one pass (Cinder Works)

- Copy `CinderBuilder.cs`: scene from the Mire's, tiles, `TerrainDresser.Skin(map, "EdgesAsh", ...)`, air, props, life, cameras,
  and `Register()` for build settings and rest names. Also add it to `MapBaker.Areas` and to `areaNames` on the main menu.
- One landmark seen from the hub's every height, and it answers the player: the furnace lights when both arms burn.
- One verb for the region (light it), one danger that turns kind near death (hot iron), and pipes that lead the eye.
- Scenery that repeats sideways must be one picture tall, or its bright edge repeats lower down.
- Steam: many big thin puffs. Few small ones look like bubbles.
- Crystal boxes are solid: they stop a walk test, and must not stand where the player lands.
- Walk test: `x,floor,38` jumps when passing x=38; `x,floor,over,80` waits in a vent at 80 until high enough.
- A boss made of parts (`ForgeWarden.cs`, `WardenFloor.cs`): give the region's verb a place in the fight (light into the open door),
  and its hazard the same rule as outside (hot plates spare the dying). `MireMotherHealth` serves any boss.
- The prize is needed in the very next room, and that room leads home.
- A door must be seen from inside its room and named on the map; test all of them by walking through each one in one run.
- Whatever is added to a room must grow out of it: its rock, its light, its side view. An object stood in front of a wall looks pasted on.
  The scenes' camera is perspective and untagged: never rely on `Camera.main` or `orthographicSize`.
- Empty rooms: draw a small set of things in the region's colours (`Tools/art/life.js`), let `LifeDresser` lay them by rule, photograph, fix the rule,
  not the piece. Ruins need solid rock under their whole width, or they hang over ledges.
- When he says the look changed, compare settings and lights against the old commit and measure two pictures of the same frozen frame before blaming one.

## Hit boxes (2026-12-27, the user felt them)
- What can be hit is what is drawn: after every new or changed creature sheet run `py -3 flesh.py look` in `Tools/art/pixel` and look at the outlines. `Flesh` does the rest by itself.
- A strike drawn in the creature's own picture goes into `STRIKES` in `flesh.py` and its box name into `Flesh.InPicture`: then it hurts only where the weapon is.
- What hurts him is a little smaller than the picture, what he hits a little bigger. Details and what is still open: `Docs/study/hitboxes.md`.
- After hit boxes change, time the boss fights again: a head that can suddenly be hit halved one fight.

---
name: ashenlum-game-design
description: How to design, draw, build and test new content for Ashenlum - metroidvania maps and rooms, new enemies and their attacks, bosses, and art drawn as code. Use whenever the task is to build or enlarge a region, room or level, invent or fix an enemy, attack or boss, draw creatures, scenery or props without outside art, or playtest a level by script. Also use when something in the game feels unfair, boxy, empty or unreadable.
---

# Designing for Ashenlum

What was learned building the Witch's Mire twice. The first version was flat boxes joined by corridors,
and it had to be thrown away. The second followed the steps below.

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
- Implement `IRespawnReset` when there are coroutines. Put `PersistentObject` on the object with the health.

## Bosses

- Five attacks over three phases is enough: three simple ones, then two that move the danger to the floor,
  then combinations and a change to the room itself.
- Give it one secret that rewards attention (the Mire Mother's own light, struck back, staggers her), and
  hint at it only if the player has not found it after two chances.
- The first attack of the fight is always the simplest.
- Whatever an interrupted attack left switched on (hitboxes, warnings) must be cleaned in one place.
- Use the lists: `MireMother.cs` for the brain, `MireEncounter.cs` for gates, saving and the prize.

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
- Look at real in-game screenshots. Black boxes, hidden players and cut edges never show up in logs.
- If a command was refused, none of it ran. Check the files before believing the next result.

## Keep this skill alive

When something new is learned, or mike rejects something, add it here or in `DESIGN_RULES.md` in the same
session, in one line, with the reason. Remove what turns out to be wrong.

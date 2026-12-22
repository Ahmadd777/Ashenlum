---
name: ashenlum-art-pipeline
description: Turn AI-generated art sheets into working Unity content for the Ashenlum project - segmenting a sheet into transparent sprites, importing with the right settings, building AnimationClips with readable timing, wiring an AnimatorController, and verifying in Play mode. Use this whenever someone hands over a generated sprite sheet, prop sheet, tileset or character frames and wants them in the game; whenever an animation looks too fast, jittery or misaligned; whenever an enemy is still a placeholder square; and whenever anything is being driven through the Unity MCP tools, because it carries the traps that waste the most time in this project.
---

# Ashenlum art pipeline

Art arrives as a single image generated outside Unity — usually a row or grid of
objects on a white background. Everything between that image and a moving enemy in
the scene is mechanical, and all of it is scriptable. The person generating the art
should never have to open the Animation window.

## The shape of the work

1. Segment the sheet into one transparent PNG per object
2. Import with settings that match what the sprite is *for*
3. Build AnimationClips with timing a human can actually read
4. Build an AnimatorController with states, parameters and transitions
5. Wire it onto the prefab
6. Verify in Play mode, with numbers rather than a screenshot

Before touching anything, read `references/unity-mcp-gotchas.md`. It is short, and
every entry in it cost real time to find. Skipping it means rediscovering them.

## 1. Segment the sheet

Run the bundled script rather than writing a new one:

```powershell
powershell -File scripts/segment_sheet.ps1 `
  -Source "C:\path\to\sheet.jpg" `
  -Destination "C:\...\Assets\Sprites\Enemies\Flyer" `
  -Names "hover,wings_up,dive,brake"
```

It removes the white background with a soft alpha ramp, finds objects by projection
(row bands first, then columns inside each band), crops each to its own content, and
writes named PNGs. Pass `-Names` in left-to-right, top-to-bottom order; anything past
the end of the list is named `prop0`, `prop1`, and so on.

Generators return JPEG more often than PNG, so there is no alpha to begin with — the
white has to be cut. Keep the threshold tight (near-white only): pale content like
bone or cloth sits close to white, and a loose threshold punches holes straight
through it.

**Animation frames need one extra check that props do not.** Each frame is cropped to
its own content, so a pose with a raised wing produces a taller PNG than a folded
one. Played back, the character jumps between frames. Before building clips, compare
the heights and pick a common baseline — usually the feet or the body centre — then
set each sprite's pivot so that point lands in the same place on every frame. Frames
that came from one sheet share a lighting and size convention, but not an alignment.

**Ask for empty space in the prompt** when an asset needs to overhang something. A
strip cropped hard to its content becomes a solid block, not an edge — that is what
makes a "ground edge" render as a floating rectangle.

## 2. Import settings

Pixels-per-unit decides whether the art lands at the right size, and this project
uses different values for different jobs:

| Kind | PPU | Why |
|---|---|---|
| Terrain tile | 256 effective | Grid cell is exactly 1 world unit |
| Props, characters, enemies | 220 | Puts a statue at ~3.2 units against a 2.44 unit player |
| Backgrounds | 100 | Large pieces measured in tens of units |

Always set `spriteMeshType = FullRect` through `TextureImporterSettings` — the
property does not exist directly on `TextureImporter`. A tight mesh crops transparent
margins, which silently breaks both tiling and any asset that relies on its empty
space. Set `wrapMode = Repeat` for anything drawn with `SpriteDrawMode.Tiled`, and
`alphaIsTransparency = true` for everything cut out of a white background.

## 3. Timing is what makes animation read

This is the part that most often looks like an art problem and is not.

Clips built by dropping one key per frame at the default 60 sample rate come out
around **0.07 seconds for four frames** — fourteen full cycles a second. The
character does not walk, it vibrates. Every clip in this project currently has that
problem. Setting `clip.frameRate` afterwards does not fix it: keyframe times are
stored in seconds, so the rate only changes how the Animation window draws them.

Rewrite the keyframe times instead. Read the curve with
`AnimationUtility.GetObjectReferenceCurve`, respace the keys, write it back, and set
`frameRate` to match so the window agrees with reality.

Durations that read well here:

| Clip | Seconds per frame |
|---|---|
| Idle, hover | 0.15 |
| Walk, run | 0.10 |
| Chase, flap | 0.08 |
| Wind-up or tell | 0.12 |
| Attack, dive | 0.06 |
| Hit flash | 0.05 |

A tell is the one place to resist speeding up. It is the player's only warning, and
shortening it turns a fair enemy into an unfair one.

## 4. AnimatorController

Build it with `AnimatorController.CreateAnimatorControllerAtPath`, then add
parameters, states and transitions in code. Match what the existing enemies already
expect rather than inventing a new scheme: `EnemyState.EnemyStateType` drives them,
and `EnemyAnimation` is the component that writes the parameter.

Read `Assets/Sprites/Enemies/Kiwi/Kiwi.controller` first — it is the working
reference for how an enemy in this project is wired, and copying its parameter names
means the existing AI scripts drive the new enemy with no code changes.

Two controllers (`d.controller` for the Dasher, `a.controller` for the Flyer) have
parameters but **zero states**. They are waiting for art, not for logic.

On transitions, `hasExitTime` is right for a clip that must finish (an attack) and
wrong for one that should be interruptible (idle to chase) — leaving it on everywhere
is what makes enemies feel sluggish and unresponsive.

## 5. Wire it up

Assign the controller to the `Animator`, and set every private `[SerializeField]`
through `SerializedObject` + `FindProperty` + `ApplyModifiedPropertiesWithoutUndo`.
Assigning through a C# property often leaves the serialized data untouched, so the
value looks right in code and is empty in the Inspector.

When adding a component to a shared prefab, match where the existing ones live. In
`Managers.prefab` every manager sits on its own child object, so a new one belongs on
a child too, not on the root.

## 6. Verify with numbers

A screenshot is not proof. Unity does not run frames while its window is in the
background, so captures go stale and coroutines sit parked mid-`yield`. Two
byte-identical captures in a row mean the editor never repainted, not that the change
did nothing.

Prove the work with values instead — read back the sprite that landed on the tile,
the clip length, the state count, the collider bounds. Then hand the visual check to
the person who has the window in front of them, and say plainly which parts were
verified and which were not.

## Bundled files

- `scripts/segment_sheet.ps1` — sheet to named transparent PNGs
- `references/unity-mcp-gotchas.md` — read before the first Unity command

---
name: game-feel-pass
description: Use when a Unity game works but feels flat, floaty or unsatisfying. Adds game-feel techniques one at a time (anticipation, hit-stop, camera shake, sound, particles, slow motion, easing, feedback numbers) with tunable values, checking each in Play mode. Use for "make it feel better", "add juice", "it feels flat", "game feel".
---

# Game feel pass

Feel is tuned, not coded. Build each effect as a small system with its numbers in a ScriptableObject (for example `FeelSettings`), so the user can tune it in the Inspector.

## 1. Find the moments
Read `DESIGN.md` and play the game (or read the core scripts). List the 3 most important moments: the main action, the main impact, the win. Effects go on those first.

## 2. Add effects one at a time
For each, implement, compile, check in Play mode with a screenshot, then move to the next. Suggested order:

| Effect | Starting values |
|---|---|
| Sound on every action, pitch varied +/- 8% | volume tuned so the main impact is loudest |
| Camera shake on big impacts, decaying | 0.1 to 0.3 units, 0.15 to 0.3 s, scaled by impact strength |
| Hit-stop on the biggest impact | about one rendered frame: `0.9 x frame time`, clamped to **8 to 24 ms** (see below) |
| Particles where things hit | short burst, 10 to 30 particles, matches surface color |
| Anticipation before the main action | 0.1 to 0.2 s wind-up (scale, glow or pull-back) |
| Slow motion on the key moment | biggest moments 0.2 time scale for 0.6 s; medium 0.35 for 0.45 s; small 0.4 for 0.35 s. Hold, then ease back over the last 15% with smoothstep |
| Eased UI | score text scales to 1.3 and settles over 0.2 s |
| Feedback numbers | "+100" rises and fades at the point of reward |

Use unscaled time for anything that must keep running during hit-stop or slow motion (UI, camera shake). While slowed, scale `Time.fixedDeltaTime` too (0.02 x time scale), or physics looks jerky.

### Why these numbers (from a shipped game, not a tutorial)

Most game-feel advice says 40 to 80 ms of hit-stop. That comes from fighting games. In our sports game, where the player reacts to every hit, a fixed 38 to 50 ms freeze read as **input lag**: on a 30 or 60 Hz phone it swallows 2 to 3 whole frames. What worked was freezing for about one rendered frame, measured on the device, capped at 24 ms, and slightly shorter for soft shots than hard ones. Rule: the more the player must react right after an impact, the shorter the hit-stop.

Slow motion is the opposite: it is for moments where the player is not acting (a winning shot, the last block falling), so it can be long and deep.

[`FeelKit.cs`](FeelKit.cs) is a drop-in component with these defaults: hit-stop, camera shake and slow motion, all on unscaled time.

## 3. Guardrails
- Big effects only for big moments. If everything shakes, nothing feels big.
- Every effect can be turned off from `FeelSettings`, so the user can compare with and without.
- Do not add art or new mechanics in this pass.

## Report
For each effect: what it is attached to, the settings asset and fields to tune, and one line on how it looked in Play mode.

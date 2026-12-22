---
name: ashenlum-design-review
description: Review a feature, room, enemy, boss, weapon, ability or item design for Ashenlum the way a senior game designer would, before or after building it. Use when Ahmad asks "is this good", "make it better", "review", or before starting any big feature.
---

# Design review for Ashenlum

Answer each question with yes / no / fix, then list the fixes in order of impact.
Be direct: a review that only praises is useless.

## The hook
1. Does it make "the closer you are to death, the stronger you get" stronger, or at least
   not weaker? If it ignores the hook, can a small twist connect it?

## The player
2. **Readable:** can a new player understand what it does in 5 seconds, without text?
3. **Choice:** does it create a decision, or is it always correct to use it?
4. **Fair:** every enemy attack has a tell (0.3–0.6 s wind-up with a pose, light or sound)
   and a punish window after it. Every death is the player's mistake.
5. **Feel:** first-frame response, hit stop, sound, particles, knockback all present.

## The world (rooms, regions, abilities)
6. **See before reach:** the player sees a place or item before they can get to it.
7. **Locks before keys:** a new ability's locks exist in earlier areas.
8. **Shortcuts:** each area loops back to a rest point with a one-way door.
9. **Rewards:** every dead end has something (lumens, talisman, lore, shortcut).
10. **Landmarks:** each room has one thing that makes it memorable on the map.

## The business
11. **First two hours:** does this make the first two hours better? (Steam refunds.)
12. **Clip test:** would a 10-second clip of it make someone wishlist?
13. **Speedrun:** does it add tech or skips that are fun, or break the game?
14. **Scope:** can it be done in days, not weeks? If not, what is the smallest version?

## Combat specifics (enemies and bosses)
- Each enemy has one job (blocker, flyer, ranged, rusher, tank) and one weakness.
- A region mixes 3–5 enemy jobs; never two enemies with the same job in one region.
- Bosses: 2–3 phases, new attacks per phase, a readable pattern the player can learn in
  3–5 attempts, and one moment that uses the region's ability.

## Output
End with the top three changes, each with what to change in which file or asset.

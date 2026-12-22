---
name: ashenlum-new-ability
description: Design and build a new movement or combat ability for Ashenlum (Light Tether, Light Dive, Lantern, or a new idea), including the map locks it opens. Use when Ahmad asks for a new ability, power, movement option or upgrade to one.
---

# New ability for Ashenlum

Read `Docs/DESIGN_COMBAT_ECONOMY.md` §3 and `Docs/GDD.md` §6 (world and gates) first.

## 1. Design it (in the reply, short)

- **What it lets the player reach** that nothing else does. In a metroidvania an ability is
  first a key. Name the lock it opens (cracked floor, lantern chasm, dark room…).
- **Combat use**, so it is not only a key.
- **Ember twist:** what changes below 33% health. Behaviour, not just numbers.
- **Where it is earned** (which boss or secret) and **which earlier places it reopens**.
  List at least three locks to place in regions the player has already seen.
- **Input:** which button on keyboard and pad. Check `Input/GameInput.cs` for free buttons;
  never two actions on one button in the same context.
- **Sequence breaks:** can a skilled player reach it early? Decide on purpose.

## 2. Build

- Movement abilities live in `PlayerMovement` / `PlayerPhysicsData` style: tuning values
  in the physics data asset, state in `PlayerState`. Raise events (like `DashStarted`) so
  other systems can react without reaching in.
- Activated abilities derive from `ActiveAbility` (see `PlayerActiveAbility`).
- Unlock flag in `GameRunProfile` (+ `RunSave`, `ToSave`, `ApplySave`), granted through the
  same path as existing abilities (see how Dash and the projectile are granted).
- The lock: a small component on the blocking object that checks the unlock flag, with a
  readable look (players must see a lock before they have its key).
- Ability-get screen: reuse `UI/AbilityGetUI`.
- Input through `PlayerInput` only.

## 3. Feel checklist

- Responsive on the first frame of input; buffered like jump and dash.
- Readable from far away (silhouette, light, sound).
- Cancels and combos with existing moves are deliberate, not accidental.

## 4. Finish

"How to test in Unity", update the abilities table in `Docs/DESIGN_COMBAT_ECONOMY.md`,
commit on a feature branch.

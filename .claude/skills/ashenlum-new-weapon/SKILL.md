---
name: ashenlum-new-weapon
description: Design and build a new weapon for Ashenlum (or convert an existing attack into one). Use when Ahmad asks for a new weapon, a new combat style, a weapon upgrade, or changes to how a weapon feels.
---

# New weapon for Ashenlum

Read `Docs/DESIGN_COMBAT_ECONOMY.md` §2 first. A weapon is mostly data
(`WeaponDefinition`) plus at most one new `WeaponTrait`. If the weapon system does not exist
yet, build it first (that section says how), converting the current sword into the
"Ember Blade" definition with its numbers unchanged, and test that nothing feels different.

## 1. Design it before code (write this in the reply, 10 lines max)

- **Fantasy in one line** ("slow scythe that heals you when you are almost dead").
- **Role:** what it is better at than the Ember Blade, and what it is worse at. A weapon
  that is better at everything is a bug.
- **Three forms:** what changes at Steady (> 66%), Kindled (33–66%), Ember (< 33%). The
  Ember form must change *behaviour*, not only numbers — that is the game's hook.
- **Numbers per tier:** damage, swing cooldown, hitbox size, combo length. Start from the
  Ember Blade (2 / 3 / 5 damage, 0.2 s cooldown) and move at most two numbers far.
- **How the player gets it:** price and where (smith, chest, boss), and which region.
- **Speedrun impact:** does it open a skip? If yes, is that fun or broken?

## 2. Feel checklist (a weapon lives or dies here)

- Anticipation: heavy weapons get a visible wind-up (2–4 frames); light ones none.
- Hit stop: 0.03–0.06 s on hit, longer for heavy weapons, via `TimeManager`.
- Screen shake on heavy hits only; small amplitude.
- Knockback on enemies and recoil on the player match the weapon's weight.
- The hitbox matches the visible slash. Draw it with the existing gizmo and check.
- Every hit has a sound (`SoundId.HitDealt` / `Kill`) and a visible spark.

## 3. Build

1. `WeaponDefinition` asset under `Assets/Data/Weapons/`, registered in `GameAssetDatabase`.
2. Behaviour that numbers cannot express → a new `WeaponTrait` subclass with a short
   "why" comment. Reuse `PlayerCombat.HitFilter` and `IDamageable` for any extra damage.
3. Ownership and equip: `GameRunProfile.ownedWeapons` / `equippedWeapon` (+ `RunSave`,
   `ToSave`, `ApplySave`; old saves default to the Ember Blade).
4. Shop entry or pickup, priced per `DESIGN_COMBAT_ECONOMY.md` §4.
5. Art through `Docs/ART_PIPELINE.md`; log it in `Docs/ASSET_LOG.md`.
6. `.meta` files for every new `.cs` and asset.

## 4. Finish

- "How to test in Unity": where to get the weapon (F1 cheat menu), what to look for at each tier.
- A one-line entry in `Docs/GDD.md` §5 table.
- Commit on a feature branch.

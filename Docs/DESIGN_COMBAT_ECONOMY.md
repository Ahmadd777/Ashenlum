# Weapons, abilities, items, economy and the map

Version 0.1 (2026-12-22). Proposal for Ahmad to approve; implement in the order of
`Docs/PLAN.md`. Every system here serves the hook: **the closer you are to death, the
stronger you get**.

## 1. The problem this fixes

Lumens buy almost nothing today (three talismans, three strength levels, insurance
bundles), so collecting them means little. A metroidvania economy works when the player
always has something they want and cannot yet afford, and has to choose.

## 2. Weapons — every weapon has three forms

Five weapons. Each one changes how it behaves at each stability tier (Steady > 66%,
Kindled 33–66%, Ember < 33%), so "which weapon" and "how low do I dare to go" are one
decision. Weapons are bought from a smith NPC or found; equip only at rest points.

| Weapon | Feel | Steady | Kindled | Ember |
| --- | --- | --- | --- | --- |
| Ember Blade (starting) | Balanced sword | 3-hit combo | Faster swings | Slash leaves a short burning arc |
| Ash Scythe | Slow, wide, reaches above and below | Wide arc | Arc grows | Each hit restores 1% health ("harvest") |
| Cinder Fists | Very fast, very short | 4-hit chain | Chain gets a 5th hit | Last hit of the chain explodes |
| Lumen Spear | Long reach, thrust and dash-lunge | Thrust | Lunge on attack while dashing | Thrust pierces every enemy in the line |
| Twin Shards | Fast daggers, backstab bonus | Double damage from behind | Short invisibility after a backstab | Every hit throws a small shard forward |

### What is built (2026-12-22)

`Weapon : ShopGood` in `Scripts/Player/Weapons`, made by **Ashenlum > Items > Build items**. No trait classes:
a weapon is numbers (reach, width, damage, rate) plus three optional behaviours (lunge, lance, chain), and
`equippedWeapon == null` is the blade. Damage one target loses in 3 s, from `Playtest.Spar`, strength 3:

| Weapon | Price | Full health, near / 6 units | Below 33%, near / 6 units |
| --- | --- | --- | --- |
| Ember Blade | start | 64 / 0 | 95 / 0 |
| Lumen Spear | 500 | 54 / 48 | 118 / 102 (thrown, reaches 9) |
| Cinder Fists | 350 | 84 / 0 | 127 / 0 |

Spear: a strike straight after a dash does double (12 to 24). Run `Spar` again after touching any number.
**Moonless Katana** (added 2026-12-22, 650 lumens): stop swinging for 0.9 s and the next cut is drawn: 2.5 times
the damage, longer, with a step forward. Near death it is ready sooner and echoes.

Still to do: Ash Scythe, Twin Shards, weapon upgrades. The plan below is the original one.

### How to build it (for Claude)

- `WeaponDefinition : ScriptableObject` — id, name, icon, price, per-tier: damage, swing
  cooldown, hitbox size/offset per direction, combo length; plus a list of `WeaponTrait`s.
- `WeaponTrait : ScriptableObject` (abstract) with hooks `OnSwing`, `OnHit`, `OnComboEnd`,
  each told the current tier. Traits are where "burning arc", "harvest", "pierce" live, so a
  new weapon is mostly data plus at most one new trait.
- `PlayerCombat` reads the equipped `WeaponDefinition` instead of its own damage/size/rate
  fields (keep those as the Ember Blade's numbers). Strength upgrades still add on top.
- `GameRunProfile`: `ownedWeapons` (List<string>), `equippedWeapon` (string, default the
  blade's id) + `RunSave` + `ToSave`/`ApplySave`. Register weapons in `GameAssetDatabase`.
- Equip UI: a weapon row in the rest-point loadout, next to talismans.

## 3. Abilities — keys to the map, with an Ember twist

| Ability | Opens | Ember twist | Status |
| --- | --- | --- | --- |
| Dash | Gaps | Flare Dash burns enemies | Built |
| Wall Jump | Vertical shafts | — | Built |
| Double Jump | High ledges | Second jump releases a downward flame burst | Built (twist new) |
| Light Bolt | Far switches | Bolt pierces | Built (twist new) |
| Light Tether | Swing from lanterns across chasms | Tether to an enemy pulls it to you | New |
| Light Dive | Breaks cracked floors | Landing shockwave grows: 2.5 / 3.5 / 5 units | Built, found in the Mire |
| Lantern | Reveals hidden platforms in the dark | Lantern light burns enemies | New |

Every new ability = one new lock type placed in earlier regions *before* the player has it,
so the world fills with places to come back to.

## 4. Items and sinks

| Sink | Price idea | Why it works |
| --- | --- | --- |
| Weapons (4 to buy) | 300 – 900 | Big goals per region |
| Weapon upgrades (3 per weapon) | 150 / 300 / 500 | Keeps lumens useful all game |
| Talisman notches (start 2; a third is 400 in the shop, a fourth is in the Mire vault) | 400 | Builds get more interesting |
| Talismans (15, some found) | 100 – 400 | Choice of playstyle |
| Area charts (built, one per region) | 60 / 80 / 100 | Cheap, early, always wanted |
| Map markers (pins for benches, shade) | 40 each | Small sink for explorers |
| Lumen bundles (insurance) | as now | Risk management |

Rule of thumb for prices: a region's shop should cost about 1.5× the lumens a thorough
player collects there, so not everything can be bought — the player chooses.

## 5. The map

**Controls:** keyboard **M** toggles the map. Pad: **tap View** = inventory, **hold View**
(0.3 s) = map while held. Opening the map pauses like other panels.

**What it shows:**
- Rooms the player has visited, drawn as filled rectangles; the current room highlighted;
  a dot for the player.
- Rooms of a region whose area map was bought, drawn faint until visited.
- Icons: rest points, shops, scene doors, the shade (from `dropScene` / `dropPosition`).
- The region name and the percentage explored.

**How to build it (for Claude):**
- Every room already has a `CameraRoomBounds` with a `BoxCollider2D`: that collider *is*
  the room's rectangle on the map. Room id = `scene/roomObjectName`.
- An Editor-only baker (`Tools/Ashenlum/Bake Map`) opens every gameplay scene, reads each
  `CameraRoomBounds` collider, and writes a `MapData` ScriptableObject: per room its id,
  scene, rect, and region. A `MapLayout` per scene gives the offset that places that scene
  on one world map, so scenes line up where their doors connect.
- `GameRunProfile.visitedRooms` (List<string>) and `ownedAreaMaps` (List<string>) +
  `RunSave`, marked visited when `CameraManager` switches to a room.
- `MapUI` draws from `MapData` + the save, in a panel that registers with `UIState` and
  `TimeManager` like the others.

## 6. Order of work

1. Map (players get lost without it — refund risk in the first two hours).
2. Weapon system with the Ember Blade converted to a `WeaponDefinition`, then the Ash Scythe.
3. Talisman notches + area maps in the shop (cheap, immediately fixes the economy).
4. Remaining weapons, then the new abilities one region at a time.

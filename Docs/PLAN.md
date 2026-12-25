# Ashenlum — the plan

**2026-12-25: the order of work is now `Docs/study/PLAN.md` section 4. What is below is the older plan and only holds where that page says nothing.**

Owner: Ahmad (solo, with Claude). Goal: a commercial Steam release that sells thousands of
copies and earns strong reviews. Hamza built most of the first version; get his written
consent to the transfer of his rights before the first sale.

Full plan in Arabic (store, market numbers, sources):
https://claude.ai/artifact/CC8Z3tLC5VB52sZpYZLD6b

## Targets

- 8–12 hours first playthrough, price $12–15.
- 20–30k Steam wishlists at launch.
- Everything visual and audio is AI-generated and disclosed (see `ART_PIPELINE.md`).
- Signature mechanic: Ember Forms (see `GDD.md` §7).

## Schedule (aggressive)

| Phase | When | Done when |
| --- | --- | --- |
| 1. Foundation | Jan 2027 | Gamepad, timer and Ember Form tested in Unity; AI art pipeline proven on one room and one character; GDD world map approved |
| 2. First hour at final quality | Feb–Mar 2027 | First two regions + one boss with final art, music and effects; Steam page live (capsule, screenshots, short trailer) |
| 3. Demo and Next Fest | Apr–Jun 2027 | Free demo public by mid-April; registered for Next Fest (deadline Apr 25); Next Fest June 14–21 |
| 4. Build the rest | Jul–Sep 2027 | All regions, bosses, abilities, music; speedrun mode |
| 5. Polish and launch | Oct 2027 | Closed beta, bug fixing, first translation, launch, patches in the first two weeks |

If the June Next Fest is missed, take the next one and launch in early 2028.

## Task list — Phase 1 (do these in order)

1. **Open the project in Unity, let it compile, fix any errors** from commit e7245c9
   (Input/GameInput.cs, Input/GamepadSupport.cs, Input/RunTimerUI.cs, Player/EmberForm.cs).
2. **Test with a gamepad**: A jump, X attack, B dash, Y ability, LB heal (hold), RB interact,
   View inventory, Menu pause; menus navigable with stick + A, closed with B.
3. **Test the run timer** (F7): stops in pause and during scene loads, survives save/load.
4. **Test the Flare Dash**: F1 cheat menu → health below 33% → dash through an enemy.
5. **Button prompts per device**: `UI/ControlsHint.cs` shows pad buttons when
   `GameInput.UsingGamepad` is true.
6. **Settings**: a toggle for the run timer, and a "speedrun mode" toggle that makes all
   dialogue skippable.
7. **Release safety**: the F1 cheat menu only in the Editor and development builds
   (`#if UNITY_EDITOR || DEVELOPMENT_BUILD`).
8. **Ember Forms, next pieces**: Kindled tier (33–66%) dash refills faster; Ember tier
   (below 33%) attacks leave short-lived burning ground.
9. **AI art test**: one room and the player character through `ART_PIPELINE.md`, rigged
   with Unity 2D Animation, logged in `ASSET_LOG.md`.
10. **World map**: turn GDD §6 into a graph of regions and ability gates for approval.

## Task list — the world (Ahmad's priority, alongside Phase 1)

Design: `Docs/REGIONS.md`. Order and details: `Docs/START_HERE.md` "Do now".

- [ ] W1. Witch's Mire: room list ✓, design review ✓, scene ✓, connected ✓ → **waiting for Ahmad to play and approve**
- [x] W2. Map screen (task 11 below)
- [ ] W3. Cinder Works: plan ✓ (`Docs/regions/CinderWorks.md`), scene ✓, art ✓, connected to the Mire ✓, every path walked by script ✓ → **waiting for Ahmad to play**. Forge Warden ✓ (gives Wall Jump), way out to Ashfall ✓ (one way). Left: Ember Seal 2 (with W7)
- [ ] W4. Shattered Spires: scene, art, three enemies, boss ✓ (`Docs/regions/Spires.md`) → **waiting for Ahmad to play**
- [ ] W5. Dim Archive: scene, art, enemies, boss ✓ (`Docs/regions/DimArchive.md`) → **waiting for Ahmad to play**
- [ ] W6. Mirror Lake: scene, art, enemies, boss ✓ (`Docs/regions/MirrorLake.md`) → **waiting for Ahmad to play**
- [x] W7. Seal door ✓ (`SealGate.cs`, in the Hollow, before the King; opens after the five bosses). The Last Stair (`AscentBuilder.cs`, scene `Ascent`): one room for every region he crossed
- [x] W9. Gentle Mode in Settings (hits hurt half as much); no stagger costs a late boss more than a sixth of its health; pictures compressed
- [x] W8. Weapons stand in graves (`WeaponShrine.cs`: Hollow, Mire, Cinder Works); a smith in the Cinder Works sells strength

## Task list — Phase 1b: content systems (after Phase 1)

Design: `Docs/DESIGN_COMBAT_ECONOMY.md`. Use the project skills in `.claude/skills/`.

11. ✓ **Map**: baker, `MapData`, visited rooms in the save, `MapUI` (M / hold View), icons, % explored.
12. ✓ **Weapon system**: `Weapon`, with Lumen Spear and Cinder Fists; the blade is unchanged at full health.
13. ✓ **Economy quick fix**: more talisman sockets, area charts and five talismans.
14. **Ash Scythe**, then Twin Shards, one at a time (`/ashenlum-new-weapon`).
15. **Ember twists** for Double Jump and Light Bolt.

After each task: a short "how to test in Unity" note, then commit.

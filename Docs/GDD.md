# Ashenlum — Game Design Document

Version 0.1 (2026-12-21). A proposal to argue with: every item below is a suggestion
until Ahmad approves it. Approved items get ✅.

## 1. Pitch

A 2D metroidvania where **the closer you are to death, the stronger you get**.
You play an unstable spark of light in a world of ash, ruled by a king who allows only
perfect light to exist.

- Genre: 2D action metroidvania. Reference points: Hollow Knight, Ender Lilies, Nine Sols.
- Target: 8–12 hours for a first playthrough, more for 100%. Price around $12–15.
- Platform: Windows on Steam, playable on Steam Deck. Keyboard/mouse and gamepad.

## 2. Story

Light fell from the sky. One creature took the most of it and named himself the King of
Light. He decided that only perfect creatures may live in his world. The player is the
opposite: a small creature whose light is unstable — what is left over, like an ember in
ash. The name says it: *Ashen* (ash) + *Lum* (lumen, light). Money in the game is lumens,
because it is made of light.

## 3. Pillars

1. **Risk is power.** Low health = stronger, bigger hits (stability tiers above 66%,
   above 33%, below). Every system offers a choice between safety and power.
2. **A world that opens up.** Each ability unlocks old places; shortcuts reward exploration.
3. **Fair, readable combat.** Every enemy attack is telegraphed; every death is the player's fault.
4. **Fast to replay.** Tight movement, skippable text, an in-game timer — friendly to speedrunners.

## 4. Core loop

Explore → fight → collect lumens → rest (save, heal, equip talismans) → reach a boss →
earn an ability → open new paths. On death: lumens stay in your shade; hit it twice to
take them back; die on the way and they are gone.

## 5. Already built (December 2026)

| System | Status |
| --- | --- |
| Movement: run, jump with coyote time and buffer, dash, double jump, wall jump, pogo | Built |
| Stability (damage 2 / 3 / 5, bigger hitbox at low health) | Built |
| Burst heal (hold, heals 20%, damages nearby enemies) | Built |
| Shade on death, rest points with fast travel, 3 save slots | Built |
| Shop: talismans, strength (3 levels), lumen bundles, area charts, a third talisman socket, weapons | Built |
| Weapons: Ember Blade, Lumen Spear, Cinder Fists | Built |
| Light Dive (down + dash in the air): breaks cracked floors | Built |
| Map screen (M / hold View) | Built |
| Bosses: Secretary Bird, King of Light (7 attacks, 3 phases, punish) | Built |
| Enemies: Kiwi, Pigeon, Harpy, Witch, Ceiling Shooter | Built |
| Gamepad, in-game run timer | Added on `feature/gamepad-and-timer` |
| Music | First version: a track and an air per region, one per boss, drums near death (`MusicDirector`) |
| Menu navigation by gamepad, button prompts per device | Missing |

## 6. World (proposal)

**Superseded by `Docs/REGIONS.md`** (final ability order, connections and region details).
The table below is the first draft, kept for history.

Seven regions plus the throne. Each region brings: its own palette and light colour,
3–5 new enemies, a boss, an ability or key, and one new hazard.

| # | Region | Hazard / idea | Boss | Reward |
| --- | --- | --- | --- | --- |
| 1 | Ashfall (today's `Start`) | Falling ash, first lessons | — | — |
| 2 | Verdant Hollow (today's `Right`) | Waterfalls, breakable walls | Secretary Bird | Dash |
| 3 | Witch's Mire | Poison water, portals | The Witch | Light Bolt (projectile) |
| 4 | Cinder Works | Steam vents that launch you, heat | Forge Warden | Wall Cling |
| 5 | The Dim Archive | **Darkness drains your light** (the hook as a place) | The Hollow Librarian | Lantern: reveals hidden platforms |
| 6 | Shattered Spires | Wind, long vertical climbs | Harpy Matriarch | Double Jump |
| 7 | Mirror Lake | Enemies that copy your moves | Mirror Knight (uses your stability against you) | Ember Seal 5 (Light Dive is now in the Mire) |
| 8 | Throne of Light (today's `Finish`) | — | King of Light | Ending |

Order of abilities = order of locks on the world map. Draw the world as boxes and arrows
before building rooms; build rooms as grey boxes before art.

## 7. Signature mechanic: Ember Forms

Most games give a small damage bonus at low health. Ashenlum makes the low-health player a
different fighter: each stability tier changes what your moves *do*.

| Tier | Name | What changes | Status |
| --- | --- | --- | --- |
| Above 66% | Steady | Normal moves | Built |
| 33–66% | Kindled | Faster swings, bigger slashes, dash refills 1.5× faster (also below 33%) | Built |
| Below 33% | Ember | **Flare Dash**: the dash burns every enemy it passes through and bursts at the end if it hit anything. The player glows orange while flaring. Every swing sets the floor under it alight for 1.5 s (`Player/BurningGround.cs`, placeholder look). Planned: pogo explodes | Flare Dash and burning ground built (`Player/EmberForm.cs`) |

Why this one first: it grows out of a system that already works, it reads instantly in a
10-second clip, and it gives speedrunners a reason to stay at low light.

## 7b. Movement that grows ✅

Ahmad's rule (2026-12-21): **movement must keep getting faster, smoother and more fun the
further you play.** The best metroidvanias do this; Ashenlum makes it a system, not a side effect.

| Layer | What it does | Status |
| --- | --- | --- |
| Growth | Every movement ability owned: +6% run speed, +8% acceleration (start and stop sharper, so speed never feels floaty) | Built (`Player/MovementFlow.cs`) |
| Flow | Air dash, double jump, wall jump and pogo each add a stack (max 5, +5% top speed each, eased in). Running keeps it; standing still drains it one stack at a time; any hit wipes it. Full flow shows the dash trail | Built (`Player/MovementFlow.cs`) |
| Momentum carry | Jump during a dash: the dash ends and 55% of its speed carries into the jump, +10% per ability owned (never slower than a run). A ground dash keeps its ground jump | Built (`PlayerMovement.TryDashJump`) |
| Light rails | Ember-tier only: streaks of light on walls and ceilings you can dash along (`LightRail` + `RailRider`). Jump off to reset air jumps; leaving gives a dash back | Built |

All numbers are `[SerializeField]` on `MovementFlow` for tuning in the Inspector.

## 7c. Beyond the usual metroidvania (proposals, in build order)

Each one grows from "the closer you are to death, the stronger you get" and can be shown in
a 10-second clip, which is what sells a game on Steam.

1. **Light Rails** (Ember tier only): at low light the player sees streaks of light on walls
   and ceilings and can dash along them. Some shortcuts exist only for a player brave
   enough to stay near death. One rule, a whole hidden layer of the map.
2. **Echo of your last run** ✅ (`Managers/RunEcho.cs`): your shade replays your path from the run where you died, as
   a ghost. Beat it to the shade and you get a lumen bonus. Speedrunners race themselves
   without leaving the game.
3. **The King watches** ✅ (`Managers/KingWatch.cs`, `Enemy/LightHunter.cs`): the King of Light reacts to how you play. Heal a lot and his
   enemies get shields; stay low and he sends the Light Hunter (§7 idea 1). The world
   adapts to your style, so two players tell different stories.
4. **Light you spend:** lumens light the dark rooms of the Dim Archive. Spend money for
   safety, or keep it and walk in the dark. Money becomes a movement choice.
5. **Rest points that remember:** resting replays the last 10 seconds before you sat down
   as a short highlight, so the best moments of a run show up on their own and invite a clip.

### Next signature ideas, in order

1. **Light Hunter:** when your light stays low too long, the King sends a hunter that follows
   you between rooms and cannot be killed until you reach a rest point. Risk with a clock on it.
2. **Darkness drains light** (the Dim Archive): dark rooms slowly take health; light sources refill it.
3. **Shade ally:** reclaim your shade while at low light and it fights beside you for a short time.

## 8. Ideas that serve the hook

- Abilities that cost light (health) to use, stronger the lower you are.
- Doors that open only when your light is low.
- Bosses that punish healing, and bosses that punish staying weak.
- A darkness meter in the Dim Archive: stand in light to refill.
- Talismans that bend the stability rules (list below).

### Talisman ideas (15)

1. +25 max health (built). 2. +1 dash (built). 3. Stronger burst heal (built).
4. Ember Heart (built): tiers start 12% earlier (78% / 45%), hits hurt 25% more.
5. Last Light (built): once per rest, a killing blow leaves you at 1 health.
6. Ash Skin: take 1 less damage while above 66%.
7. Lumen Magnet: pick up lumens from further away.
8. Greedy Flame (built): double lumens below 33% health, half above 66%.
9. Steady Hand: no stability bonus, but healing is twice as fast.
10. Spark Trail: dashing leaves a damaging trail at low health.
11. Shade Pact: your shade keeps half the lumens if you die again.
12. Swift Ember (built): 35% faster swings below 33%, a little slower above 66%.
13. Mirror Shard: the first hit in each room is reflected.
14. Kindling (built, found in the Mire hut): a kill below 33% gives 5 health, never out of ember.
15. Pathfinder: shows hidden walls on the map.

## 9. Speedrun features

- In-game timer without loads and pause (built; F7 shows it).
- Speedrun mode: timer on screen, all dialogue and cutscenes skippable.
- Per-boss best times; a boss rush unlocked after the ending.
- Categories to publish at launch: Any%, 100%, Low Light% (never heal above 33%).
- Allow sequence breaks that skilled players find; do not patch them out.

## 10. Open questions

- Final region count and names.
- Price after demo feedback.
- Which ending(s): one, or a second ending for the Low Light path?

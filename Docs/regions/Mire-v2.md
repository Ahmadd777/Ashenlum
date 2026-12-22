<!-- Built 2026-12-22 by Assets/Editor/MireBuilder.cs. One of ten designs from an arena run mike stopped to save usage; picked by reading, not by a tournament.
Add from another of the ten: no ledge floats. Every one stands on stilts, hangs on ropes or grows from a wall. -->

# Witch's Mire: the new map

## 1. The idea

**The swamp is dark because its lamps are hungry. You light them with your own life.**

Every lamp in the Mire is dead. Press Interact on one and it drinks 30 health, never the last point. It then burns forever and wakes the ground around it: lilies open, reeds part, a spore cap swells, a flooded street drains.

In the first big cavern sits the witch's hut. Three great lamps lie in three arms of the map, in any order. When the third burns, **the hut stands up on its heron legs. It was sitting on the way down to the Mire Mother.**

This is the game's hook as a map. Paying makes you weaker, so stronger. Light all three without resting and you go 100 → 70 → 40 → 10: you enter the last stretch below 33%, with Flare Dash and the Light Rails awake. Rest in between and you go safely, but slower.

**Why the old map felt empty:** large boxes, the same floating grass block everywhere, one road from left to right, and nothing that answered the player. The new rule: *every screen has something that reacts, something to choose, and a shape no other screen has.*

## 2. The map

```
                 [8 CANOPY  lamp 2]--reeds--+
                    ^ spore launch          | long fall
[1 Way In]-[3 Gate]-[4 THE SITTING HUT]-----[9 Crossroads]--[10 DROWNED STREET lamp 3]
[2 Ashfall Rd]       |            |                                     | one-way door
    ^ reeds          v            v only when the hut stands            v
    +--[6 Lamp Well]-[5 Larder]  [11 Under the House]-[12 Roots]-[13 Causeway]-[14 Spore Hall]
          lamp 1       [7 Cellar]                                       | spore launch
                                                     [15 Last Rest]-[16 NEST]-[17 Beyond]
```

- **Main path:** 1 or 2 → 3 → 4 → three arms in any order → 4 → 11 → 12 → 13 → 14 → 15 → 16.
- **Loops:** each arm ends somewhere new. Lamp Well throws you up to the Ashfall Road. Canopy drops you into the Crossroads. Last Rest opens a door into the Street.
- **Rest points (2):** (51, 0) and (251, 1), with today's IDs.
- **Way out from the boss:** 15 → door → 10 → 9 → 4 → 3 → 1, or 4 → 5 → 6 → 2 for Ashfall. The descent 11–14 also works backwards.
- **Later abilities:** the Light Bolt opens the thorn nook and Beyond. Wall Jump turns the long fall into a lift. The Cellar's east wall (80, -38) is kept free for the Mirror Lake shortcut.

## 3. Terrain, ready to paste

Replaces the carving and ledges in `MireBuilder.Terrain()`. Order matters. A floor written as "y" is where the feet stand.

```csharp
Fill(-60,-80,400,90);
// 1, 2, 3 unchanged
Carve(-14,0,22,5); Carve(3,6,22,8); Carve(-14,-12,10,-8); Carve(11,-12,18,-1);
Carve(23,0,45,2); Carve(31,-3,36,-1);
// 4 The Sitting Hut, thorn nook
Carve(46,-20,120,18); Carve(58,19,99,24); Fill(100,10,120,18);
Fill(46,-4,58,-1); Fill(46,-7,52,-5);
Carve(66,-23,80,-21); Fill(81,-20,83,-19); Fill(84,-20,102,-17); Fill(103,-20,104,-19);
Carve(105,-23,110,-21); Fill(111,-20,120,-5);
Carve(36,11,45,16); Fill(46,7,56,10);
// 5 Larder, 6 Lamp Well, 7 Cellar
Carve(48,-38,55,-21); Carve(30,-38,47,-30); Carve(34,-29,43,-27);
Carve(4,-44,29,-34); Fill(26,-44,29,-42); Carve(10,-47,19,-45);
Carve(20,-33,27,-8); Carve(19,-12,19,-8);
Carve(4,-33,6,-25); Carve(-8,-30,3,-25);
Carve(56,-38,57,-36); Carve(58,-38,79,-30); Carve(63,-41,74,-39);
// 8 Canopy and the long fall
Carve(60,25,68,30); Carve(58,31,149,48); Carve(74,49,132,54);
Carve(81,28,100,30); Fill(101,31,103,31); Fill(104,31,116,35);
Carve(119,28,132,30); Fill(117,31,118,31); Fill(133,31,149,39);
Carve(150,9,157,48); Carve(140,13,149,17);
// 9 Crossroads, 10 Drowned Street
Carve(121,-4,133,1); Carve(134,-4,158,8);
Carve(159,-4,226,18); Carve(165,19,215,23); Carve(164,-7,212,-5); Carve(227,-4,233,0);
// 11 Under the House, 12 Root Gallery, 13 Causeway, 14 Spore Hall
Carve(90,-25,95,-17); Carve(84,-34,118,-26);
Carve(119,-34,162,-12); Carve(127,-37,148,-35); Fill(151,-34,156,-30); Fill(157,-34,162,-26);
Carve(163,-22,200,-11); Carve(169,-25,194,-23);
Carve(201,-26,233,-12); Carve(234,-26,241,9);
// 15 Last Rest, 16 Nest and 17 Beyond (unchanged)
Carve(242,1,262,9); Carve(263,1,267,6); Carve(268,1,310,19); Carve(311,1,323,6); Carve(324,1,338,10);

// Ledges (from x, to x, walkable y)
Ledge(16,18,-8); Ledge(11,12,-4);                                         // 2
Ledge(59,63,-5); Ledge(65,69,-10); Ledge(60,64,-15); Ledge(75,80,-6);     // 4 west
Ledge(104,107,-12); Ledge(108,110,-8);                                    // 4 east
Ledge(48,50,-23); Ledge(53,55,-28); Ledge(48,50,-33);                     // 5
Ledge(104,111,49);                                                        // 8 perch
Ledge(168,174,0); Ledge(179,185,3); Ledge(190,193,7); Ledge(197,203,3); Ledge(207,210,0); // 10
Ledge(94,95,-20); Ledge(90,91,-24); Ledge(92,95,-29);                     // 11
Ledge(129,133,-30); Ledge(137,142,-27); Ledge(145,148,-30);               // 12
Ledge(216,220,-16);                                                       // 14
```

## 4. Rooms

Size is width × height at the widest. Every exit needs **Dash only** unless marked. G = Gulper, M = Gloommoth, W = Witch.

### 1. The Way In: x -14..22, y 0..8 (37 × 9)
**Purpose:** calm. **Exits:** Verdant Hollow (6, 1); shaft down to 2 at x 11..18; east to 3.
**In it:** three small lamps at x 8, 13, 20, two dead, the last lit. You walk toward the only light. Watching Eyes at (15, 1) shut as you come near.

### 2. Ashfall Road: x -14..18, y -12..-1 (33 × 12)
**Purpose:** second way in. **Exits:** Ashfall (4, -11); up to 1; a reed wall at x 20 that only Lamp 1 opens.
**In it:** lit lamp (7, -12). Light leaks through the reeds, so the player sees a road he cannot take yet.

### 3. Dash Gate: x 23..45, y -3..2 (23 × 6)
**Purpose:** the lock, unchanged. The 15-damage bog stays at x 31..36. **Exits:** 1, 4. Lit lamp (41, 0).

### 4. The Sitting Hut: x 46..120, y -23..24 (75 × 48)
**Purpose:** landmark, hub, rest, first lesson.
**Exits:** 3 at (46, 0); 5 by the hole at x 48..55, y -20; 8 by the ceiling hole at x 60..68 (needs the Shore Lamp); 9 at (120, -4); 11 through x 90..95 (needs the hut to stand).

- **Shelf** (floor 0): rest point (51.5, 0) and the **Shore Lamp** (57, 0). The first payment is two steps from a free heal, so the lesson costs nothing.
- The Shore Lamp wakes a **lily** (67..72, y 5) and a **spore cap** (61..67, y 9). The cap throws you 26 tiles, through the roof and out under the moon. That launch is the room's big moment.
- **Island** (x 84..102, floor -16) with the hut at x 93. Its porch covers the hole, and the player walks across it without knowing.
- **Two ways over:** ledges -5, -10, then the tree branch (75..80, -6) and a jump to the island, dry and fast. Or wade the bog (x 66..80).
- **East:** a broken boardwalk (-12, -8, -4), taken at a run.
- **Hut door:** before, "Nobody answers." After it stands, the porch is at y -10 and the door is open: talisman.
- **Thorn nook** (36..45, floor 11): reached by steering left off the spore cap. *Light Bolt.* Money box (39, 11).

**Enemy:** M (88, 2), drifting past the hut, seen long before it matters.
**Scenery:** hanging tree at (78, -23) scale 1.7, holding the branch ledge; lily stems rising from the bog to y 5 and 9; hanging roots at (62, 25), (80, 25), (95, 25), (110, 10); reeds on x 56..65 and 84..88; foreground tree (47, -21); eyes at (54, -19).

### 5. The Larder: x 30..55, y -38..-21 (26 × 18)
**Purpose:** meet the Gulper alone. **Exits:** shaft up to 4; west to 6; cracked wall at x 56 to 7.
**In it:** G (39, -38) on 18 tiles of flat ground under a dome. Hanging cages at (36, -26), (41, -26), one still swinging. Lit lamp (46, -38).

### 6. The Lamp Well: x 4..29, y -47..-8 (26 × 40)
**Purpose:** arm 1: pay, then fly. **Exits:** 5 by the step (26..29, y -41); up the shaft x 20..27 to 2.

- Pool x 10..19 (bottom -47): jump it or wade it. M (15, -36) hovers above.
- **Lamp 1** (6, -44). It wakes a **spore cap** (21..26, y -42.5) at the bottom of the shaft and parts the reed wall at x 20. The cap throws you 32 tiles up to the Ashfall Road.
- **Ember secret:** Light Rail (5.5, -41) → (5.5, -28) straight up from the lamp. Steer left into the nook (-8..3, floor -30). Money box (-3, -30).

**Scenery:** roots at (12, -33), (24, -7); eyes at (9, -43); feathers falling down the shaft.

### 7. The Cellar: x 56..79, y -41..-30 (24 × 12)
**Purpose:** secret, in the direction nobody is going. **Exit:** the cracked wall only.
**In it:** pool x 63..74, M (68, -33), a small nest with eyes (77, -38), money box (78, -38). Hint: eyes glow through the crack.

### 8. The Canopy: x 58..149, y 28..54 (92 × 27), plus the fall x 150..157, y 9..48
**Purpose:** arm 2: open sky and speed. **Exits:** 4 by the hole; 9 by the fall, one way (*Wall Jump* later makes it two-way).

- **Lantern Line:** bog x 81..100, 20 wide. Four hook lanterns to pogo at x 84.5, 89, 93.5, 98, y 34.5. Miss, and you wade out by the step at x 101. Nobody is stopped, but the skilled never touch the water.
- **Stump** (104..116, floor 36): M (110, 42).
- **Rotten Boughs:** breaking platforms at (120..122, y 37), (126..128, y 39), then the terrace. A fall means wade left and retry. M (126, 46).
- **Terrace** (133..149, floor 40): W between x 137 and 144, guarding **Lamp 2** (146, 40). The lamp parts the reed wall at x 148.
- **Ember secret:** Light Rail (132, 46) → (113, 51) to the **Moon Perch** (104..111, y 49). Reward: Strength upgrade.
- **The long fall:** 44 tiles to the Crossroads. Hold left on the way down and you land in a nook (140..149, floor 13) with a money box (142, 13).

**Scenery:** the moon at its largest. On the far hills **another hut walks slowly away**, the clue to the region's secret. The first time you reach the stump, the Mother's shadow crosses the moon. Trees at (72, 31), (108, 36), (135, 40); roots along y 54.

### 9. The Crossroads: x 121..158, y -4..8 (38 × 13)
**Purpose:** choice and breath. **Exits:** 4, 10, and the fall above x 150..157.
**In it:** G (141, -4). A signpost at (134, -4) with four arms: moon, frog, house, and one scratched out. Lit lamp (129, -4); tree (153, -4).

### 10. The Drowned Street: x 159..233, y -7..23 (75 × 31)
**Purpose:** arm 3: rooftops or poison. **Exits:** 9; one-way door at x 229.5, opened **from the east side only**.

- Bog x 164..212. Five sunken houses, roofs at 0, 3, 7 (bell tower), 3, 0. Dry roofs with enemies, or wade behind the walls and lose about 4 health.
- M (183, 12) over the second roof. W on the fourth, between x 198 and 202; its bolt sweeps the roof you want.
- East bank (213..226): G (222, -4), then **Lamp 3** (224, -4). **The bog drains away.** The street is dry forever, and two money boxes appear on its floor at (182, -7) and (200, -7).
- **Ember line:** Light Rail (204, 10.5) → (168, 10.5) crosses the street home in just over a second.

**Scenery:** house fronts under each roof, some windows lit; roots at (175, 24), (205, 24); reeds on both banks.

### 11. Under the House: x 84..118, y -34..-17 (35 × 18)
**Purpose:** silence before the exam. **Exits:** up between the hut's legs to 4; east to 12.
**In it:** no enemies. Claw marks and old eggshells, cages at (100, -26), (108, -26), dead lamps in a row at x 98, 103, 108. Money box behind you (85, -34), for whoever looks left first.

### 12. The Root Gallery: x 119..162, y -37..-12 (44 × 26)
**Purpose:** test both enemies at once. **Exits:** 11; 13 at (163, -22).
**In it:** G (117, -34) in the doorway; pool x 127..148; root ledges at -30, -27, -30; M (140, -20) above them; steps at -29 and -25.
**Ember line:** Light Rail (121, -28) → (160, -19.5) flies over the whole room and throws you into the next.

### 13. The Broken Causeway: x 163..200, y -25..-11 (38 × 15)
**Purpose:** sprint. **Exits:** 12, 14.
**In it:** bog x 169..194; four breaking planks at x 171, 177, 183, 189 (3 wide, y -19) with 3-tile gaps, meant to be taken without stopping. M (182, -14) punishes a pause.

### 14. The Spore Hall: x 201..241, y -26..9 (41 × 36)
**Purpose:** last fight, then the launch. **Exits:** 13; up the shaft x 234..241 to 15 and to the door.

- Spore cap (205..211), throws 12. Steer right to a ledge (216..220, y -16): money box (218, -16).
- G (221, -26) and W between x 217 and 228: one holds the ground, one the range.
- Spore cap (234..240), throws 32: from the deepest point of the map to the boss's doorstep in one breath.

### 15. Last Rest: x 242..262, y 1..9 (21 × 9)
**Purpose:** rest before the boss. **Exits:** 14; the street door, across the shaft at (231, -4); 16.
**In it:** rest point (251, 1), lit lamps (244, 1), (261, 1), small tree (258, 1).

### 16. The Nest: x 263..310, y 1..19
Unchanged: arena, gates, boss. The Light Bolt drops here.

### 17. Beyond: x 311..338, y 1..10
Unchanged: thorns at x 323.5 (*Light Bolt*), money box (333, 1), later the Cinder Works. The lamp at (316, 1) stays lit.

**Totals:** 5 Gulpers, 8 Gloommoths, 3 Witches, 4 lamps to pay for, 9 money boxes, 1 talisman, 1 upgrade.

## 5. New pieces

| Piece | What it does | Numbers | Looks like | Exists? |
| --- | --- | --- | --- | --- |
| **Hungry Lamp** | `Interactable`. Drains, saves an event, switches on `wakes[]`, off `sleeps[]` | 30 health through `PlayerHealth.Drain`; prompt "Feed the lamp (30)"; at 1 health it still lights | Existing lamp with no glow; lit, full light, radius 10 | Art yes. New script |
| **Sleeper** | A lily or cap that is folded and not solid until woken | Opens in 0.5 s, collider on at the end. Already open on load if its lamp is lit | Lily: 6 wide pad, long stem down to the bog, rim in marsh light. Folded: a closed bud | Ledge code yes. New drawing, small script |
| **Reed wall** | A gate in a `sleeps[]` list | Colliders: (20, y -12..-7), (148, y 40..49). Bends and fades in 0.7 s | Foreground reeds, crowded | Art yes |
| **Bog drain** | Lamp 3 switches off the Street's `PoisonWater` | Surface sinks 3 tiles in 2 s | Mud line on the walls | Bog yes, 10 lines new |
| **Spore cap** | `Mushroom` prefab, thrown on touch | `touchBounceForce`: 70 = 26 tiles, 80 = 32, 42 = 12. Cap 7 wide, 1.5 thick (scale 0.85 in the Lamp Well) | Recoloured deep blue, lime gills | Yes, tint only |
| **Standing hut** | See below | Rises 6 in 3 s | Existing hut | Art 95%, new script |
| **Hook lantern** | Pogo target | `pogohit` prefab as it is (about 6 up) | Lamp head on a chain, swinging | New sprite only |
| **Watching Eyes** | Pairs of eyes in the dark | Open beyond 7 tiles, shut nearer, blink every 3–6 s. No collider | From the nest art | Small script |
| **Far hut, Mother's shadow** | Background life | Hut: 0.5 units a second. Shadow: once, 2 s | Flat silhouettes | Sprites + a mover |
| **Ledge skins** | `Ledge` takes a skin name; collider stays | roof (10), branch (4 west), plank (4 east), root (12) | Flat colour, dark outline | 4 drawings |
| **Scenery** | none | House front, bell tower, cage, signpost, eggshells | Muted; windows are the only bright part | 5 drawings |

**The standing hut.** Put a kinematic body on the hut with a solid porch: x 88..98, 1 thick, walkable y -16, so it plugs the hole. In `Tools/art/mire.js`, `hut()`, move the four leg positions from .3 .42 .6 .72 to .18 .26 .76 .84, so the feet stand on the island beside the hole. Keep scale 1.35. Sitting, it is drawn 6 lower and the rock hides its legs. Each great lamp already lit shows as one lit window; draw a third window.

When all three events are saved and the player is within 24 tiles: shake 0.5 s, rise 6 in 3 s with `MovePosition` (anyone on the porch rides up), save `mire_hut_up`. On load, if that event exists **or the Mire Mother is already beaten**, it starts standing.

**Talisman behind the hut door:** *Kindling* (GDD idea 14): a kill below 33% gives back 5 health. Needs a little code. Until then the existing `Reward` object can hand out a Strength upgrade.

To ride any rail here: jump, then dash into it below 33%.

**Light Rail, cracked wall, breaking platform, shortcut door, thorns, money box:** existing, no changes. Give the door a **new** ID, `mire_street_door`; reusing the old one would open it in old saves.

## 6. Code around it

- **Bogs** (`Poison(name, a, b, bank)`): (66,81,-20), (105,111,-20), (10,20,-44), (63,75,-38), (81,101,31), (119,133,31), (164,213,-4), (127,149,-34), (169,195,-22).
- **Cameras:** one box per room, using the sizes above; the fall, the thorn nook and the Ember nook get their own.
- **Cave wall sheets** (x, y, width, height), replacing the old Warrens, Climb and Quiet Room ones: (-10,-49,90,25), (82,-39,161,29), (120,-6,39,16), (138,10,22,22), (233,-12,30,23).
- **Dressing rule:** no more than 14 tiles of floor without a prop. Lit lamps mark the way on. Dead lamps ask a question. Never put bright colour on scenery.

## 7. Build order

Sizes are estimates for one developer with Claude.

| Step | Build | You can then |
| --- | --- | --- |
| 1 (day 1) | Terrain, bogs, cameras, enemies, rests, doors, rails, caps. Lilies open, reed walls absent, porch already raised | Run the whole map in grey and judge the shape |
| 2 (day 2) | Hungry Lamp, Sleeper, reed walls | Play the real rule |
| 3 (day 3) | Standing hut | See the moment everyone will talk about |
| 4 (days 4–5) | Lily, hook lantern, four ledge skins, house fronts | No two rooms look alike |
| 5 (day 6) | Bog drain, eyes, far hut, shadow, cages, signpost | It feels alive |
| 6 (day 7) | Rewards, Kindling, lumen trails along rails and jump arcs | Exploring pays |

If time runs out, stop after 4. The map is complete there.

## 8. What was checked, and what was not

I ran this terrain through a small movement simulator (jump, run, dash, pogo, caps) set to the measured numbers, then again with a weaker and a stronger player (jump 6.6 to 7.5 up, 13 to 17 across). **Not tested in Unity.**

| Situation | Result |
| --- | --- |
| From either door with Dash only | Every lamp, the boss and both doors are reachable |
| Any spot you can reach, including pool bottoms, with no lamps, some, or all lit | There is always a way back to both doors |
| Lamps skipped | The boss road stays shut; the way home stays open |
| Moon Perch and Ember nook without a rail | Unreachable, as intended |
| Down between the hut's legs, street door still shut | You can climb back up |
| All four rails | The body touches no rock, and you land where the text says |

By design:

- **Arriving at a lamp with 5 health:** it leaves you 1. No lamp can kill or lock you.
- **Dying after paying:** the lamp stays lit. You never pay twice.
- **Never dropping below 33%:** you miss two rewards and three fast lines, never the road.

**How to test in Unity after step 1:** enter from each door and walk to the boss and back; jump into every bog and get out; fall down the Canopy shaft holding left; ride each rail at 30 health; tune the three cap forces if the throws differ.

## 9. Assumptions

- Lamps on the main path may cost health, because the price can never kill or block.
- Rooms 1–3, 16 and 17 keep their shape, since the doors, the Gate and the arena are fixed.
- Falling does no damage, as now.

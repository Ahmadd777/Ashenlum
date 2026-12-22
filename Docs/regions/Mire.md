# Region 3 — Witch's Mire: rooms and design review

Written 2026-12-22 for `REGIONS.md` §4 step 1. The Mire was already built before that file existed, so this
lists what stands today and what the world design still asks of it. How it is built and tested: `Docs/MIRE.md`.

## Rooms

Scene `Mire`, coordinates in tiles. "Gate" is the ability needed to pass.

| # | Room | Where (x) | Purpose | Contains | Exits |
| --- | --- | --- | --- | --- | --- |
| 1 | The way in | -14 to 22 | calm | one lamp | Verdant Hollow, 1b, 2 |
| 1b | Ashfall road | -14 to 18, below | second way in | shaft up to 1 | Ashfall's lower hall (Dash gate on that side), 1 |
| 2 | Dash gate | 23 to 45 | lock (Dash) | bog pit under a low roof | 1, 3 |
| 3 | Sunken Basin | 46 to 120 | landmark, choice, rest | the hut, rest point, 1 Gulper, 1 Gloommoth | 2, 4, 5, thorn nook |
| 4 | Warrens | 48 to 132, below | teach the Gulper | 3 Gulpers, bog pit, cracked wall to a secret | 3, 5 |
| 5 | The Climb | 133 to 153 | test jumps | 2 Gloommoths, secret ledge at the top | 3, 4, 6, 8 (door) |
| 6 | Reed Walk | 154 to 226, above | test: Dash or pogo over bog | 1 Witch, 2 Gloommoths, 1 Gulper | 5, 7 |
| 7 | The Drop | 227 to 240 | breath | ledges back up | 6, 8 |
| 8 | Quiet room | 154 to 262, below | rest, shortcut | rest point, 1 Gulper, one-way door | 5, 7, 9 |
| 9 | The nest | 263 to 310 | boss | Mire Mother, gates | 8, 10 |
| 10 | Beyond | 311 to 338 | reward, first use of Light Bolt | thorns, money box | 9, later Cinder Works |

A Witch also stands in the passage from 3 to 5.

## Against the world design

| `REGIONS.md` asks | Today | Decision |
| --- | --- | --- |
| Poison water drains 1 health a second | one hit of 15, then put back on the bank | **Done** (`PoisonWater`). Never takes the last point. The Dash gates keep the hit-and-return bog, or wading would skip the lock |
| Paths from Verdant Hollow and from Ashfall | Verdant Hollow only | **Done.** In `Start`, right of the hall after the Secretary Bird |
| Shortcut lever back to Ashfall's lower hall | inner one-way door only | The road is open both ways once you have the Dash, so it is the shortcut; no lever |
| Each room has its own `CameraRoomBounds` | 3 for the whole scene | **Done**, 13 rooms |
| Bog Leech: hides in water, lunges | Gulper does this job | Keep the Gulper, drop the Leech |
| Spore Pod: blocker, bursts into poison | none | **Add** after the water, it uses the same poison |
| Boss: Witch Matron, floods the arena | Mire Mother, dims the room | Keep her; a flood in phase 3 is worth trying once the water drains |
| Ember Seal 1 | none, no seal exists in the code | Later, with the Throne door (W7). It is a new saved field |
| Violet light | deep blue and lime | Keep unless Ahmad prefers violet |
| Locks for later abilities | Light Bolt only | **Add** one Wall Jump and one Double Jump lock |

## Design review

1. Hook: yes, since the bog drains. Before that nothing in the terrain touched stability.
2. Readable: yes. The bog's bright edge and each enemy's wind-up show the danger.
3. Choice: yes, a high road and a low road. Draining water adds a second: wade and burn, or jump and stay safe.
4. Fair: yes for wind-ups. **Unproven** for the boss: nobody has fought her without refilled health.
5. Feel: **fix**. Sounds are borrowed and the nest has no music.
6. See before reach: yes, the thorn nook over the first rest point.
7. Locks before keys: **fix**. No thorns or far switch stand in Ashfall or Verdant Hollow yet.
8. Shortcuts: yes, the inner door and the Ashfall road.
9. Rewards: partly. Every dead end pays, but always in lumens. One should hold a talisman.
10. Landmarks: the hut, the nest and the reed sky are strong. The Drop is plain.
11. First two hours: neutral. It comes right after them.
12. Clip test: yes, the light struck back into her lantern.
13. Speedrun: yes. Skipping the Warrens and dashing the reeds are both real savings.
14. Scope: days. No fix above needs new art except the Spore Pod.

Enemy jobs: rusher (Gulper), flyer (Gloommoth), ranged (Witch). A blocker is missing, which is the Spore Pod's place.

## Top three changes (all built 2026-12-22, next is Ahmad's playtest)

1. **Poison water** in place of the hit-and-return bog: new script beside `Spike`, used by `MireBuilder.Water`.
2. **The Ashfall road**: a Dash gap in `Start`, a tunnel into the Mire, that is also the way home.
3. **One camera room per room** in `MireBuilder.Cameras`, so the map screen can be built next.

## Light Dive in the Mire (2026-12-22)

- **Where:** a pedestal at (334, 1), in the room behind the boss's vines. Needs Light Bolt.
- **Cracked floor 1:** the street at x 215 to 219. A quick way down to the lower path.
- **Cracked floor 2:** the hill at x 107 to 112, y 36. Under it a vault with a talisman socket and lumens; a step
  at the right leads back up through the hole.
- **Kindling** (talisman) stands inside the witch's hut, reached once the lamps make it stand.

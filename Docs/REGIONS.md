# Ashenlum — regions and world map

Version 0.1 (2026-12-22). The full world: what each region is, how they connect, and what
to build in each. This file overrides the region table in `GDD.md` §6 where they differ.
Proposal for Ahmad to approve region by region.

**As built, 2026-12-23** (where it differs from below): all eight scenes exist. The Matriarch gives **Glide**, not Double Jump, which
stands in the Hollow. The seals count beaten bosses, and the sealed door is in the Hollow, before the King. Ways between regions: Cinder
Works → Spires → Archive → Lake, and home from the Spires to the Hollow and from the Lake to the Hollow and the Mire. The Forge Warden
gives Wall Jump, or strength if the player already has it. Room lists: `Docs/regions/`.

## 1. World graph

Arrows are paths; the label is the ability needed to pass. A dotted arrow is a shortcut
opened from the far side.

```mermaid
flowchart LR
    A[1 Ashfall<br/>hub, today's Start] -->|none| V[2 Verdant Hollow<br/>today's Right]
    V -->|Dash| M[3 Witch's Mire]
    A -->|Dash| M
    M -->|Light Bolt| C[4 Cinder Works]
    C -->|Wall Jump| S[5 Shattered Spires]
    V -->|Double Jump| D[6 Dim Archive]
    S -->|Double Jump| D
    D -->|Lantern| L[7 Mirror Lake]
    L -->|five Ember Seals| T[8 Throne of Light<br/>today's Finish]
    C -.->|shortcut| A
    S -.->|shortcut| V
    L -.->|shortcut| M
```

**Order of abilities:** Dash → Light Bolt → Wall Jump → Double Jump → Lantern.
**Light Dive** moved on 2026-12-22 from Mirror Lake to a side room of the Mire (behind the boss, needs Light
Bolt), so cracked floors can be used in every later region. It is never needed on the main path.
Light Tether is optional, hidden in the Shattered Spires, and opens secrets only.

**The Throne door** needs the five Ember Seals dropped by the bosses of regions 3–7.
The player can do regions 4–7 partly out of order once they have the right abilities.

## 2. Rules for every region

- 10–14 rooms, about 60–90 minutes for a first visit.
- 1–2 rest points; the first within 3 rooms of the entrance.
- One shortcut back to an earlier region or rest point (a one-way door or lever).
- 3–5 secrets: lumens caches, a talisman, a heal upgrade, lore.
- 3–5 enemy jobs (rusher, flyer, ranged, blocker, tank); 2–3 new enemies per region,
  reused enemies recoloured to the region's light.
- One new hazard that the region teaches safely, then tests.
- A boss arena with a rest point within one room.
- Locks for **later** abilities placed visibly here (the player should see things they
  cannot reach yet).
- Lumens: about 400–700 per region for a thorough player; price the region's shop at 1.5×.

## 3. The regions

### 1. Ashfall (today's `Start`) — teach
- **Light:** grey-white. **Hazard:** falling ash (cosmetic), spikes.
- **Enemies:** Kiwi (rusher), Pigeon (flyer).
- **Locks for later:** a Dash gap down to the Mire, a cracked floor (Light Dive), a dark
  passage (Lantern).
- **Change needed:** add the lower exit to the Mire behind the Dash gap.

### 2. Verdant Hollow (today's `Right`) — first boss
- **Light:** green-gold. **Hazard:** breakable walls, waterfalls that push you down.
- **Enemies:** Kiwi, Pigeon, Harpy (dasher), Ceiling Shooter (turret).
- **Boss:** Secretary Bird → **Dash**.
- **Locks for later:** a high ledge (Double Jump) to the Dim Archive, a far switch (Light Bolt).
- **Shop** stays reachable from here (today's `Shop` scene).

### 3. Witch's Mire — new scene `Mire`
- **Light:** sickly violet. **Hazard:** poison water: standing in it drains 1 HP a second,
  so it pushes the player toward Ember tier — the hook as terrain.
- **Enemies:** Witch (ranged caster, exists), Bog Leech (new: hides in water, lunges),
  Spore Pod (new: blocker that bursts into a poison cloud when hit).
- **Boss:** The Witch Matron — 3 phases: hex bolts → summons portals (the existing
  "Witch Portal" work) → floods the arena with poison. Drops **Light Bolt** + Ember Seal 1.
- **Shortcut:** lever back to Ashfall's lower hall.

### 4. Cinder Works — new scene `CinderWorks`
- **Light:** orange. **Hazard:** steam vents that launch the player upward (timed), hot
  floors that hurt only while glowing.
- **Enemies:** Furnace Grub (tank, slow, armoured front), Spark Bat (flyer, swarm of 3),
  Bellows Golem (blocker that pushes you back with air). **Built 2026-12-23** (`Assets/prefabs/Cinder`), tested
  one by one; try them in play mode from the menu Ashenlum > Cinder Works. The scene is built too
  (`CinderBuilder`, plan in `Docs/regions/CinderWorks.md`), boss included.
- **Boss:** Forge Warden — hammer slams, a conveyor-belt arena, phase 3 heats the floor
  in a pattern. Drops **Wall Jump** + Ember Seal 2.
- **Light Bolt use:** far switches start the vents.
- **Shortcut:** behind the boss a shaft that needs Wall Jump, then a door to Ashfall's lower hall (one way for now).

### 5. Shattered Spires — new scene `Spires`
- **Light:** pale cyan. **Hazard:** wind gusts that push sideways (visible ash streams);
  crumbling platforms.
- **Enemies:** Harpy (exists, faster here), Gale Kite (flyer that rides the wind),
  Stone Sentinel (ranged, throws shards along the wind).
- **Boss:** Harpy Matriarch — aerial fight among falling platforms. Drops **Double Jump**
  + Ember Seal 3.
- **Secret:** Light Tether (optional) behind a wind puzzle.
- **Shortcut:** a long drop back to Verdant Hollow.

### 6. Dim Archive — new scene `DimArchive`
- **Light:** cold blue. **Hazard:** **darkness drains light** — away from lamps the player
  loses 1 HP every 2 s; lamps refill and are checkpoints for the drain. The signature
  region for the hook.
- **Enemies:** Ink Wraith (invisible except in lamp light), Bookwyrm (burrows through
  shelves), Archivist (blocker that relights lamps you passed, or puts them out).
- **Boss:** The Hollow Librarian — the arena's lamps go out one by one; the player chooses
  between fighting in the dark at Ember power or relighting lamps. Drops **Lantern** +
  Ember Seal 4.

### 7. Mirror Lake — new scene `MirrorLake`
- **Light:** silver. **Hazard:** reflections — some platforms exist only in the reflection
  and appear when the Lantern shines on the water.
- **Enemies:** Mirror Mimic (copies your last attack back at you), Glass Crane (flyer,
  shatters into shards), Drowned Knight (tank).
- **Boss:** Mirror Knight — copies the player's stability: the lower your health, the
  stronger he gets too. Drops Ember Seal 5; its own ability is open (decide with task W6).
- **Shortcut:** back to the Mire.

### 8. Throne of Light (today's `Finish`) — the end
- Reached through the sealed floor under Mirror Lake, which opens once all five seals are
  placed. The seals are the lock, not Light Dive: the player has had it since the Mire. The King of Light fight exists; add a short ascent of 3–4 rooms that remixes
  every hazard once.

## 4. How to build a region (for Claude, with the Unity connection)

1. Write the region's room list first in `Docs/regions/<Region>.md`: each room's purpose
   (teach, test, reward, rest, boss), exits, and what it contains. Run
   `ashenlum-design-review` on it.
2. Create the scene, copying the setup from `Right.unity` (managers, camera, player spawn,
   `SceneEntrance`s). Greybox the rooms with simple tiles only, each room with its
   `CameraRoomBounds` collider so the map can read it.
3. Connect the doors to the neighbouring scenes and add the scene to Build Settings.
4. Place enemies (existing ones first, new ones as simple placeholders), rest points,
   lumens, locks.
5. Ahmad plays it grey. Fix what is boring or confusing.
6. Only then: art through `ART_PIPELINE.md`, music, polish.

Build regions in order 3 → 8. One region greyboxed and approved before the next starts.

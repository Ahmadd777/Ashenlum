# Redesign

**`GAME.md` is newer and wins where the two differ.** The rules for rooms and enemies below still hold.

Started 2026-12-24, after Ahmad played the whole game. **Where this file disagrees with `GDD.md`,
`REGIONS.md` or `PLAN.md`, this file wins.** It is a plan: only what is marked Done exists.

## What was wrong

Ahmad's words: a cheap copy of Hollow Knight, things missing, things that make no sense, regions joined
stupidly, enemies all alike, regions all alike, boring, objects placed for no reason, unfair hits.

What the check found:

| Complaint | Cause |
| --- | --- |
| Regions alike, joined stupidly | Cinder Works, Spires, Archive, Lake and Last Stair are one line of rooms: in at the left (-6, 1), out at the right, flat floor, same light cones |
| Boring | 4 to 10 enemies in about 300 units in those five |
| Enemies alike | Most wait, show a sign, strike forward, rest |
| Copy of Hollow Knight | Small dark hero with glowing eyes, ghost holding your money, sockets for charms, benches, "Hollow" in a name, ruins with no reason |
| The hook is invisible | Near death you hit harder. Nothing in the world shows it or asks for it |
| Never noticed | Tests moved the player from place to place. Nobody played it from start to end |

## The game in one sentence

**You are the last spark of a dead phoenix. The world is cold, and the only thing that warms it is your own life.**

## Give: the one verb

Hold a button beside something cold and part of your health goes into it, for good. It replaces keys,
levers and most locks. It never takes the last point.

- **Places.** A lit hearth gives its part of the region back its colour, sound and people.
- **Creatures.** A beaten bird falls to its knees. Strike it for lumens, or give to it: it wakes, and moves to the village.
- **Fights.** Giving makes you weaker, and so stronger. A full-health player has the most to give and the least bite.

This is the old hook (near death = strong) made into something the player *does*.

## What we stop copying

| Now | Instead |
| --- | --- |
| A ghost keeps your money after death | You keep your money. Where you died an ember stays lit for good and heals you once |
| Benches | Hearths you lit yourself, with birds around them |
| Talismans in sockets | Feathers worn on the cloak, seen on the body |
| Dark on dark everywhere | Cold places are pale ash. Lit places have full colour. Player and enemies always stand out from the ground |
| Silent ruins | A world that fills with birds as you go |
| "Verdant Hollow" | The Garden |

## Story

The phoenix died and was reborn each age, and its fire warmed the great tree where all birds lived. One
bird was afraid of the dark between two fires. He took the fire so it would never go out, and named
himself King. A fire that never dies must be fed, so he burns the tree from below. The cold is his fault.

You are the spark that fell when he took it. Every region shows one price of his fear. At the top you
can take his fire and become the next King, or give everything you have left and let it be born again.

## The world: one tree

Everything hangs on one dead tree, seen from the first room. Every region has a reason to be where it is.

| Place | Where | Why there | Its shape, used nowhere else |
| --- | --- | --- | --- |
| Ashfall | Foot of the tree, left | Where the spark lands | A short fall down, then a loop back up to the first room |
| The Trunk | The middle, bottom to top | It joins all the others | One tall shaft with a lift; the village at its foot |
| The Garden | A fallen branch, left | Last green place | A ring around one huge sleeping bird |
| Witch's Mire | Left roots | Water runs down there | A sunken town; lamps change the water level |
| Cinder Works | Under the roots | The King burns the tree here | One machine; turning it reverses the steam in every room |
| Dim Archive | Inside the trunk | Shelves cut in the wood | A web of dark loops; you carry the light |
| Mirror Lake | Right roots | Frozen sap | One place twice: above the ice and below it, upside down |
| Shattered Spires | Right branches | Broken by wind | Open sky, no walls; falling lands you lower, it does not kill |
| The Crown | The top | The King's nest | The climb is the trunk itself, past everything you lit |

Each region touches the Trunk and at least one neighbour. After the Garden there are always at least two
ways to go. The Last Stair is removed once the climb exists.

## Rules for rooms

1. Every room does one of: fight, jump, find, choose, breathe. If I can't say which, it is deleted.
2. Never two "breathe" rooms in a row. Never the same kind three times.
3. No region is a line. Each has a middle seen early, at least two loops, and a way back shorter than the way in.
4. Every object is used, tells something, or marks the way. Otherwise it goes.
5. No ability gate without seeing the lock before the key.

## Rules for enemies

1. Every enemy changes what the player does with their feet. Two that ask for the same answer: one goes.
2. Three kinds to a region, and they work together.
3. A blow lands only when its picture touches. Checked with Ashenlum > Draw the hitboxes and `Playtest.Blows`.
4. The time after an attack belongs to the player: no damage from touching.

| Region | Three kinds, and what each asks |
| --- | --- |
| Ashfall | Kiwi: jump its charge. Pigeon: keep moving. Sleeper: do not wake it, or give to it |
| Garden | Seed thrower: come close. Vine puller: do not stand still. Harpy: make it charge a wall |
| Mire | Gulper: watch the water. Moth: turn away from its flash. Lamp thief: chase it |
| Cinder Works | Golem: use its wind to jump higher. Grub: get behind it. Bats: fight in a narrow place |
| Archive | Wraith: only solid in light. Heron: puts lamps out. Page swarm: keep it lit |
| Lake | Your reflection: moves opposite to you. Crane: breaks the ice it stands on. Knight: get it to fall through |
| Spires | Kite: ride it. Sentinel: use its thrown stone as a step. Nest: remove the egg, not the mother |

## Order of work

Each step ends with a walk by keys from its first door to its last, no moving the player by code.

- [x] 0. Platforms carry the player. Blows land with their picture
- [x] The first piece of Give: a cold hearth takes 25 health and the colour of its surroundings returns for good
  (`Warmth.cs`, `CheckPoint.cs`). Seen working in the Garden. Ashfall's only hearth is about 55 units below the
  first room, so the opening stays grey too long: the new Ashfall puts one within the first minute
- [x] Emberfall, a new first region before the old Ashfall (`EmberBuilder.cs`): the fall, the tree in the sky, the first
  hearth in the third room, roots that open for light, the first bird, a loop home, a hole down to the old road.
  Walked by keys with enemies on. Still missing: the bird's words and its place in the village, an enemy of its own
- [ ] 1. Ashfall again: Give, colour coming back, the ember left at death, the first bird saved
- [ ] 2. The Trunk and the village; all doors moved to it
- [ ] 3. The Garden, with the first boss inside the story
- [ ] 4. Mirror Lake, Spires, Archive, Cinder Works, one at a time: the weakest first
- [ ] 5. The Mire: keep the town, add the water levels
- [ ] 6. The Crown, both endings
- [ ] 7. Real players, start to end, without help

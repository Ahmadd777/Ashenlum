# Ashenlum — design rules

What to check before building a room, an enemy or a boss. Collected on 2026-12-21 from designers'
own articles (list at the end) and from measuring our own game. A rule here beats a habit.

## Our real numbers (measured in play, not from the physics asset)

| Thing | Value |
| --- | --- |
| Jump height / reach | 7 up, 15 across |
| Jump + dash reach | about 20 |
| Run speed | 15 units a second (more with Growth and Flow) |
| Player body | 1 wide, 2.2 tall |
| Camera view | about 48 x 27 |

## Rooms

1. **Plan on paper first**: a room list, what each room teaches, and the loops, before any tile.
2. **Every room has one job** (teach, test, twist, rest, reward). A room with no job is cut.
3. **No two neighbours share a shape.** Wide after tall, tight after open. A plain box is a bug.
4. **Open with a view.** The first real room shows the region's landmark, its colour and a clear path.
5. **A gap is clearly possible or clearly not.** Up to 11 across and 5 up for a jump; 17 or more reads as
   "come back later". Never in between.
6. **Thick platforms** (2 cells or more). A one-cell ledge is only for places meant to feel unsafe.
7. **Loop back.** Every branch of more than three rooms returns to a rest point through a shortcut
   that opens from the far side.
8. **Rest points**: one per area, never more than seven screens apart, and one right before a boss.
9. **Secrets** leave the main path in another direction, cost a little effort, and are hinted (a crack, a
   light, a lone plant). An empty dead end is forbidden.
10. **Hardest first look, easy payback**: show an enemy where he is strongest, later where he is exposed.
11. **There is always a way out**, with only the abilities needed to get in. Test it by playing back.
12. **Headroom**: a full jump needs 9.2 clear (7 up plus the body). A ledge overhead cuts it, so where the gap
   is 3 or more under one, make the step 3.

13. **Nothing floats.** A platform hangs from a rope, stands on a post or grows from a wall. What grows on a
   floor that breaks goes with it.
14. **Every screen has something that answers the player**: a lamp to feed, a switch, a floor that breaks, a
   thing that looks back. Scenery alone still reads as empty.
15. **Walls are 3 cells or wider**, or the grass tiles do not close and the edge looks cut.

## Enemies

1. **One enemy, one question.** Each punishes one lazy habit (standing still, mashing, dashing blindly).
2. **Wind-up, strike, recovery.** The wind-up is 0.5 s or more, the recovery fits at least one hit back.
3. **The wind-up is a silhouette**, readable as a black shape, plus a light or a sound.
4. **No two attacks share a wind-up pose.**
5. **Pair enemies that cover each other** (one holds the ground, one the air), and let each be met alone first.

## Bosses

1. A boss is **a test of what the region taught**, plus one idea nobody else has.
2. Wind-ups 0.6 to 1.5 s. Under that is unfair, over 2 s is counting.
3. The opening after an attack is **one full combo, walking time included**.
4. Phases add or combine attacks. They never only add health or speed.
5. The arena is closed, simple and just off a shortcut and a rest point.
6. Teach the reward: the fight uses, in a safe form, what the player is about to earn.
7. Losing must explain itself: the player can always say what hit them.

## Drawing

1. **Black silhouette test** at thumbnail size, in every pose.
2. Flat colour, hard edges, a dark outline, three values (dark, mid, rim light), one glowing accent.
3. **Saturated colour only on what matters**: enemies, hazards, pickups. Scenery stays muted.
4. Avoid perfect circles and symmetry. Lean, hook and taper the shapes.
5. Depth by value: far is pale and blue, near is black. The play layer has the strongest contrast.
6. Shadows are blue, never dead black, except the solid rock.
7. Animation holds the wind-up and the impact, and hurries what is between them.
8. Ashenlum creatures are **feathered, but not simply birds**.

## Region identity

| Region | Base | Accent | Shape language |
| --- | --- | --- | --- |
| Ashfall | grey blue | pale light | cracks, stalactites |
| Verdant Hollow | green black | yellow green | grass, round leaves |
| Witch's Mire | deep blue | marsh light, lime | reeds, hooks, drooping lines |

## Sources

- Enrique Colinet on Blasphemous levels: https://gamedeveloper.com/design/how-i-blasphemous-i-level-design-iterates-on-classic-metroidvanias
- Adrian Bauer on Owlboy room shapes: https://www.gamedeveloper.com/design/level-design-room-shapes
- Yacht Club Games, Specter of Torment: https://www.yachtclubgames.com/blog/specter-of-torment-level-design-deep-dive-5-of-5
- Totten and Sandoval, World Design for 2D Action-Adventures: https://gamedeveloper.com/design/book-excerpt-world-design-for-2d-action-adventures
- Mike Stout on telegraphs and on boss structure: https://gamedeveloper.com/design/enemy-attacks-and-telegraphing , https://www.gamedeveloper.com/design/boss-battle-design-and-structure
- Mike Birkhead on bosses: https://gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer
- Jerry Zhang on attack timing: https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3
- Colin Horgan on Death of a Wish enemies: https://www.gamedeveloper.com/design/enemy-design-in-death-of-a-wish
- Alex Kubodera on Death's Gambit bosses: https://www.gamedeveloper.com/design/die-die-die-boss-battle-design-in-i-death-s-gambit-i-

The gap numbers, the recovery lengths and the region table are our own choices, fitted to our measurements.
- Everything that happens has a sound of its own. A new one is a function in `Tools/audio/effects.py` (its name is its `SoundId`, added at the end
  of the enum); then Ashenlum > Build the sound bank. Small enemies use `SoundManager.PlayFrom`, so they are heard from their side; bosses use `Play`.
- A new region needs a track and an air in `Tools/audio/music.py` and a line in `MusicDirector.places`. Regions stay at 72 beats a minute, 24 bars, so the
  near-death drums fit under them. A boss room calls `MusicDirector.Fight` when it shuts and `FightOver` when he falls. Check with `Tools/audio/check.py`.
- Weapons are black with a pale rim, and their light and slashes are white: no colour on any weapon (Ahmad, 2026-12-23).
- A way out is not an object. The room runs on into light of the next region's colour, with that region's shapes standing in it,
  between ragged black rock (`DoorSign.cs`, added by `SceneTransition`). An arch stood in front of a wall was tried: seen from the
  side nobody walks through it, and it looks pasted on. The name has no board and fades in only when he is near.
- Arriving writes the region's name across the screen (`RegionCard.cs`). A new region needs a colour in `DoorSign.TintOf` and
  `StoneOf`, a `DoorFar<scene>` picture (`Tools/art/door.js`), a line in `RegionCard.LineOf`, a title in `MapBaker.Areas`, and a hall
  15 high and 16 long at each way out. Put no black squares over the end of a room: the way out hides it.
- Sprites placed by code with one shared `Sprites/Default` material can be drawn with each other's texture. One material per picture.
- No bare floor. `LifeDresser` (Ashenlum > Fill with life > This scene) walks the air the player can reach and lays plants, jars, birds, candles,
  statues and far ruins along every floor and ceiling, all under "Life (auto)", and puts walkers on long floors nobody guards. Run it after
  changing a room; a new region needs a line in `Looks`. It leaves boss rooms, doors, spikes and floors that do something clear.
- Every screen answers the player: grass bends and can be cut, birds flee, jars break, candles light, and flowers open the closer he is to death.
- A danger must be felt. The bog took one point a second and he read it as a bog that did nothing: take a gulp at a time, with sound and light.
- What he holds needs a hand on it, and the hand must be paler than the body: black on black does not read.
- Lights add up. A lamp that is always on in his hand, or a wide one at a door, washes out the room: keep both off or small at rest.
- Light texture scale is 0.5: against 1 no pixel changes by more than 4 of 255 in Ashfall, and the Mire's frame drops from 24-32 ms to 18.
- A weapon is won, not bought (Ahmad, 2026-12-23). It stands in a grave, takes most of his light, and he must win two waves with it in hand.
- An enemy made during play must not carry a `PersistentObject`: all copies share one empty id, and the first to die removes the rest. Test a
  fight by winning it, not only by starting it.
- A gap that teaches an ability must be possible with that ability alone. Measure it by script with and without, and in both wind and calm.
- `DoorSign` paints black rock over and under a way out. It stops at any other room in the baked map, so bake the map after moving rooms.
- Ashenlum > Make the Windows game writes a build to `%USERPROFILE%/Ashenlum-Build`. Do it before every release claim: the editor hides missing shaders and scenes.

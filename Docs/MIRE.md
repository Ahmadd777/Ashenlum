# Witch's Mire — plan and state

Region 3. Built from the rules in `DESIGN_RULES.md`. The layout is code: `Assets/Editor/MireBuilder.cs`
(menu Ashenlum > Mire > 2). Change a number, run the menu, play. Do not hand-edit what it makes:
put hand-placed objects in their own root object.

## Rooms

| # | Room | Job | Shape |
| --- | --- | --- | --- |
| 1 | The way in | calm, first lamp | low tunnel with a dome |
| 2 | Dash gate | the lock: jump and dash under a low roof | crawl |
| 3 | Sunken Basin | the view: the witch's hut; three ways on | huge, open, many heights |
| 4 | Warrens | low road, teaches the Gulper | tight and winding |
| 5 | The Climb | test of jumps with Gloommoths about | tall shaft |
| 6 | Reed Walk | bog crossing by dash or pogo, both enemies together | wide, open sky |
| 7 | The Drop | breath | shaft |
| 8 | Quiet room | rest point by the boss, one-way door back to the Climb | small |
| 9 | The nest | the Mire Mother | closed, flat, simple |
| 10 | Beyond | first use of the Light Bolt | behind thorns |

Secrets: a cracked wall left of the Warrens (one lamp stands where no road goes), a ledge room above the
Climb, and a thorn nook over the first rest point that needs the Light Bolt.

## Enemies

| Enemy | Asks | Attacks |
| --- | --- | --- |
| Gulper | do you look where you land? | leap (throat fills with light), tongue lash (gapes) |
| Gloommoth | can you back off when told? | stare, then a flash exactly as wide as its ring; then it sinks, open |

## The Mire Mother

190 health, three phases. Spear, Fan, Lights; then Thorns and Dive; then the room goes dark.
Her secret: strike a light from her lantern and it flies home, puts the lantern out and staggers her.
She gives the Light Bolt (shown in game as "Source of light").

## Tested on 2026-12-22 with scripted input, Dash only

The roads on foot, enemies away: the high road, the Warrens, the ways out of the bog, the Drop and back up. The Climb
was re-cut after that and climbed three times, every rung reached. The way back
west, from the Reed Walk to the first tunnel: no hits, never stuck. Both enemies against a player who stands still; the boss beaten twice (68 s by
plain swinging, 118 s by using the lights) with health refilled, so **difficulty is not yet judged by a person**;
the prize, the thorns, the cracked wall and the door are remembered.

Later the same day, after the poison bog and the Ashfall road: that road both ways, its gate (a jump alone is hit, a
jump and dash cross), the shaft, the opening in room 1 both ways, and the way out of every pool: nothing got stuck.

## Next

Sounds of their own (today they borrow existing ones), music for the nest, a title for the Mother's
first meeting, and the road from room 10 to the Cinder Works.
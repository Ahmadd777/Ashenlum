# The bird of bones (scene `Ascent`), design 2026-12-27; tail, rib cage, wing and brow are built (`bones.py`, scene `Bones`), creatures, boss and the way in are not

One sentence: **he climbs the last phoenix from tail to skull, and every bone he wakes lets the fire below him rise.**

Six answers are in `Docs/study/WORLDS.md`. What nobody else has: the picture is TALL (every room higher than wide), bone is pale on a red night, the ground is round and turns.

## The toy: marrow

- In the big bones sits marrow, a knot that still glows. He strikes it: the bone remembers how to move. A rib folds down as a bridge, a wing opens as a roof over a drop, a vertebra turns and carries him round.
- Every knot he wakes also feeds the fire at the foot of the bird. It rises one step and stays there. So the way back is always different from the way up, and somebody who wakes everything has less floor.
- The hook of the game: below a third of his life the fire takes him for one of its own. It reaches for him more slowly, and he may stand in its edge.
- Twice the fire does not rise by a step, it COMES: through the rib cage, and up the neck. Those two are races, 25 s each, with one place to breathe in the middle.

## Rooms, from below

| Room | What it is for | What he sees |
|---|---|---|
| Tail | arriving, first knot, safe | long feathers of bone hang over the drop like a gate, the whole bird above them |
| Hip | hearth; learns that the fire has risen (his own way in is gone) | a bowl of bone, embers in it |
| Rib cage | race one | ribs close over him one after the other |
| Left wing | way aside, a prize: a wing opened by three knots, two old guards on it | the only wide room; the night behind |
| Breastbone | choice: up quickly past the maggots, or slowly round the outside | keel like a ship |
| Neck | race two, vertebrae that turn under him | the narrowest room, the fire one picture below |
| Skull | hearth, then the fight | two eyes as windows |

## Who lives there

- **Maggot of fire:** lives in marrow. Comes out when the knot is struck, runs along the bone on any side of it, bursts when it is hit from above, so it is hit from the side. Three together make him choose where to stand.
- **The old guard:** armour with nobody in it, pale plume of ash. Holds its shield to where he IS, so he has to make the bone turn it round. After its fall the armour gets up again unless he strikes the ember that rolls out.
- **Ash moth** (third kind, small): sits where he wants to land, flies up when he comes and leaves a cloud he cannot see through.

## The boss: the bird itself (the row "climbs it" in `bosses.md`)

It stands up with him on its back. No arena: four joints burn (hip, wing, neck, brow). He climbs from one to the next while it shakes, folds a wing over him, and turns so that floor becomes wall.
Nobody strikes a body here. When the fourth joint is out it lies down again, slowly, with him on its brow, and the fire goes home into it.

## To be tried first in grey

1. A round bone that turns with him standing on it (does he slide, does the camera follow).
2. A race of 25 s over ribs that fold down, with the jump as it is.
3. A floor that rises for good and stays risen after a rest.

## What the grey try-outs said (2026-12-27, `bones.py`, `PlaceBuilder.Bones()`, scene `Bones`, a test player only)

- The idea works: knot, rib falls, fire rises, he climbs. A race is about 9 to 13 s, not 25: 45 to 50 units each.
- **The fire has to be in every picture.** 13 units under him was out of sight and nobody was afraid. Now it hurries as soon as it is more than 8 behind.
- **Being burned must never be a short cut.** The first throw carried him past half the climb. It may only reach the next bone, and then the fire draws breath for a second.
- **The way on hangs on the knot that wakes the fire.** Else he walks past and there is no race.
- An even staircase is dull. Each race has one shaft between bone and wall, one long gap, small steps, and a rib that has to be struck down.
- Fire 3.1 a second, 6.5 when it hurries. 4.4 caught even a test player that makes no mistakes.
- A knot sits so that he runs TOWARDS it, or he has to turn round first and loses half a second with the fire under him.
- **From every point there is a bone at most 6 units above.** Under the second shaft there was none: once the fire had him he bounced on it until he died.
- Fourth try: race one took 15 s, the fire had him three times (30 life) and he climbed every step himself. That is the length and the price to aim for.

## As built (2026-12-27)

- Tail (x 0-60, hearth at 48), rib cage (x 60-104, races 8 to 60 and 60 to 114), left wing (y 60, off the collarbone; the hole in it drops back to the tail), brow (y 114, hearth, door to the throne).
- A test player climbed the drawn cage: 16 s and 22 s, burned 9 times, 18 of 100 life left at the top. No person has tried it.
- A bottomless zone always reaches 40 down. Never put one above another room.
- The way in: right end of the glass house's roof, behind the door with five eyes, over the passage `Glass_Bones` (evening turns to fire, the feather to bone). `Ascent` is out of the way of the game.
- Creatures in the wing only: maggot of fire (`MaggotAI`: rolls, leaves flames for 2 s, then lies spent), old guard (`OldGuardAI`: 12 worth of blows and it falls apart, strike the `Coal` or it stands up again).
- Open: the boss, hearth and door sign in the old look, map, more creatures.


## The boss, plan for the grey try-out (2026-12-27, nothing built)

**The Last Phoenix.** One sentence: he does not fight it, he keeps it from burning up with him on its back.

- Where: over the brow, a room of its own (x 60-104, y 140 upwards), one picture wide and five high: neck, throat, jaw, crest. The hearth on the brow is less than 20 s away.
- How it begins: he steps on the brow and the ground breathes in. The far skull he has seen since the tail turns its eye. It stands up: the whole room climbs, and he with it.
- The bar has four marks. It falls only when a joint goes out. No blow hits a body anywhere.
- **Joint 1, the neck (learn):** vertebrae come round one after the other. He stands on one, is carried, strikes the knot when it passes. Nothing hurts but the fall.
- **Joint 2, the wing (space):** the wing sweeps over the room from one side, 0.9 s after the feathers have spread. One gap in it, where a feather is missing. He stands in the gap.
- **Joint 3, the throat (time):** it draws breath (everything flows towards the throat, 1 s) and then the fire comes up as in the races. Shelter behind the closed jaw bones.
- **Joint 4, the crest (all of it):** it tilts its head, floor becomes slope, everything above at once but slower. Below a third of his life the fire reaches slower: the hook.
- The end: the last joint goes out, it lies down slowly with him on its brow, the fire goes home into it and the first new feather grows. No explosion.
- Fall = back to the last joint that went out, 15 life. Never to the start.
- To be tried in grey first: vertebrae that carry him (`ICarries`), wing with a gap, breath and shelter. If the vertebra is no fun, the fight starts at joint 2.
- Different from the others: Waker (rhythm), Matriarch (kites over clouds), Librarian (words), Lamp Eater (water): there is an enemy to hit in all of them. Here there is none.

### Learned from the first tries (test player only, 2026-12-27)
- The fire must stop BELOW the last bone and its knot. It stood at 108 over a bone at 104, and whoever came late could not get out any more. Now 101.
- The neck, first try: every vertebra had its own speed, so the next one was in reach by luck. In 60 s he never got past the second. Now one beat for all: those that turn the same way keep their distance, those that turn against it are in reach for less than a second in every round.
- Resting at the hearth of the tail, dying in the deep: he wakes at that hearth with full life.
- One jump takes a second, so every vertebra comes a second (.16 of its round of 6 s) after the one below. With that the test player climbed the whole neck in 8.7 s with 8 jumps, 3 joints and no fall. Before it, with other gaps, he fell at the same bone every time. This is the rule for every moving climb.
- Too easy as it stands: nothing hurts yet and a fall costs only time. Next: the bird resists (a shudder that runs up the neck and must be jumped), and every joint put out makes it turn faster.
- Second race with the lower fire: 10.3 s, no touch, 80 life left.

### The whole boss in grey (scene `Bird`, test player only, 2026-12-27)
| Joint | What he does | Time | Hits |
|---|---|---|---|
| Neck | rides and jumps on the beat | 8.7-13 s | 0 |
| Wing | be as high as the missing feather, 5 sweeps, never more than one place up or down | 17 s | 0 |
| Throat | against the pull behind the jaw that closed, 4 fires | 14 s | 0 (pull 6-8: burned every time, now 5) |
| Crest | floor burns, wing sweeps, last joint on the highest bone, 4 sweeps | 18 s | 0 |

- No joint was ever put out in one go with all four AND full life: neck and wing are one film, throat and crest another. First full try died in the crest.
- The test player sees the gap after .25 s and never doubts. A person will take longer: do not make it harder before a person has played it.
- Still to do: drawings, the standing up at the start, life back / where he wakes after death (last joint), boss bar with four marks, the end with the first new feather, sound, music, the way from the brow.

### How it is joined (2026-12-27)
- No scene of its own: `bird.py` draws it into Places/Bones (`bird_*`), `bones.py` takes in its pieces and solids 108 above and 60 to the right. Run `bird.py` first, then `bones.py`, then the menu "The bird of bones" and "Who lives in the bones".
- `LastPhoenix.cs` leads it: he comes near the middle of the brow, the ground shakes 2.2 s, the bones go behind the neck, the bar with four marks appears. The hearth is off while it is awake.
- The end: the fire goes home, the one eye shuts, the first new feather grows out of the skull. The floors go, one bone stands in the place of each, so that he can climb up and fall down past them. The way to Finish is a ledge at the beak (`Ascent_2`, y 212).

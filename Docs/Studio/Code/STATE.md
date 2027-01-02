# Where the programming stands (آدم, 2027-01-02, 00:55)

**2027-01-02, 05:45: bundle A is whole.** Sleeping bird (sleeps and breathes, twitches, lifts her head when the cold roots are struck, listens, wakes, stays awake after a load), root on the floor, hot roots, dust, ColdRoots, keys drawn at every prompt, hook part 1, art delivery six, return after death, red ring on the map, the merchant stands in the shop (he was in no scene). Roots at x 154. Played only by test programs in the bench; sound played without faults but nobody has listened to it, smoothness not judged. Screens: `Docs/Studio/Test/real_screens_3`.
Rebuild Emberfall: `FirstArea.StepTwo(); Hook()`, `py -3 Tools/art/pixel/world.py Emberfall ground`, `FirstArea.Paint()`, bake. Merchant: `ArtSix.Merchant()`.
Open: the Trade key floats high over the merchant; the shop's first line is only "Dealer: Hey."; next work is the Weigher who learns (`Design/05_minds.md`, `02_foes.md` d).
Bundle A is in, builds without errors, and was played through by the test bench (`Assets/Editor/Rig.cs`), not by a person. The editor is free for سلمى.

Changed while testing:
- The opening words hung on black for ever: stepped from Update now (`FirstWords.cs`).
- First bird turns after him while it warns and reaches under its chin. Only pressing the button: 40 life in 8 of 8 fights. Stepping back and striking the stuck beak: 0 in 8 of 8.
- The story box goes to the top when he stands low, and is written in normal letters. Nobody is struck while he listens, nor for .8 s after.
- The shaft to the town had .5 to .6 s of black. Rock walls and three lamps are painted in (`Docs/Studio/Code/shaft_walls.py`, called by `town_after.py`): no black picture in six falls.
- End of the first net: holding right dropped him between two nets for 10 life, again and again. The lower net begins at x 31.6 now: 0 life, and he can jump back up.

Measured and right: fire heals for nothing and a second press rests; thorns cost 15 and put him back at x 104.5; they can be jumped; waking the bird at 100/50/30/20 leaves 60/25/25/20; roots let him through after one blow when warm, not when cold; nets hold at nine places for 0 life; death at the start of the town returns him to the market with full life; the knot does nothing until he stands in the left basket, then the lift goes up; map 12 % on arrival.

Seen, not changed (for design):
- Holding right through the whole jump carries him over the shaft to a ledge with nothing on it (x 184 to 189). He can walk back and drop in.
- Life 30 or less pays only 5 or 0 for the bird; كريم's new price is in 04_hook.md.
Not checked: whether the heal words leave after 7 s, the spark of a blow straight down on the stuck bird, smoothness and real speed (the bench runs at fixed .02 s steps).

Rules: after `town.py` run `py -3 Docs/Studio/Code/step2/town_after.py` once, then `PlaceBuilder.Town()` and bake the map. Never run `step2/apply.py` again.
Prepared outside Assets, compiled, not played: `hook1.py` (part 1 of 04_hook.md and the closed ledge), `BUILD.md` (a fresh exe beside his).
Also prepared: `art6/apply.py` (fourth and sixth delivery of نور, with the key prompts in dots). It goes in with `hook1.py`; from then on `shaft_walls.py` is not run any more.
Next, after سلمى's replay: 1. `hook1.py` and `art6`. 2. its sounds and sparks. 3. Bundle B (`Code/hero`) with fresh files from Docs/Studio/Animation/hero. 4. light rings, life bar, cinders.

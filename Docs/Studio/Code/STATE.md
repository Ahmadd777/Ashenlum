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

# 2027-01-02, after round 4: in the game, played by the bench only
- **Lift** (`BasketLift`): the knot may be cut from anywhere. The jar holds until he stands in the left basket, which sinks 2.8 toward him (after .1 s, or .7 when he was just in it). Bench: from the tray 2 of 2 up (once he fell straight into the left basket, once by way of the sunk basket), from the left basket 1 of 1. From the net the knot is cut and the basket sinks; the ride from there was not played. Never left without him. The creak of rope that goes with it is not in.
- **First bird**: stuck 1.5 s with its own longer picture, every blow there worth three, beak box higher. Bench, newest pictures: answering wins in 2.8 to 3.1 s for 0 life (3 of 3), pressing costs 40 (2 of 2), hopping beside her 0 or 40.
- **Price** says what he keeps. **Trader** has three sets of words; only "Trade" was seen, the words themselves not.
- **Old Bird** is unchanged: she already speaks only when the fire burns or when he passes x 70. The newcomer had passed it.
- **Map**: the shop square only for a door into `Shop`; a rope is a way out once it is down (`MapData.Mark.once`). Seen: no square in the town. Not tried: the rope after it is down. The door to the Swift now shows as a way out with its name.
- **Town**: boarded doors, the one who fell, 15 sparks (`town_money_3`), all also in `step2/town_after.py`.
- Shop fire, candles, counter, prompt; menu picture at 1.0; bird house at 137.5. Pictures: `Docs/Studio/Test/real_screens_4`.
- NOT in: the Weigher (`minds/apply.py`), the living menu, the tongue of fire.

# 2027-01-02, 10:55, after round 5: in the game, played by the bench only
- **The lift is new** (`BasketLift`, `LiftKnot`, `LiftBasket.Stood`, `PlaceBuilder.Pair`): red basket level with the deck, knot and its box are children of it, rope down to the net is a second picture. The jar falls after .3 s of standing in it without a break. Replaces everything said about the lift above.
  Bench, fresh lift each time: 5 of 7 starts in the basket up to y 34.8; from x 77.5 facing left he steps off and it waits; from the outermost rim (80.05) he fell into the net in one of two. Back from the net over the board (84, 10): yes. Boards 18.5, 24.2, upper bridge: yes. Drops x 92 to 132.7: none deadly.
- **Trader**: `RoundThree` asked for the three sets before the scene was opened and two were lost. Asked for after it now; all three heard in the game.
- **Kiwi and Weaver** in their new pictures. The kiwi's zone ended .7 before the deck did: who stood there was never struck. Now [85.5, 92.3]: warned and struck, 2 of 2, 15 life. How far its blow reaches against the picture was seen at close range only.
- **One prompt at a time** at the cold fire with 30 life: seen. **Goal line on the map**, and a talk box is deaf for its first .4 s: in.
- **Swift's door** off the map until seen: in the code and baked, not looked at on the map.
- Not run again: `swift_secret.py`, `twobirds/apply.py`. Still waiting: `minds/apply.py`, then `weigher/apply.py`.

# 2027-01-02, 11:20, after round 6
- First net of the town ends on the deck now (33, 13) instead of 1.5 under it: holding right from the landing runs on, 2 of 2; back up from the lower net: yes.
- The Swift's door is no `SceneDoor`, so its mark was never secret. `MapBaker.Mark` decides by the name now; looked at on the map of the Tied Sky: gone.

# 2027-01-02, 11:50: the user's new build, C:\Users\user\Ashenlum-Next\Ashenlum.exe (his old one in Ashenlum-Test is untouched)
Development build, 13 scenes, 0 errors. Checked without a window (`-batchmode -nographics`, saves kept aside and given back):
- `-first` (new in `BuildTour`): New Game, first words, abbey, bird woken, roots, shaft, market of the town. 2 of 2 (free running in 45 s, 60 pictures a second in 73 s), 0 errors. It took slot 1; his slot 0 was unchanged byte for byte.
- `-first -cold`: never wakes the bird. He hops at the roots and does not get through, as meant. (He seemed to hang in the air: the log looked every 5 s and his jump repeats in step with that. His speed shows that he moves.)
- `-tour`: all 12 places load with a hero, 0 errors.
Not seen: one picture of the exe, its smoothness on his screen, sound, gamepad, the lift and the fights in the exe, loading his old save.

# 2027-01-02, 12:30: the Weigher who thinks is IN (not in the user's exe: it was built before)
`minds/apply.py` and `weigher/apply.py` have run, never again. `WeigherBuilder.Build()` + `AudioBuilder.Build()` can. MindBuilder is gone.
Put right while testing: her list of short warnings was empty in the prefab (an older single number had the same name) and stopped the whole fight after her first fall; two more old times; her body hurt him for 12 whenever she stepped nearer, now only her blows do; her last line left the picture when the pan rose; the reward cards name their key (`{dash}`, `{jump}`).
Measured (bench, .02 s steps, programs only):
- Two clangs, then the answer: crossing, step left, step right. Seen through: stuck 2.8 (crossing), 1.4 (step). Part 3: both lie.
- New order `duel <s> <skill>` plays all of it. A player who waits, moves when the shadow lies still and hops the sweep: 58 to 68 s, lost 52 to 148 life (the last run 52), dies of bad timing, not of anything unseen. It was filled up at under 50, so "won without help" is NOT shown.
- Her end, four irons, `Now weigh me.`, the dash, and the way on from both pans: yes.
Not looked at: how fast it feels, sounds by ear, somebody who does not know her, the net under the pans as a hiding place (she does not reach him there).

# 2027-01-02, 15:55: in the game (1b926773), played by the bench only
- **Tongue of fire, wick, dry brush, lift that asks and waits, who hit me, dash card closes with its key.** What was seen and what not: `Docs/Studio/Test/tongue/README.md`. سلمى plays round 8 on it now and holds the editor.
- **Prepared, NOT in the game:** `Docs/Studio/Code/weigher2` (second mind of the Weigher with the eye, net breaks a heal, who hit me in ink and bone, prompts go out behind a card). README there says how it goes in and what to bench.

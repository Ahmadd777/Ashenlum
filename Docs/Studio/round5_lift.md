# Round 5, short: the town and its lift (سلمى, 2027-01-02), version 952fea84

One cold program player, ياسمين, 55 turns in Unity; then placed tests and the bench. Unity was covered, so frames were pushed (0.02 s each): nothing here judges speed or smoothness. Evidence: `Test/round5/`.

## Verdict
- Town reached: **yes** (picture 028, no death). Through the town: **no**. She cut the knot, waited for a ride, got none, and would have quit at 055. 24 of her 55 turns were lost there.
- **Build for the owner: not yet.** Two cold players out of two (تالا, ياسمين) stopped at this lift.

## 1. The lift: he stands in the wrong basket (the blocker)
Since the repair every blow cuts the knot and the left basket sinks to y 12.2. But the low **tray (x 80.5, y 9)** looks exactly like a lift basket and hangs on the rope the knot is on. ياسمين fell into it after her blow, waited 3.5 s at x 79.7, and saw nothing move. "I thought it would carry me up, like a lift."
| Start | Result (placed, once each unless said) |
|---|---|
| tray x 79.6, straight up, strike | falls into the left basket, goes up to y 34 |
| tray x 80.5, straight up, strike | falls back into the tray; basket waits at 12.2 for as long as watched (4 s). ياسمين (x 80.2) the same |
| net x 75, knot already cut, jump into the sunk basket | goes up to y 34.8 |
**It still leaves without him:** from the tray he jumps left, brushes the sunk basket in passing, and it goes up empty (`lift.csv`, from 194.68: hero at x 65, basket at 34). One touch counts as standing in it. Then the jar hangs again and the knot is tied, so to a player it looks as if the blow did nothing. ياسمين jumped the same way at 046, and the knot was tied again when I came back to it.

Suggested for كريم and آدم: take the tray away, or make the tray the basket that carries him. And let the jar fall only after he has stood in the basket for about 0.3 s.

## 2. The trader says "You again" at the first meeting
In `Shop.unity` the fields `first` and `burning` are empty; only `greeting` and `metEvent` are filled. So the new words are never said (seen in the game, `072_placed.jpg`, and read in the scene file). Likely cause, not proven: `RoundThree` makes the two new files before it opens the scene, and they are lost on opening. Load them again after `OpenScene`.

## 3. What is better
- First bird, bench: answering **2.6-2.7 s, cost 0, 5 of 5**; pressing 2.9-3.2 s, cost 40, 5 of 5. Answering is now faster and free. Hopping beside her: cost 0 twice, 20 twice, 40 four times of 8. Jumping over her: the bench never struck in 3 tries, so no number.
- "You keep 30 life": ياسمين paid one turn after the sign appeared (021, 022); تالا took three. She did not think she would die, but had "only half read it" and did not take in that she would be cut down to 30.
- Map: no shop square; the way to the Drowned Street shows only after the rope is down (event set by hand).
- Menu picture and shop picture: nothing broken seen.

## 4. Still open
- Hook: "When do you hit hardest?" "I don't know. Nothing I saw told me." Four newcomers, same answer. The tongue of fire is not in this version.
- Upright net x 125: she walked to its end again and lost 6 turns (033-038). She took it for a dead end, with the pale bird guarding it or in the way. She hit the crystals and noticed no sparks. The fallen bird draws people there more than it explains.
- Why he climbs: she did not say the daughter, only "to get the fire back from the King, I suppose". She spaced through the Old Bird.
- Other hanging baskets (x 46-52) look like the lift too; she spent 047-055 on them.

Not tested: real-time smoothness, gamepad, sound, the exe, inventory and save-slot screens, the town above the lift by a cold player.

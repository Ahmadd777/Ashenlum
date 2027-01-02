# Round 4, short: the sleeping bird (سلمى, 2027-01-02), version 221f10d4

One cold program player, تالا, 43 turns in Unity. Unity's window was covered, so the frames were pushed one by one (0.02 s each): nothing here judges speed or smoothness. "Placed" = hero put there by script. Evidence: `Test/round4/`.

## Answers
- **Did the newcomer wake the bird unaided? Yes.** Met the roots at picture 020, tried to pass and to jump, paid at 023. Nobody told her.
- **Did she reach the town? Yes**, picture 028, never died.
- **Worth ten minutes of the owner's time? Not as it is, by one small repair:** the lift in the town. She lost 13 of her 43 turns there and quit. Repair it, test it, then build.

## The blocker: the lift's knot is silent (town x 80.5, y 17)
Since the round 3 repair the knot only lets go when he stood in the **left basket (x 78.6, y 15)** within the last second (`BasketLift.Cut`, `LiftBasket.JustLoaded`). But the knot hangs on the rope of the **low tray (x 80.5, y 9)**, so everyone will stand in the tray and strike straight up. That does nothing but swing it.
| From | Result |
|---|---|
| low tray, straight up, strike at y 16.8 | nothing: تالا 1, placed 2 of 2 |
| left basket, strike to the right, no jump needed | goes up to y 34.8, placed 1 of 1 |
In round 2 نادين and رامي got the lift moving from that side; the repair against "the basket leaves without him" took that away. Suggestion for كريم and آدم: a strike that is refused must still bring him up, or the knot must hang on the basket that carries him.

## Test 20 and the bird
- Struck roots: the bird lifts her head and looks at him, and stays so. Seen clearly in `roots_struck_1.jpg` (placed). **تالا never struck the roots before paying, so nobody cold has seen this, nor the heat along the floor root.**
- The price put her off: "64 life sounded like it might be all of me", so she tried to walk past and jump first. She paid because she saw no other way.
- Over the roots: the box reaches the roof with no gap; two jumps and two dashes at it, none passed.
- After waking she waited a turn (roots glow but stand), then struck them: burnt.

## The hook
"When do you hit hardest?" تالا: "I don't know. Nothing told me, and I didn't feel any difference." She took the bigger flame for "low life". Same answer as round 3, although heavier blows are in. She did meet the bird behind the roots at 30 life and killed it in one turn, without noticing why.

## Smaller
- Upright net at the right end (نور): read as "the edge of where I could go", tried to jump it, then "a dead end". So: a wall, yes; but she came back to look for another way, and the lift refused her.
- Map's shop square led her to the hut with the red door: no shop, no button there.
- The Old Bird speaks before the fire is lit, so she never lit it (picture 008).
- Dull for her: 031-037, empty nets, nothing alive.

Better than round 3: bird 1 of 1 (was 0 of 2), town 1 of 1 (was 0 of 2), story known again.
Not tested: real-time smoothness, gamepad, sound, inventory and save-slot screens, the exe, anything above the lift, death and continue.

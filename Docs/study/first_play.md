# Played from New Game with keys and pictures, 2026-12-31 (by Claude, in the editor; not a person)

What a new player meets, in order. Pictures: Temp/hands.

1. Seven keys in one block, all at once, before any is needed; gone for good after 9 units. Dash is not among them.
2. Nothing says where he is going or why.
3. The full life bar is grey-tan: it reads as an empty bar.
4. The first enemy died without ever threatening me: it teaches nothing.
5. The first hearth says "Give light (25)". It takes 25 LIFE. Nothing says so, nor what he gets.
6. Ten units further a second thing says "Give light (20)" in the same words, and looks like a spider.
7. The prompts are in old ornate letters; everything else is in dot letters.
8. He reaches the first dangerous place with 55 of 100 life, all of it taken by things he was told to press.
9. THE WORST: the gap at x 94-101, first thing after the gate, looks like a small step but drops 18 units (y -5 to -23)
   into a closed cave with the biggest enemy of the area. No dash, no wall jump yet: he cannot climb back where he fell.
10. The giant stands still until he is 12 units away, then takes 20 life a blow. Standing and mashing kills it in about 8 blows: no reading needed.
11. Being near death (20 life) looks great (big flame, cracks) but nothing says that he now hits harder.
12. The dead giant hangs upside down in the air by one foot (seen from x 88, y -23). Bug: the corpse never falls.
13. An orange crystal blocks the path; one walks into it. Only striking opens it, and it looks like a wall. It gives 6 coins.
14. The pit is a side loop (Hollow Root, Under-root, The Climb): about 120 units back to the LEFT, past two more birds, and out at the very
    start of the game (x -5). No prize but coins. A new player who misses one gap loses about two minutes and walks the start again.
15. I DIED there: small bird (Scavenger, x 36, y -23), two touches, 20 life to -10. Hero and bird stood inside each other.
    So: first death about 2 minutes in, from the first gap, with 45 life already taken by the two "give light" things.
Next to look at: what death looks like, then the upper way (x 101-180: spikes, Pegion x 122, HungryLamp "sleeper" x 147, shaft to the town x 180).
How to go on: play mode, `Hands.Do("d 1, space 0.4, mouse1, e, wait 1")`, pictures in Temp/hands; his saves are KEPT (run saves.sh back after Stop).
16. Death itself is good: about 3 seconds, full life, back at the fire. It does not say what was lost (all coins went to 0).
17. I FELL INTO THE SAME PIT A SECOND TIME, only by walking right: from the bough (y 5) he drops 10 units blind onto a 4 unit ledge (x 90-94)
    and his own speed carries him over its edge. The room does this, not the player. (After this I was put by hand at x 102.)
18. x 102-132 is GOOD: one step, spikes one can read, two platforms, one bird on the ground, one in the air. But one can drop past both birds
    without a fight, so nobody has to learn to hit before the big things ask it.
19. The sleeping black bird (x 147): third "give 20" in one area, still not said what is given. Beautiful, and the gate behind it is the same roots.
20. The area ends in a black hole in the floor (x 173-180) one MUST jump into. The first hole (x 94-101) punished exactly that. They look alike.
21. Waking the big bird changes its colour and the roots go. No sound of thanks, no word, no gift: the 20 life buys nothing one can feel.

NOT looked at: real keys in the exe (feel of walking and hitting by hand), the shaft and the town, the main menu, sound.

## What the first area has to be (order of work)
a. One key at a time, at the place where it is needed, staying until he has done it: move, jump (the first step), strike (a pot in the way), E, heal after the first wound, down-strike only where used.
b. The hole at x 94: closed. The bough leads down by two steps he can see. The cave below stays, but one goes in on purpose, and its short way out is next to the hole.
c. The giant does not stand where one falls. It is met later, on the level, with full life.
d. The first bird is awake, walks at him and warns; it cannot be passed.
e. Giving light: say LIFE, show the piece of the bar that goes, and what comes back. First hearth free. One gift in this area, not three: the sleeping bird.
f. The spider-thing looks like a lamp, not an enemy; or goes.
g. A full life bar looks full.
h. Corpses fall.
i. The last hole looks like a way on: light from below, a sign.

## Decided, 2026-12-31 (how each is built)
- Ground: `EmberBuilder.Build` lines 23-41. Drop `Carve(94,-24,99,-7)` (the hole). From the bough (y 5) two steps down he can see: ledges about
  (91-96, y 1) and (97-101, y -2), then floor. The cave below is then entered only by The Climb (x -22, left of the start), on purpose, after the
  bird has opened its roots; the giant (Harpy, x 74) stays down there, with a prize at the end instead of coins only.
- Order after a ground change: EmberBuilder.Build -> PixelGeo.Write("Emberfall") -> `py -3 world.py Emberfall` (and ledges/places if needed)
  -> PixelFoes.Build, PixelHud.Build, PixelThings.Import, PixelWorldBuilder.Build("Emberfall") -> ThroatBuilder.FromEmberfall.
  NOT yet run in this order since the pixel change: keep a copy of Emberfall.unity first and compare what is in the scene before and after.
- Keys: `ControlsHint` replaced by lessons, one at a time, each standing where it is needed and staying until DONE:
  move (spawn) / jump, hold for higher (before the step at x 19) / strike (before the first bird) / heal, hold F (first time he is hurt and safe).
  Same key caps ("Key <name>" children), pad labels kept.
- Giving: first hearth price 0 ("Rest" at once). HungryLamp "ember_road" and its roots at x 85.5 go. Only the sleeping bird asks:
  "Give 20 life", the part of the bar that will go blinks while he stands there, and the bird gives something back.
- First bird (x 42) awake and coming at him, so that he sees a warning and a blow.
- `Corpse.Leave`: something bigger than 3.5 units turned by 84-168 degrees is held by its box; seen hanging at 88,-23. Use lying pictures or settle the box.
- HudBar: full = bright bone, not grey-tan. The last hole: light from below and a sign.

# The House of Wax (scene `Finish`, plan of 2026-12-27, nothing built)

**One sentence:** the King's own house is made of candles he never dares to blow out, and you decide which of them burn down.

- What it is: a hall of ten thousand candles. The brightest and warmest room of the game, and the worst: everything in it is being used up.
- He stands on: wax. Still soft where a flame is near: stand still and he sinks in (feet, knees, then stuck until he jumps out), keep moving and it holds.
- Held up by: candles grown together into pillars. Light: everywhere, too much; shadow is the rare thing. The picture lies even, and in its middle, far away, stands a very small chair.

## The toy: light it and it sinks, blow it out and it stays
- A big candle is a pillar he can stand on. His blow lights it (he is a flame), the next blow puts it out.
- While it burns it gets lower, 1 unit a second. Out, it stays as high as it is. Wax is never lost: what runs off drips on the stump under it, and that one grows by as much.
- So every candle is a lift, a door (a wall that melts away) and a clock at once, and a pair of them is a scale.
- He can never lock himself out: a room sets its candles back when he leaves it, and every candle grows back at the hearth.

| Room | It teaches | How |
|---|---|---|
| 1 The doorstep | wax is soft | flat, warm, one shallow pool. Who stands and looks sinks. Nothing hurts |
| 2 The first candle | burning = lower | a candle blocks the way at the height of his chest. The blow he would use anyway lights it, and it melts down to a step |
| 3 The pair | what runs off grows elsewhere | light the high one while standing on the low one: it carries him up |
| 4 The long table | stop in time | four candles, each has to be blown out at the right height, two bearers walk between them |
| 5 The dark corner | the only cold room | a candle never lit. Prize for whoever leaves it so: a way up by hand, no light |
| 6 The stairs | all of it, upwards | they burn already, he is late: every step gets lower while he climbs |
| 7 The small chair | the King | hearth in the room before |

## Who lives here
- **Candle bearer:** a tall thin bird of wax with its flame on its head. Slow and strong at first; it melts while it fights, and gets smaller, faster and weaker. To wait is also a way to win. Its flame lights candles.
- **Snuffer:** a hooded servant with a long hook. Does not look at him, goes from candle to candle and puts out what he has lit. The way to be rid of the trouble is to kill it, or to be quicker.
- **Drip:** hangs from the ceiling, lets hot wax fall where he stands still for more than a second. Changes the feet: do not stop.

## The King
He is not trying to stop you. He sits, and asks. Fight, and the end with *keep* and *give*, stay as in `GAME.md`; the hall gives it a new body: his attacks light the candles round the chair, the floor goes down with them,
and the last part is fought at the bottom of a well of wax, near the dark, face to face with an old small bird. To be tried in grey like the phoenix.

### The fight, blow by blow (plan of 2026-12-27, nothing built)
**In one sentence:** he burns his own house to stay bright, so the longer he fights the lower, darker and smaller everything gets, him too.
What no other boss of ours does: the *room* is his life. Three great candles carry the floor of the hall. He is struck, he pulls light out of one of them, it burns down, the floor sinks with both of them.
1. **At the chair (light).** He sits. *E*: he asks. Struck, he gets up: a coat of wax three times as tall as the hero, crown of three flames. Sweep of the coat (jump), candles that light in a row towards him (the gap walks), he throws one flame of his crown and has to fetch it back: **without it he is open**.
2. **The floor goes down (half light).** The coat has run off to the waist, he is half as tall and twice as quick. Same three blows, shorter; the wax that ran off him lies as soft pools. Who stands still sinks.
3. **At the bottom of the well (dark).** An old small bird, the hero's size, one flame in his hands. No coat, no crown. The only light is his flame and the hero's; near death the hero's own burns brighter, so whoever is badly hurt *sees more*. He runs from the hero, not at him. He does not strike unless cornered.
4. **Keep / give** as in `GAME.md`.
Check against the others: no wave along the floor (Waker), no fetching bird (Matriarch), no steps that fall (Phoenix), no double (Other self).
To be tried in grey first: does sinking 12 units while fighting feel good, and is part 3 a hunt or a bore?

## Before anything is drawn
1. Grey: one candle, one pair, soft floor. If lighting and blowing out is no fun after ten minutes, the toy is thrown away.
2. Numbers to find: how fast it melts (start 1 u/s), how fast he sinks (start .5 s until it shows, 1.6 s until he is stuck).
3. Must differ from the other lifts we have: scales in the town (weight), boat and tide (water), vertebrae (time). Here it is *his own choice when to stop*.

## Played in grey (2026-12-27, test player only)
- One candle: struck, sinks, he gets over it. Works.
- The pair at 2 units a second: he can only step up when the burning one is below 14, and by then the other is nearly out of reach: about 1.5 s. He missed it and stood in front of a pillar. At 1.2 units a second he got on, rode up to 20 and reached the shelf. Speed is now 1.2.
- Missed it all the same? Striking the tall one turns the wax round again, so nobody is shut in. Not tried by script.

## The way as built in grey (2026-12-27, `wax.py`)
Doorstep with the pool (x 14–28), first candle (36), pair (63, 66.2) up to the first storey (y 18). Under that storey, behind the pair, a pocket (70–88): room for the prize in the dark corner. Long table: pit x 96–121 with three candles (106.5, 112, 117.5) that melt 2.5 a second; each has to be stopped while it is low enough to jump on and high enough for the next. Out at y 36. Burning stairs: crossing x 126 lights five candles (131–151), .8 a second; the last must still be at 57.5 when he jumps to the hall of the chair (y 64).
A candle stands again as it stood when he is 26 units away; the stairs grow back by themselves when they are burned down. Between two pillars he can always strike his way out.
**Walked by the test player in one go** (pit to the hall, about 35 s, no hit, by script that knows the way; no person yet). Found on the way: a side blow also lit the candle under his feet (the place to strike now ends .6 below the top); pillars 5.5 apart were just out of reach of the sword (now 5). With the fists (reach 1.6) the pit cannot be done yet: they need another way to light the next candle.
Still open: nothing presses him while he waits for a candle. That is the work of bearer and snuffer.

## Its servants and its look (2026-12-27)
- **Snuffer** (12 life): goes to the nearest burning candle on its own floor, 0.8 s of warning, puts it out, walks off. Never aims at him. Seen in the game: works at once as pressure.
- **Candle bearer**: 13 wax per size, a second awake takes 1, a blow its damage. Three sizes; shuffles back while it rears. First try had 9 wax: dead in 6.1 s, too easy; the new numbers are not timed yet.
- **The fists** cross the pit since the wicks are 5.8 wide: plank to hall in one go. At the edge of a candle a fist blow steps him forward half a unit, so he can fall.
- Drawn after `wax()` in `worlds.py`: `wax_look.py`. Pillars behind stay darker than the bearer, or he would not be seen.

## The King, first fight in the game (2026-12-28)
Built: `WaxKing.cs`, `SinkingHall.cs`, `CrownFlame.cs`, `Gloom.cs`; drawn by `wax_king.py`; room `PlaceBuilder.Wax.cs` `Chair()`; test player `king <s>` in `Route.cs` (`Temp/route/king1.txt`).
- Test player won in 84 s with 90 of 100 left and was hit once (190 life, three parts at 30 s and 62 s). **Too easy.** Warnings, rests and rows made shorter afterwards; that is not played yet.
- The floor sinks 64 -> 52 -> 38 with both on it and keeps them. The dark (`Gloom`, own dots, order 45) works: at the bottom only two flames are seen. The nearer he is to death the wider his light.
- The fists reach the next candle (wick 7 wide, pairs 4.6). A script that jumps blind can miss when a candle burned lower; a person sees it. Anyone can lower the next one more.

### Still open
1. **The end.** He must not die: held at a last bit of life (`Holds` in part 3) he kneels. *Keep*: strike, take the flame, sit down. *Give*: hold E until nothing is left (`PlayerHealth.Drain` stops at 1, so the last point needs its own way). Then film, credits. Boss id becomes `KingOfLum` (now `WaxKing` for the try-out), `SealGate` and `Playtest.Story` ask for it.
2. He should sit until he is spoken to, not until somebody walks in.
3. A hearth before the hall; the prize in the pocket; the scene takes the place of `Finish` (door `Finish_1`, from Bones `Ascent_2`), with a smooth way in.
4. Walk with the old enemies' and boss's prompts, map, finished build.

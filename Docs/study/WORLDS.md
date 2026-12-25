# Ten places, not ten colours

2026-12-25, 18:05Z. Ahmad: the last regions "were the same thing, only the colours changed. I want it to be a lot more creative", and: do the rest of the game new,
ideas from before may be used. **This file decides what each region is. For the look and the map of a region it wins over every other document.**

## Why they were the same

All ten were made by one machine: tiles become rock with a lip, grass on the lip, three far sheets behind it. Another horizon and another palette cannot hide that. In every one
of them he stands on a flat ledge of rock, in front of fog. So the machine goes, not the colours.

## The rule

For every region six answers. **No two regions may give the same answer to any of them.**
1. What is it? Two words a child could draw. 2. What does he stand on? 3. What holds it up? 4. Where does the light come from? 5. How does the picture lie: wide, tall, inside, tilted, doubled?
6. What does he do here and nowhere else (the toy)? It must be in the first room, in the fights and in the boss.

| Scene | What it is | He stands on | What holds it up | Light | The picture | The toy |
| --- | --- | --- | --- | --- | --- | --- |
| Emberfall | **The roofless cloister.** A hall where birds waited to be let in | Stone slabs, worn | Columns and pointed arches | One fire, pale fog outside | Inside and outside in turns, arches as windows | Give: a cold hearth, a frozen bird |
| Start | **The hanging town.** Nothing stands, everything hangs from one branch as thick as a street: baskets, pots, washing, bells | Wicker, planks, rope bridges that sag under him | Ropes | A hundred small windows, dark until somebody lives there again | Strings from top to bottom, a bottomless evening below | Weight: step into a basket and the other one goes up |
| Right | **The glass house on the sleeper.** An iron and glass palace over one huge sleeping bird. The hills are its feathers | Moss on feathers, it rises and sinks as she breathes | Curved iron ribs, panes, half of them broken | Shafts of green gold through the glass | Everything round, one curve goes across the whole region | Breath: the ground lifts him, seeds he strikes grow into steps |
| Mire | **The drowned street.** A town up to its roofs in black water | Slanting tiles, chimneys, a tipped bell tower | Crooked timber houses | From below: the lamps under the water still burn | Everything leans; the water is the lower third | The bell: strike it and the water sinks, the street comes up with everything that lived in it |
| CinderWorks | **The engine.** One machine, and he is inside it | Teeth of wheels, pistons, belts | Rivets, pipes, wheels taller than the screen | Red, through grates under his feet | Circles in circles, nothing is still | The beat: everything moves on one beat, and so does the music |
| DimArchive | **Inside the book.** He falls into an open book. The world is paper, and he is the only thing with colour | Lines of writing, the edges of pages | Ink: drawn arches, drawn trees | None. Paper is light by itself; ink is the danger | A drawing on a pale page with a margin, a hole where the page was torn out | Words: a sentence is a bridge until it is read to its end; ink runs after him |
| MirrorLake | **The lake with two sides.** Ice from edge to edge, and a second world hanging under it | Ice as clear as glass | Waves that froze as they broke, ships in them | A cold band of colour across the sky, twice | Doubled along one line, almost empty | The hole: fall through and he walks on the underside, where the walls stand otherwise |
| Spires | **The tied-down sky.** Towers in pieces that would fly away if nobody had chained them | Kites, sails, broken crowns of towers | Chains that pull UP | The low sun behind everything, cloud below | No ground anywhere; long slanting lines of rope and cloth | The wind: it turns. Open the wings and go with it |
| Ascent | **The bird of bones.** The last phoenix, dead, wound around the top of the tree. He climbs her spine | Vertebrae, ribs | Bone | Embers inside the bones, a red night | Tall. Ribs close around him like a cage | The fire comes after him from below, and he has to be faster |
| Finish | **The house of wax.** Ten thousand candles. The brightest, warmest room of the game, and the worst | Wax, still soft | Candles grown together into pillars | Everywhere, too much | Even, in the middle a small chair | It melts: stand still and he sinks in |
| Shop | **The lantern.** One small room inside an old street lamp, glass all round, night outside | A brass floor | Glass and lead | The merchant's own wick | One small bright room in a black picture | Quiet |

## Who lives there (drawn anew, at the small size)

- Hanging town: a **weaver** that hangs head down and lowers itself; a **pot crab**, a bird that never left its egg pot; a **bell ringer**, whose stroke shakes the bridges.
- Glass house: a **gardener** with shears for a beak; a **seed spitter**; **moths of glass** that break into splinters.
- Drowned street: a **lamp thief**; a **gulper** that is only two eyes in the water; a **priest** on stilts.
- Engine: a **stoker** with a furnace for a belly; **spark bats** in the pipes; a **press**, which is a machine with feet.
- Book: a **blot** that takes his shape; a **heron of ink** that crosses words out; **letters** that crawl like insects.
- Lake: his **reflection**; a **crane** that breaks the ice it stands on; a **knight** frozen into a wave.
- Sky: a **kite with a face**; a **chain walker**; a **nest** that throws eggs.
- Bones: **maggots of fire** in the marrow; **the old guard**, armour with nobody in it.
- Wax: **candle bearers**. They melt while they fight and are weaker the longer it goes on.

## How it is made now

**Drawing and building are the same step.** A room is one function in `Tools/art/pixel/places*.py`: it draws the picture (`stage.py`: material, tone, one light) and says at the same time where
he can stand, what moves and who lives there. Unity builds the scene from that list. No tiles, no lip, no grass machine. So the ground can be a roof, a wheel or a sentence.

1. One picture of every region, 640x360, with hero and one creature in it. All of them side by side. Two that feel related: one is done again.
2. The toy of the region in grey, tried by hand.
3. Six to ten rooms: seen early, a loop, a way back. Rules in `REDESIGN.md`.
4. Creatures, then the boss, who uses the toy.

## The first boss: The Weigher (hanging town)

One sentence: **the arena is a pair of scales, and she is heavier than you.**

- Who: a shoebill, grey, stooped, as tall as a door (about 72 dots). She weighed the bread of the town. Nobody has come for bread in years, so she weighs whoever comes. Iron weights hang from her belt; the bill is a scoop.
- Where: past the gallery, x 128 to 176, y 44 to 72, under the same branch. Two pans of wicker, 13 units wide each, 3 apart, on one beam. Below is the fog. Beyond her the way to the glass house, a gap only the dash can cross.
- The scales: the difference in weight decides the height, softly, up to 6 units each way. Nobody: level. He is 1, she is 4, an iron weight is 1.
- What she does, each with a warning of 700 ms or more:
  1. **Drop.** She goes up out of the picture, a shadow lies on one pan, she comes down on it. That pan falls, the other throws him up. In the air over her he sees her back: her bill is stuck in the wicker for 1.4 s. This is the best moment to hit her, and he gets it by standing on the *other* pan.
  2. **Scoop.** Bill low, drawn back, once along her pan. Jump over it or be on the other pan.
  3. **Weights.** Three irons in an arc onto his pan. Each one that lies there makes it heavier, towards the fog. A blow knocks an iron off, and one knocked at her hurts her.
  4. **Tilt** (from half her life on). She walks to the outer end of her pan, and both pans lean.
- From a third of her life on: the rope frays, the pans swing, the pauses are shorter. She is the first creature in the game that shows him his own rule: the closer to the end, the stronger.
- Her end: she takes off the belt, weight by weight, and her pan rises with every one. When the last is gone she is lighter than he is, and goes up out of the picture. No blood. The dash lies in the empty pan.
- Until she is there, the dash lies in the gallery (`town_dash` in town.py). It has to go when she comes.

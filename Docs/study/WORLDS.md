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

### As built (2026-12-26)

Health 84, three phases, a fight of about a minute. The camera stands still on the arena (it is exactly one picture wide). Whoever is thrown is in the air for almost two
seconds, so her bill stays stuck for 2.6 s: a weak moment has to last until he can be there. Her body does not hurt while she is stuck or pulling free. "Tilt" was left out.
Beaten, she gives the dash, and both gates stay open.

## The passages between places

No door, no black screen, no name plate. One picture, drawn dot for dot the same in both scenes, and he is handed over in its middle with the same speed and the same camera.
- **Down** (abbey to town): a fall, dark in the middle, one way.
- **Sideways, both ways** (town to glass house, and most others): a corridor that is lit and fills the whole screen, 52 units long, floor 4 units under the middle. It does not
  have to be dark: the finished game loses one frame at most, and both sides show the same picture. **What it is made of changes on the way**: it begins as the place he leaves
  and ends as the place he comes to. Dust and drifting things fade in there, because they are not the same on both sides. The name of the place comes when he is out of it.

## The glass house on the sleeper (scene `Glass`, replaces `Right`)

It is the crossroads of the game: town (left), lake, street, sky, the last stair behind the seal, the merchant's lantern. It also keeps wall jump, double jump and the spear's grave.

**The one thing**: the ground is alive. All of it is one curve, her back, and it is drawn as one picture that swells in columns of whole dots. Iron does not breathe. So every gap
between feathers and iron opens and closes, every five and a half seconds, and he learns to wait for her. **Seeds**: struck, they shoot up into a step, hold for six seconds, and wither.
A seed that stands on her chest goes up with her chest. That is the whole vocabulary; everything else is made of these two.

| Space | What it is for |
| --- | --- |
| 1 The fan | Grand arrival. All ribs run to one point, her face sleeps under his feet. One seed, one ledge: strike it by accident, learn it |
| 2 The shoulder | The slope begins to move. An iron gallery that can be reached only when she has breathed in. Nothing can hurt him here |
| 3 The chest | It moves most. Gardeners on it, a hearth on iron beside it. Seed and breath together: only both reach the high gallery |
| 4 The galleries | Along the ribs, high up, back to the left over the fan. Glass moths, panes that break under him. Wall jump at the end, and a drop back into 1 |
| 5 Under the wing | The crease behind the shoulder opens when she breathes in. Warm, dark, down; her heart is heard. Double jump. The way to the street |
| 6 The tail | Long feathers as bridges over nothing. The way to the lake |
| 7 The top of the dome | Outside, on the glass. The way to the sky, the merchant's lantern |
| 8 The first gardener | Boss. She keeps the sleeper asleep. She cuts the seeds he grew, and he has to make her cut at the wrong moment |

### As built, spaces 1 to 3 (2026-12-26)

- `glass.py` draws and describes it (scene `Glass`, box 0..184 x 84), `greenhouse.py` holds its materials (panes, feathers, moss, ivy) for the region and the passage, `props.py` the money crystal every new place shares.
- Her back is `TOP`, how far it swells is `SWELL` (0 at the ends, 3.1 over the chest). `Sleeper` moves picture and floor, `Sleeper.Breath` is 0..1. In 2 s, full .7, out 2.2, empty .6.
- What is red can be stood on: seed and step have the same red. Nothing in the background lies level, or it looks like a floor.
- Reach: a jump is 7.2 up. A seed gives 4.6, her breath up to 3.1. The gallery at 57.4 needs both (56.1 without the breath, 58.5 with it). Work this out before hanging anything.
- `Glass_9` at x 181 is a door for now, into the old `Right`. It goes when spaces 4 to 7 are there.

### What a passage must keep (measured in the finished game: `Ashenlum.exe -walk`)

- His keys. The first physics step over there comes before the keys are read, and he braked from 13 to 6. Now his direction is handed over with him (`PlayerMovement.Arrive`).
- His feet. Sideways he is only handed over while he stands: a jump or a dash would break off in the middle (`Walks`, up to 14 units past the middle).
- His built-up speed (`MovementFlow.Keep`), and the place where he was *drawn*, not where his body is.
- The next scene starts to load 24 units before the middle, or he would be held in a picture that is lit.
- Result: speed never changes, one or two pictures of sixty in a second stand still at the change.

### Layout of spaces 4 to 8 (decided 2026-12-26, numbers are units)

Box grows to 0..312 x 0..116. Her back is one curve from 52 to 188, then comes the crease, then the tail, which does not breathe.

- **Crease** 188..194, y 40: a fold of feathers lies over it like a floor (one-way, so he can jump up through it at any time). When `Breath` is over .6 it draws back and whoever stands there falls into 5.
- **5 Under the wing**: a cave cut into her, x 128..194, y 10..36, drawn as a still piece in front of the body. Floor y 14. Her heart hangs in the middle and glows with the breath: it is the lamp of the room. Double jump on a ledge at the left end (needs the seed there). Lower left the way to the street. Back up: iron steps 5 apart under the crease.
- **6 The tail**: x 194..300, long feathers as bridges, 14 long, gaps 6, 9, 11 (the last one needs dash or double jump), nothing under them: the drop leads to the floor of 5's outside, not to death. Way to the lake at the right end.
- **4 The galleries**: from the gallery (121, 62) to the left: (107, 66), panes that break .5 s after he steps on them and grow back after 4 s at (97, 69) and (89, 69), (78, 72), wall jump at (64, 74). From there a drop back to the fan.
- **7 The top of the dome**: up between two iron pillars at x 150..154 from y 60 (wall jump). Outside: x 100..184, y 90..112, own sky in front of the panes. Merchant's lantern in the middle, way to the sky at the right.
- **8 The first gardener**: behind the tail or under 7, one picture wide, floor is her back. Decide when 4 to 7 can be walked.
- Creatures: gardener on the chest (142..166) and the tail, seed spitter on the walls of 5 and on the galleries, glass moths over the fan and in 4.

# What the night school decided (2026-12-25)

One page out of all the lessons. The proof for every line stands in the file named beside it. `GAME.md` stays the idea of the game;
where this page is newer (order of work, look, first ten minutes) this page wins.

> **Newer than everything below (2026-12-25, noon): the game becomes pixel art.** Ahmad finds the whole drawing and its concept wrong and chose pixel art himself.
> The way of drawing is `pixel.md`, the sample is `Docs/concept/pixel/room.html`. **The work of now is `PIXEL_PLAN.md`: everything into pixel art.** Rows 6 and 8, and steps 3b, 4 and 5, speak of the painted pictures: they stay in the game
> only until the pixel pictures replace them. No more painted work is begun. What is about hands, rooms, story and testing still holds.

## 1. Faults that more than one team found without asking each other

These come first, because two different roads led to the same place.

| # | Fault | Found by | Cure | State |
| --- | --- | --- | --- | --- |
| 1 | Nothing can be seen: hero, enemy, edge and wall have the same brightness | Ahmad; `art.md` D 1-4; `story_and_buyers.md` 7.1, 7.2 | One calm tone curve instead of strokes (`Ash.shader`) | **Done.** Middle 10, black 43 %, unrest 1.3 (was 2, 74 %, 3.1). No real person has looked yet |
| 2 | Nobody says why I am here | `players.md` lost 10; `story` 7.4, rule 3; `maps.md` C13 | A person says the goal in one line and it is seen on the same screen before minute 3 | Open |
| 3 | "E - Give light (25)" is the biggest thing on the screen, in 15 or more places, and nothing visible happens | `maps.md` F6; `art.md` D10; `story` 7.5 | Give only where the change happens on the same screen: a bird, a wall of ice, a town. No number. Small, beside the thing | Open |
| 4 | Six keys at once on the first screen | `maps.md` F8; `players.md` lost 4; seen again tonight | One key, painted beside the thing it is for, after 4 s without finding it | Open |
| 5 | All rooms are one room, all regions one region | Ahmad; `maps.md` F1, F4; `story` C2 (28 % of bad reviews name it) | A shape word for each room before any tile; a way of moving for each region | Open |
| 6 | It looks like Hollow Knight | Ahmad; `story` C2 (23 %); `art.md` E | The body that breaks open into fire must be readable in the first picture | **In the game:** a tall raven of coal, one crack while he is whole, a net of cracks when hurt, a burning bird near death. No stranger has looked |
| 7 | What matters stands in a corner | `players.md` B, lost 5 | The body itself shows how broken he is. The bar appears when he is first hurt | Open |
| 8 | Drawn for children | Ahmad; `art.md` C, D 6-9; `story` 7.9 | Draw hero and bosses anew from real birds | **Practised.** King, scavenger, hero and one room in `Docs/study/practice/`, recipes in `art_practice.md`. The scavenger and the hero are in the game and move, and 112 props and far shapes are new in every region (`art_practice.md` 7). So is the stone of every room. So is the hearth. Bosses, furniture and townspeople are still the old ones. No stranger has looked |
| 9 | One cannot tell whether a blow landed | `players.md` lost 9; `story` C2 (22 % say clumsy or floaty) | `motion.md` F. White at once, the blade inside the enemy in the frozen picture, the dead stay, air does not shake | **Done** for ordinary enemies and the flash of the bosses. Waits for Ahmad's hands. `Docs/concept/clear/strike.jpg` |
| 10 | Nobody new knows that holding jumps higher (4 of 4) | `players.md` B | The first step that needs a full jump shows the key **held**, and nothing else is asked there | Open |

Seen tonight with the test player's new menu keys: the map is blue and purple, which nothing else in the game is; the bag shows three large
crosses that nobody explains, and its ability icons lie over each other.

## 2. Where the teams disagree, and what we do

- **Nearer camera or room to see?** Artists want the hero at 12-15 % of the screen height (today 8 %). Designers need a whole obstacle in one view.
  We try a view 40 units wide in place of 48 and a drawing a quarter taller than his collider. A jump of 15 still fits. Measured in grey before anything is drawn.
- **Tell the goal, or let him wonder?** In 7 games watched the goal comes late or never. We still say it early: we are unknown, and nobody gives us their patience.
- **Teach without words, or with a key on the screen?** People who hardly play do not find it alone. The key is shown, but late and only to those who need it.
- **Hard or kind?** 45 % of the bad reviews say punishing or frustrating. The walk back after death stays under 20 seconds, and death never takes an upgrade.
- **Which way at the start?** Veterans go left first, people who hardly play go right. So the way is right, and left holds one small thing worth finding. Never a bare wall.

## 3. The story: a proposal, not decided

You froze to death covering your daughter. The King stole the fire to keep his sick son alive through the one night in which the weak die.
Bringing back the morning wakes your child and will cost him his. Whole text: `story_and_buyers.md` 4 and 5.

- Better than today: there is somebody to love, the enemy is partly right, and the last choice hurts.
- The danger: a thief who acts out of a parent's grief is close to the owl in Ori, and a fading fire that is kept alive by force is close to Dark Souls.
  What is ours has to carry it: you are the dead parent, and you pay with your own body.
- Until Ahmad has heard it, only placeholder words in the grey rooms use it. The film that exists is not thrown away.

## 4. Order of work

No step begins before the one above it has passed. "Cold" means a player who is told nothing.
The aim of steps 1 to 7 is **two short pieces good enough to sell**, and nothing else (`production.md`): ten minutes that teach, and a stretch from the middle where everything works.

| Step | What | Who | Passed when |
| --- | --- | --- | --- |
| 1 | **The hands.** Running, jumping, the blow, being hit, on one flat grey floor with one kiwi | coder, design-lead | The numbers in `motion.md` are met; Ahmad plays it and does not say slippery. **Measured (`Playtest.Feel`): run 0.30 → 0.08 s, stop 0.30 → 0.06, turn 0.38 → 0.12, thrown when hit 5.6 → 1.9 units, jump unchanged 7.2 / 15.0. Only his hands are missing** |
| 1b | **Three grey rooms from the middle:** all he can do is there from the start: give, break, burn, dash. Kiwis, a pigeon, one big one | design-lead, coder | The veteran wants another go. Fighting cracked is chosen on purpose at least once. If not, the idea changes here, while it is cheap |
| 2 | **The first ten minutes in grey:** 14 rooms, plans in `maps.md` G. Own scene, the old start stays playable | design-lead, coder | Every room has its shape word; no flat floor over 24 units; every way out is the lightest hole; nobody can be stranded |
| 3 | **Cold test:** newcomer, then veteran, then buyer | the three players, then qa-lead | The newcomer says by himself "I break, and I get stronger", finds each way out in 10 s, and can say where he is going |
| 3b | **Does a drawing by code hold when it moves?** The scavenger walks, warns and bites in the game | artist, art-lead | **Yes, to my eye.** Drawn once in five layers and bent over a skeleton (`Tools/art/practice/move.py`), so nothing can flicker; 21 pictures, `ScavengerBuilder`. It stands in for the three kiwis in Emberfall. No stranger has looked. Beside it the old skulls, pots and platforms look drawn for children: they are next |
| 4 | **The hero** in three states (in the game), the first enemy (in the game), the props that stand beside them and the rock (in the game), then the Gate Warden | art-lead, artist | `art.md` E tests 2, 3 and 5; told apart in black at the size of the game. Those tests need strangers and are not passed yet |
| 5 | **Both pieces dressed:** air, light, sound, the film in front. One finished room first: with it the Steam page and the first moving picture can go up (Ahmad decides when) | artist, story-lead | `study_values.py` inside the limits; the blur test finds hero and way out |
| 6 | **Real people.** Ahmad first, then five who have never seen it, watched in silence | Ahmad | 4 of 5 say who they are, what was taken and what to do. Nobody asks for a key twice. 4 of 5 want to go on. If not, the idea changes and not the decoration |
| 7 | The Marshal and the village: the demo, 25-30 minutes | all | Half the players pass minute 15 |
| 8 | One region at a time, the weakest old one first, each joined by a mixed room, a throat and a view | all | `maps.md` C and E |

What we do **not** do before step 6 has passed: new regions, weapons, bosses, talismans or shop goods, more decoration in old rooms. What exists stays, and is left alone.

## 5. The company

| Team | Leads | Makes | Has learned from |
| --- | --- | --- | --- |
| Design | design-lead | coder | `maps.md`: six openings taken apart, 25 rules |
| Picture | art-lead | artist | `art.md`: 13 dark games measured, 25 rules; `art_practice.md` |
| Movement and blows | code-lead | coder | `motion.md` |
| Story and shop | story-lead | story-lead | `story_and_buyers.md`: 280 bad reviews counted |
| Finishing it | the director | the director | `production.md`: five people who finished a game alone or nearly alone |
| Players | qa-lead | newcomer, veteran, buyer | `players.md`: 13 real people; `players_2.md` |

A lead signs a piece only against the rules in his own file, with the number of the rule. A picture without a measurement, or a room without a cold
test, is not finished.

## 6. What none of us can know

- No agent is a person. Our test players behave like the people we watched, but they cannot be bored, proud or moved.
- They see still pictures while time stands still. How hard a fight is, and how it feels in the hand, only real hands can say.
- Every size and time in the plans is a first try until step 3.

## 7. What should make people stop and stare (2026-12-26)

Asked for by Ahmad on 2026-12-26: ideas the world sees and is amazed by. Each has to be understood from five seconds of film without a word.
Marked with what it is: BUILT, TRY-OUT (a room of its own, easy to take away), or IDEA (nobody has decided it).

| | What one sees | State |
|---|---|---|
| The fire is his life, his light and his speed | A candle while he stands, a tail as long as himself while he runs. The less life, the further it reaches. | TRY-OUT: scene `Cave`, `Assets/Scripts/World/Cave` |
| Paintings that move while he runs | Old birds on a cave wall run beside him and jump before he has to. A story happens as he walks past, and un-happens when he walks back. | TRY-OUT: same scene |
| The book writes about you | A line about what this player really did, then his name is crossed out. | BUILT: `Chronicle.cs` |
| The ground is asleep | In the glass house the picture draws back and back until one sees that he has been walking on a bird. Late in the game she wakes. | IDEA (the bird is there, the wide picture is not) |
| One fall through the whole world | Sky, clouds, glass house, street and further, without a cut. | IDEA (sky to glass house is built) |
| The beat | In the engine a blow on the beat is stronger, and every good one adds an instrument. | IDEA (the beat is there) |
| The lake has two sides | He turns over through the ice and walks on its underside. What he breaks on one side is broken on the other. | IDEA, goes into the lake |
| It remembers you | A boss that killed him greets him differently the next time and opens with something else. | IDEA |
| Where you died | A statue of ash stays where he fell, and he can stand on it. It may never close a way. | IDEA |
| The way back | At the end one run through every region with everything he has learned, while the bird under the world wakes. | IDEA |
| A ring of fire | With the long tail he can run a circle. If the tail closes on itself, what is inside burns. Draws the eye in a film and costs no new key. | IDEA, first thing to try with the tail |
| The map is a bird | The more of the map is drawn, the clearer it becomes: the regions are its wings, its breast, its head. Nobody says so. | IDEA, cheap, needs `MapBaker` to place the regions |

Order: the tail (if it is liked) goes to the hero everywhere, then the ring. The lake gets its two sides when it is built. The wide picture of the sleeper is the
first shot of the first trailer, with the book as the second.

How it is let out (Ahmad, 2026-12-26): finish it, give it to a few friends and listen, then a test on Steam, then the release. Advice given to him: a free demo of
one or two regions that are polished to the end, the store page early, and the use of AI told openly.

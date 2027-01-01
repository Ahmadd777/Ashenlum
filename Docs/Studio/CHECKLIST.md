# The checklist: is it a game worth playing? (سلمى, 2027-01-01)

From 17 videos (`notes_first_half.md` = A, `notes_second_half.md` = B; the seconds stand there). All were read word by word, most also seen as still pictures. Nobody listened to sound or sat through one.
**Order matters: a No in part 1 is repaired before anything in part 3 or 4 is made.** The state column is only what was tested; "?" means nobody has looked.
Who: D كريم design, P آدم programming, A نور art, Y يزن animation and sound, T سلمى testing, O the owner and real people.

## 1. Fun: one enemy, one room
| # | Yes or no | Who | Now | From |
|---|---|---|---|---|
| 1 | To hurt an enemy, must he be where it can hurt him? | D | No for the ground bird: dead in 0.8 s, first bite after 0.91 s (read from files) | A1, A2 |
| 2 | Does mashing fail, and does a right answer win quickly? | D | No (same numbers) | A9 |
| 3 | Is fighting nearly dead worth it, measured: faster kill or more reward than at full life? | D, P | Files say 2, 3, 5 damage. Never shown to the player in the first area | B 2b |
| 4 | Does a stranger say by himself "nearly dead makes me stronger"? | D, O | No: عمر did not | B 10 |
| 5 | Does each enemy ask for a different answer? | D | Designed by كريم, not built | B 2a |
| 6 | After pressure, is there a moment of relief, and does the prize change what he does next? | D, Y | ? | A5, A6 |
| 7 | Is it nice only to run and jump in an empty room? | O | ? needs hands | A7 |

## 2. The hand and the answer (smallest things)
| # | Yes or no | Who | Now | From |
|---|---|---|---|---|
| 8 | Same press, same jump, every time? | P | No by the code; repair written, not proven | رامي |
| 9 | Can he always jump out of a strike, and is he never stopped dead by his own attack? | P, D | No by the code | A20 |
| 10 | Does every warning stay visible until the blow? | P, Y | No for the ground bird | رامي |
| 11 | Strike, hit, kill, dash, land, hurt: a picture, a sound and a movement each? | Y | ? | B 1 |
| 12 | Is no action and no change of an enemy silent? | Y | ? a script can list them | B 1 |
| 13 | Does every moment in which nothing can hurt him have a price? | D, P | ? | B 2b |

## 3. Rooms, teaching, difficulty
| # | Yes or no | Who | Now | From |
|---|---|---|---|---|
| 14 | Asked at any moment, can he say what he is trying to do? | D | No: عمر "nothing told me why" | A10 |
| 14b | After the opening, does a new player say by himself that he climbs to bring the fire back for his daughter? **Ask only once design step 2 is in the game** | D, T | Not built (reason chosen by the owner, 2027-01-01, passed on by كريم) | owner |
| 15 | Is a new thing seen safely before it is needed, with nothing else attacking? | D | No: thorns x 102, then a bird | A12, B 4 |
| 16 | After a death, can he say what he would do differently? | D | No at the town porch: could not tell what hit him | B 3 |
| 17 | From death back to the same place under 20 s, nothing to gather again? | D | Half: the market is a fire now; a death before it still goes to Emberfall | B 3 |
| 18 | Does no safe-looking ground kill? | P | Net x 34-76 repaired (0 lost, 3 of 3). **No: left end of the arrival net, x 4** | round 1 |
| 19 | Does what is shut look shut, and no text says "go" before it is open? | D, P | Words repaired; نادين still struck the shut roots for 3 turns | B 4, round 1 |
| 20 | One sentence of what happens in each room, and two ways through? | D | ? | B 4 |
| 21 | Do the hands do something else at least every 90 s? | D, T | ? | A15 |
| 22 | In the first five minutes, something he sees and cannot reach yet? | D, A | ? | A16 |
| 23 | Does each dead end pay something he can feel? | D | ? | B 5 |

## 4. The whole game and selling it
| # | Yes or no | Who | Now | From |
|---|---|---|---|---|
| 24 | Is one short stretch good enough to sell, before more is built? | all | No: ten regions, none finished | A18 |
| 25 | Does each planned thing have its cost beside its worth? | all | ? | B 9 |
| 26 | Six silent seconds: does a stranger understand the idea and want it? | A, Y, O | ? | B 10 |
| 27 | One picture among five rivals: does he pick ours? | A, O | ? | B 8 |
| 28 | Have real people played it while we watched without a word? | O | No | B 6, B 7 |

## Iteration, the rule for all
Play cold, write what happened with place and count, repair one cause, play the same place with a **new** player, compare. A tester's pain is believed, his cure is not. A repair without an "after" is not finished.

## What changes in the game because of this (first lot)
1. The net that kills (18). 2. Same jump every time, jump out of a strike, warnings that stay (8-10). 3. The ground bird cannot be beaten by mashing, and "less life, harder blows" is learned on it when hurt (1-4): كريم's steps 1 and 2. 4. "Jump in" only when open (19). 5. A fire in the town (17). 6. No foes on the first porch (16).

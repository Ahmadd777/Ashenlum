# Round 2, after the first repairs (سلمى, 2027-01-01), version d2f45a06

Played in Unity, in real time (median 58 frames a second; Unity itself was not being pushed), by three programs: نادين (cold newcomer, 32 turns), رامي (tester), جود (streamer, 43 turns). No person, not the exe. The game pauses between turns, so nothing here judges speed or fun. Evidence: `Test/round2/`.

## Before and after
| Round 1 | Now | |
|---|---|---|
| Net x 34-76 drained life to death, 3 of 3 | 0 lost at x 48, 55, 62, 10 s each; net x 85-121 2 of 2 | better |
| Newcomer dead on the porch x 60-73, three birds | no bird there any more; نادين reached x 121 alive with 50 life | better |
| "Jump in" shown while the roots are shut | not seen while shut in the pictures of نادين and جود. نادين still lost 3 turns striking them | half |
| Fire a whole area back | the market is now a fire (رامي). But a death **before** reaching it still goes to Emberfall, and that is where جود died | half |
| Ledge, thorns x 102, then bird | جود: same 30 life lost at x 102 and 112 in both of his passes | not better (design step 2) |
| First bird unseen | touch costs 15 without fair warning: 30 of 30 placed runs; نادين lost 35 in one second | not better (design step 2) |

## New, ranked
| # | What | How often | Owner |
|---|---|---|---|
| 1 | **Arrival in the town: leaving the first net on the left, or holding left while falling, is a fall.** The net starts at x 4, nothing marks the end. جود died there with 1 life; رامي lost 10 | 2 players; placed 10 of 10 | design: net further left, or a wall |
| 2 | **Map says "100% explored" minutes after arriving** and shows the whole town: the town is one single room in the save | 2 of 2 who opened it | programming |
| 3 | Lift at x 80: from the right basket he hits the hidden underside of the left one and can fall for 10 | play 2 of 2, placed at x 79.9 and from 81.2: 6 of 6; x 80.5-81.2 is free, 4 of 4 | design, programming |
| 4 | Net ends at x 121 in nothing, no sign. نادين and رامي lost 10 | 2 of 2 who went there | design |
| 5 | "Hold to heal" stays over the picture from the first hit to the passage if he does not heal, and seems to keep "Jump in" from showing (guess) | نادين, جود | programming, design |
| 6 | One button wins every fight in the first area | جود | design step 2 |
| 7 | Dull: pictures 10-17 (arches to the fire), 39-41 (town, no enemy) | جود | design |

Worth keeping: **waking the bird when nearly dead** (20 life left, pays, 1 left, roots fall, drop into the town) was جود's only clip and نادين's best moment was the same fall. This is our hook working.
Works: 0 freezes, esc while dying safe (fall only), bird struck in its dive 15 of 15 won, waking, healing, passage.
Not tested: death by an enemy, upper town birds, lost lumens, save and load, gamepad, sound, the exe.
Tool fault, ours: the newcomer's key list lacks `f`, so نادين could not heal. Her "never healed" says nothing about the game. `f` belongs in `.claude/agents/player-newcomer.md`.

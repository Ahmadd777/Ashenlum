# 01 Maps: Emberfall and the Hanging Town. لينا for كريم (replaces draft_maps.md; follows decisions.md)

Marks: **[R]** read in a file, **[C]** computed by `check_town.py` (result: **0 failures**, output `check_out.txt`), **[S]** seen on a staged picture, **[G]** my guess. I played nothing.
Picture 40 x 22.5: he sees 19 behind, 21 ahead, 7.4 under and 15.1 over his feet. Body 0.65 x 1.48.
Jump curve, rebuilt from the code (7.2 up, 15.0 across, as measured):

| landing higher by | 6 | 5 | 4 | 3 | 2 | 0 | -4 | -8 |
|---|---|---|---|---|---|---|---|---|
| reach | 10.5 | 11.5 | 12.3 | 13.0 | 13.7 | 15.0 | 17.6 | 20.2 |

Jump + Dash: about 25 in my rebuild, about 20 in the rules. Open. Nothing here needs Dash.

## (a) What is wrong now

| # | Where | What | Evidence |
|---|---|---|---|
| 1 | Town, net 34-76, y 7.5 | Its middle hangs inside "The deep" (top y 3.5): feet at 2.3 standing, 1.5 after a fall. Standing at x 44-66 costs 10 life and puts him back on the same net. **Proven in round 1: 3 of 3 spots, one of them to death** | R, C, **run in Unity** |
| 2 | Town, net 85-121, y 9 | Right end leads to nothing; walked off three times. (That a hard fall costs life here was wrong: 0 lost, 2 of 2 in round 1) | `first_play.md` |
| 3 | Market, first bridge | Three foes where people belong; weaver x48.2 stabs onto the first bridge | R |
| 4 | Lift knot (76.6, 19.2) | Can be cut from the deck. The basket leaves without him, back after about 11 s | R, C |
| 5 | Bridge end (76.3, 35) | No post, no rope: looks broken | R, S |
| 6 | Tray (100.2, 57) | Not reachable with what he has (slab at y 57.8 holds his feet at 56.3) | C |
| 7 | Town | Two black front shapes hide the play at (72, 57) and (110, 34); nobody lives anywhere | S, R |
| 8 | Emberfall | Floor flat for 72 units (x 19-91) and 64 (x 111-175); limit is 24 | R |
| 9 | Emberfall x 176 | The way on is a black hole, like the old trap | `first_play.md` 20 |

## (b) Emberfall (step 2)

Ground at x 164-175 checked: flat, y -6, roof y 10 [R `Temp/geo`]. The shaft is x 176-184.

| # | What | Exactly | Why | It worked if |
|---|---|---|---|---|
| E-a | **A rim before the shaft.** Hall is not made longer: shaft and passage picture are fixed at x 180 | `FirstArea.Shape`: `Fill(map, rock, 174, -6, 175, -5)`: 2 wide, top at y -4. Then `world.py Emberfall ground`, then Paint | Nothing is pushed in, no bird walks in, and the hole now looks like a well, not like the old trap | Bird and player fight 60 s, neither falls |
| E-a2 | **The hall ends at the shaft.** The ledge behind it is closed | `FirstArea.StepTwo`, after the rim: `Fill(map, rock, 184, -6, 188, 9)`. Then `world.py Emberfall ground`, Paint, bake the map | Holding right through the whole jump carried him over the hole to an empty ledge (x 184-189). Now he meets rock and slides into the well. Not rewarded: whoever only holds right would find it, and it would stand between the bird and the fall | 10 jumps with right held, from x 170 to 175.9: 10 falls, all land on the first net |
| E-c0 | **Roots at the bird's side** (round 3) | `Roots ember_bird` (the one with x > 100): position x 164.5 -> **154**, y -6. Box 2 wide, tall 16.5 -> **17.5**, offset y 8.75 (the roof is one higher here: 11, not 10). Picture tiled, not stretched, and drawn **behind him** (نور: `Docs/Studio/Art/samer/roots`). Bird house to x 141.5, swords to x 160.5. Skin: as in `StepTwo`, from the new box. The bird's range (`HungryLamp`'s box): in the world today x 143-151, new **x 143-154**: **the bird is drawn at exactly 1 now, not 1.15** (نور: 1.15 breaks her dots), so the local numbers are the real ones: size **(11, 4.6)**, offset **(1.5, 2.3)** | He stands at 152.7 when the roots stop him: the bird is 6 away, whole in the picture, and `E - Wake the bird` stands over her **while he strikes the roots**. Before: 16 away, half out of the picture | test 20 |
| E-c1 | **What the roots answer** | see 03 (c), "Cold roots" | | test 20 |
| E-b | Scavenger E5 | x 171, y -6; **zone and patrol 166-173** (not 175: the rim). Seen over the roots at the edge of the picture (from x 153 he sees to 174) | زيد, D1 | seen before the roots burn |
| E-c | Pigeon E2 | (80, 13), patrol 76-84. Notices at 9; fire x 63 is 13 away, Old Bird x 66 is 10 away | roof at 25 | nobody is attacked at the fire |
| E-d | Scavenger E3 | **x 126, zone 118-133, patrol 124-131** (was 123, 116-133) | who jumps the thorns lands at x 118: then 8 units of room, not 3-5 | nobody is struck within 1 s of landing |
| E-i | **Thorns** (round 1) | see "The thorns" below | he met them falling, they lay under the picture | test 15 |
| E-e | Town shows itself early, pictures only | `washing` from (165.8, 8); `bell` at (172.5, 10); rope x 182 from y 10 to **-23.5** with a `tray` at (182, -12); order -5 | One room early | asked before the jump, he says "houses / things that hang" |
| E-f | Warm light from below | **one light** at (179.5, -14), radius **9**, f2b85a. (The second one is out: it would go out in front of his eyes when the scenes change.) Further down the light is painted, see "The fall" | hole = way on | jumps within 5 s |
| E-g | Old Bird | (66, 5), right of the fire (its picture covers about 60-66) | هالة | |
| E-h | King's light | see "The King's light" below | | |

**The fall into the town (round 1: about 1.5 s of pure black).** Not wanted. Only the moment of the change has to be dark, and it needs far less. He sees 15 above his feet and 7.4 under them, so everything higher than 17 above the middle of the passage (y -41) or lower than 10 under it can be seen without showing at the change.

| Who | What |
|---|---|
| سامر, `throat.py` `abbey_town` | d = units under the middle. Roots stay readable down to **d -17** (today they are as good as black from about -26), their under sides with a thin warm rim, warmer the deeper. From **d 10** (today 16.6) the warm light of the town on the wood, first a few dots, then rings; at d 11-16 one rope and the edge of a tray. ~~Between -17 and 10 nothing but night~~ **Out:** نور drew it from the roots to the town in three stretches (stone, brick with windows and lamps, the town's wood); no black is wanted any more |
| آدم, `ThroatBuilder.FromEmberfall` | `dark` 12.5 -> **24**, as the lit passages have it: the town is loaded earlier, so nothing waits in the dark. Falling 24 units takes 1.2 s |
| Result [C] | black for about 4.5 units, **.25 s** |

**The thorns, made new (round 1).** What happened [logged]: he ran off the step at x 100 (feet -2) at about 13/s and came down at x 104.8. The thorns begin at 104. The bank is 4 wide, a runner needs 5. They also lie 3 under the bank, so they enter the picture only while he falls.

| In `FirstArea.Shape` | Exactly |
|---|---|
| bank longer | `Fill(map, rock, 104, -9, 106, -7)` |
| thorns narrower and higher | `Fill(map, rock, 107, -9, 110, -8)`: their floor is at y -7, was -9 |
| **a stone lip before them** | `Fill(map, rock, 106, -6, 106, -6)`: 1 wide, top at y -5 |
| old pit | delete "Pit Spikes 104" with its picture; new one `Spikes(107, 111, -7, 104.5, 112.5, -6)`, still 15 |
| "Platform 105-109 at -3" | delete: it would hang 1 above the lip and close the way. Nothing stood on it; the coins at (121, -1) are 5 up from the floor behind, as before |
| then | `world.py Emberfall ground`, Paint |

Now: a runner lands at 104.8 on rock and the lip at 106 stops him, with the thorns in front of him, 1 lower. From the step at x 96-100 they are 5 under his feet and in the picture (7.4). Then one jump of 5 units; he can do 15. Nothing else is near: E3 is 20 away. First seen safe, then needed.
Not solved: from the top (x 91, feet 5) he still cannot see what is below. Running off there is safe: he comes down at x 99.5 on the step [logged twice].

Not changed: the long flat floors. The hearth hall is one painted picture over x 24-94.5. The pigeon now stands in the emptiest part of it.

## (c) The town

### Stops

| # | Stop, shape | Job; one new thing | Eye sees first | Shows the way on (same picture) | If he falls |
|---|---|---|---|---|---|
| 1 | Arrival net, **bowl** | land; a bell he can strike | Boy at (34.5, 13), his lit window | the Boy | cannot |
| 2 | Boy's house, **balcony** | first person | Boy | two cups and a light knot, lamp at x 49.5 | market net, up at x 35 (5.3); 4 s |
| 3 | Little lift, **pair of cups** | weight, safe | the high cup | Baker and her dark window | same net |
| 4 | Market, **long table** | people, rest; sparks for a window | Baker, Rope Man | basket x 78.6 and bright knot, lamp | net, up at x 74 (6.2) or at the lift |
| 5 | Last house (91, 13.5), **full stop** | ends the street: empty, dark, coins | a dark door | the lift, 10 to the left | deep, 10 life, put back |
| 6 | Great lift, **shaft** | weight on the way, once | the knot | at the top: fire, lit window, weaver left; long dark deck, lamp, kiwi right | net below |
| 7 | T1, left upper bridge, **broken rope** | first weaver, alone | her at (71.5, 44) | the fire behind her | net; back in about 8 s |
| 8 | Upper fire (62, 36), **nest** | rest, Washer | fire | King's light when he turns right | - |
| 9 | T2, long dark deck 84.5-101.5, **empty market** | runner on flat ground | the kiwi among spilled grain | lamp on the pot house | net below / high net |
| 10 | Right bridge 101.5-109.5, **short rope** | breathe | pot house | pot house | high net, 2 jumps, 3 s |
| 11 | T3, trays, **stairs** | weaver over the step he needs | tray (121.5, 40.5) | each tray shows the next two | tray below, or high net (23 down); about 6 s |
| 12 | Weighing hall, **hall** | rest; what she did | hall windows, lit from the start | gate x 133, the King's light in the window | - |
| 13 | The Weigher | the toy is the fight | her | > Glass | net throws him back |
| S | Left wing: bridge, torn house (36, 33), trays, house 8, **loop** | M1 and the wax door; bells above | kiwi before a red door | door; then bells | bridge 1 or net |

**Does the lift have to put him on the left first? No, and I do not force it.** The basket stops 1.1 from the left bridge and 4.7 from the right deck; fire, lit window and a moving weaver are all in the picture at the top [C]. But the knot makes him look right, so some will go right and meet T3 before T1 [G]. Forcing it needs a gap of 17 or a gate, which would cost everybody a wall. Test 12 decides; if it fails, hang the existing `gate` picture at x 82 until he has stood at the fire.

### The foes, final places (D6)

| Foe | Place | Zone / leash | Spare [C] |
|---|---|---|---|
| T1 weaver | **(71.5, 44)**, stays. I moved the line up instead. `tied 12 -> 5.25`: her thread ends under the basket of perch 1. **`width 2.6 -> 5`** | watches x 66.5-76.5; fire and lift basket are outside | 4.8 to the line |
| T2 kiwi | **(99, 34)**, was (107, 34) | zone and patrol 86-100.5: 14.5 flat | 16 to the line; he lands 14.5 away, it notices at 13 |
| T3 weaver | **(122, 57)**, `tied .8` | asleep while he stands on the trays below; seen from tray 2, 6 across | 21.7 to the line |
| M1 kiwi | **(42, 32)** | zone and patrol 41-54 (13 long) | 10 to the line |
| M1 pigeon | **(47, 40)**, was (49, 43) | patrol 45-49 (so it does not notice him at the fire); **leash x 44-54, y 31-42** | 4.1 to the line. It hangs 6 over him: 38.1 to 40.1, fits |

- **The pigeon needs a leash in code:** today it follows him anywhere and up, 6 over his head [R `FlyingEnemyAI`]. Without it D6 cannot hold.
- **A jump does not slow him in her shade.** He flies as fast as he runs: 0.40 s through her old width, she needs 1.0 s. So both: the bridge is broken under her (gap 2.8), and she wakes earlier. A runner then sees the whole warning and is 7 past her when she lands. Nobody who keeps running gets hit.
- **Flat deck for the kiwi: yes, cheap.** The dark house (88.5) becomes a second `market` piece. The same house as below, but dark and empty: that is the point of it. The sagging bridge behind it shrinks to 8.
- **Weaver seen from the first bridge: no.** The picture ends at x 64, y 26; she hangs at (71.5, 44). Dropped.
- **For زيد:** a weaver can be struck while she hangs. Her beak is 5.8 over the left bridge (3.8 over the tray at T3); a full jump with an up-strike reaches 10.4.
- **For هالة:** her rule "no foe within 14 of a speaker" cannot hold at the upper fire. Washer (58.5, 36): kiwi zone ends 4.5 away, pigeon 4.5, weaver 13. None of them may leave its zone.

### Map (one sign = 2.5 units; `b` bell, `v` basket, `k` knot, `H` window, `p` Boy, `*` fire, `u` net, `~` bridge, `-` tray, `0 1 2` perches, `G` end of the line)
```
 70                                          #####################################
 67       |
 65 ##### | ###############################
 62                                        #
 60       |                                 # *                      W
 57                                          ##### ######               ##########
 55                        2    b    b  b  G      -        ____________
 52                                 b   b
 50                         b   1                   -
 47                     b                                uuuuuuuuuuuuuuuu
 45                0                              -
 42 
 40                  -                              -
 37           -             H*                   H
 35               H       ~====~~~~ v    H     ====
 32             ====~    ~~      ~~  ========~~~    -
 30                 ~~~~~                   u         u
 27                   -                      uuuuuuuuu
 25         -          -
 22 
 20    H              -  k
 17  ====                           k
 15              p        v  H  H  v    H
 12          b ====    ~v  ========   u===
 10 uu        uu   ~~~~~         uuuuuu
  7  uuuuuuuuuu uuuuuuuuuuuuuuuuuu
  5 
  2 
    0       20      40      60      80      100     120     140     160     180     
```

### Build table. Step = D13 (town.py from "WHERE EVERYTHING HANGS")

**Step 1, faults, in the town as it is**

| Old | New |
|---|---|
| `book['deep'] = [-20,-9,214,3.5]` | `[-20,-9,214,1.0]`. Deepest old net is then 1.5 |
| Lift `knot=[76.6,19.2]` and its ROPES entry | see "The lift" below |
| bridge end (76.3, 35) | `post(76.3,35)`, `ROPES.append((76.3,35))` |
| town fire 25 life | 0 |
| **the three on the market (round 1: dead there)**: town_kiwi_1 (70), town_scav_1 (62), town_scav_3 (66); and town_weaver_1 (48.2, 23), which stabs the first bridge | **delete now**, not in step 3. Without this, steps 1 and 2 make the market worse: he arrives with less life than عمر did, and the scavenger has 9 |
| a death in the town puts him back in Emberfall until he has rested at (62, 36), and the first weaver stands before that fire | **return point `town_market`** at (64.5, 14.5), no picture, no word, no healing. Standing anywhere on the deck x 58.5-74.5 sets it, **only if the saved scene is not `Town`**, so it never takes the place of a real fire. `SetCheckpoint` does the saving; `FinishCheckpointTeleport` looks only for `CheckPoint`, it must find this too. Not on the travel list |

**Now, before the next replay: the ends of the ground (round 2).** `town_now.py` beside this file puts all of it into `town.py`; it was run on a copy of today's `town.py` and the painter went through (39 solids). `town_step3.txt` has the same for later.

| Found | New |
|---|---|
| Left of the first net he falls (10 of 10). There is already a wall, `left end` at x -.5; the net begins at 4, so who slides down the wall goes through | arrival net from **(-.5, 11.5)** to (32.7, 11.5) |
| Net ends at x 121 in nothing | see "Right end" below |
| Open piece under the lift, x 76-85 | `safety((76, 7.5), (85, 9), .8)` |
| Left end of the market net, x 34 | upright (34, 7.5) to (34, 13) |
| Lift: head against the other basket | baskets let him through from below, as آدم has written. The rule that came with it (`Cut` only if the left basket was just loaded) was **wrong and is out**, see "The lift" below |
| Death between arrival and market goes back to Emberfall | **one return point instead of the one on the market:** x 36, y 13, zone x -.5 to 74.5, and its box from y 5 to 17.5 (today 3 high, so the net is not in it). It still needs firm ground under him |
| Upright net | picture `side_net`, 1 wide, hangs from a rope, tiles downward: سامر. Until it is there, draw the line with `strip_net` turned |

**The lift (round 5, this holds; all earlier ones are out).** Two newcomers of two gave up here. The first struck from the tray and nothing happened. The second cut the knot, fell into the tray and waited in it: it looked like a lift, hung on the knot's own rope, and the real basket hung over her head. So not another patch:

*The basket is the end of the deck. It is tied down. He cuts it, it pulls him up.*

| | Was | Now |
|---|---|---|
| Basket, waiting | y 15, a jump of 2.4 from the deck | **y 14.5, as high as the deck**; `bridge((75,14.5),(77.3,14.5),.1,.1)` leads in. No jump. A lamp on its rim, red cloth: the only basket in the town |
| Knot | (80.5, 17.8), on a rope from above, over the tray | **(79.9, 16.4)**, its middle at y 15.3, chest high at the right rim. Its rope goes **down** to the net. No ROPES entry |
| Knot's box | 1.4 x 1.8 | **x 76.6-81, y 15-17.4**: any blow in the basket hits it, whichever way he faces |
| Cut | waits for one touch of the basket | waits until he has **stood in it .3 s** without a break. Brushing counts for nothing. The basket does not sink (`dip` out), it stays and waits, the knot stays loose |
| `jarHeight` | 5 | **2**: the pull comes about .26 s after the blow |
| He stands in it and does nothing | - | the basket strains at its rope, see "After round 6" |
| Tray (80.5, 9) | under the knot | **gone.** Board (84, 10), only to climb back from the net: 4.5 up |
| Trays x 45.5 and 50.5 | y 20 (7 up, hardly to be reached), 25 | **y 18.5, 24.2**: each at most 5.7 up. A second way up, to the bridge before the fire. Who tries them is right as well |
| `tray.png`, 13 places | round basket on ropes | flat worn board: nobody waits in it (نور) |

**Right end (round 5).** The fallen bird and its sparks drew people to the dead end; out. A piece of step 3 comes forward: lower net (85, 9)-(97, 9), sag 1.5, upright (97, 9 to 20), so the end is in the picture from the lift. High net `safety((94,30.5),(125,30),2.2)`, upright (125, 30 to 57.8), board (121, 33.5). No opening from -.5 to 132 [C, `lift5_check.py` and `check_ends.py`].

**After round 6 (first newcomer through the town; the lift works). Four small things, all code or numbers, none urgent:**
1. **The lift says what it waits for.** She stood in it, waited, pressed E, then struck: about 6 turns. From .5 s after he steps in, every 1.5 s: the basket strains up .25, the tight rope jerks it back, the knot swings, a creak. Takes the place of the single swing at 4 s. `Drop` must then also start at `low + .3`.
2. **The lift stays up as long as he is up.** She came from the fire, hopped off the bridge (76.3, 35) and fell through the empty shaft to the lower net: the basket had gone down again, which leaves a gap of 8.2. Rule: it goes home only when nobody is in it for `patience` **and he is below y 25**. While it hangs at the top the gaps are 1.1 and 4.7. If he stands still in it, it takes him down, as before.
3. **One danger on the long bridge, not three.** She lost 14 and 20 within about a second and a half at x 102-106: scavenger and weaver stood over the same spot. `town_weaver_3` (104, 44) goes. `town_scav_2` zone [103, 115.5] -> **[110, 115.5]**, so he waits on firm boards. The weaver at x 96 stays, alone: first look at her, then a foe.
4. **Who hit me?** For every foe in the game: when its blow lands, the foe that did it turns into a two-coloured picture of itself for .12 s, through the pause of the hit, and is drawn in front: **ink `0e0b12`, with an edge one dot wide and its own brightest dots (beak, skull, ribs) in bone `e8dcc0`** (نور; `Art/samer/who/look.png`). My orange melted into the town's sky. **The hero turns ink and bone in the same .12 s, only his flame keeps its colour** (round 8): two figures at once cannot be a warning. Not white: white means it was hurt. `EnemyHitbox` knows its `picture` already.

Left as it is: she overshot the boards x 121.5 twice and the high net caught her, 0 life, 3 turns. That is climbing, and the net does its work.

**After round 8: nobody falls beside the lift (this holds over point 2 after round 6 and over the board in "The lift").** Four falls, ten turns to come back, then she quit.

| Where | Now | Why |
|---|---|---|
| Top, x 80-84.5 | **rope bridge `bridge((80.2,34),(84.5,34),.1,.1)`** from the basket to the hut's deck | the gap is closed. Who runs off the upper bridge, or steps off the hut's roof to the left, lands on it |
| Right basket (x 82.4) | **only a picture**: no collider, never `Loaded`, drawn behind the bridge | it hangs at y 34 there while the lift waits below, and would take the step for a weight |
| Shaft, x 77.3-80.2 | stays open, 2.9 wide | the basket is either up (he stands on it) or below (he falls into it: one blow and he is up again) |
| Bottom, right rim | **upright (80.3, 14.5 to 18.5)**, a picture of the same net | he cannot run through the basket any more: he stops in it, his face at the knot |
| Board (84, 10) | **(76.2, 10)**, left of the shaft, 4.5 up through the end of the deck | the way back must not lead against the new upright |
| Coming home | empty for **.3 s** (was 2.5) and he is below y 25: **12 a second** (was 3) | 1.7 s from top to bottom; a fall from there takes him 1.5. So it is there when he is |
| He is above y 25 | it stays up, as before | |
| Strain, tearing threads, and the sign with the ATTACK key after E or 2 s | نور | she pressed E, then struck |

No opening from -.5 to 132 [C, `lift8_check.py`]. Not played.

**Houses (round 4).** A soft curtain or a light inside means "come in". Only houses he can enter, or where someone answers, have one. All others are boarded, like the egg house. First the wicker huts at x 62.6 (until the Baker lives there, step 4) and x 83.75.

**Map.** There is no shop in the town. `MapBaker` marks every `SceneDoor` as a shop; the square was the rope way to the Street (35, 13). Shop square only for a door into scene `Shop`; a rope way is "Way out", and only once it has been opened from below. **The door to the Swift stays secret:** no mark and no name until he has seen the place where it stands (the same `Known` test as for lamps; charts do not show it either). A dare is worth more when it is found, and it must not look like the way a lost player needs.

After it no x between -.5 and 125 is open [C, `check_ends.py`, both versions]. In step 3 the last house (94.5) and the high net (101 and 125) get upright ends too.

**Step 3, town ground (build and play without line, people, windows, foes)**

| Old | New |
|---|---|
| `safety((4,11.5),(32,11.5),3.2)`, posts | `safety((-.5,11.5),(29.2,11.5),3.2)`, post 29.2 |
| `house('house_clay',36.5,13)` | `house('house_clay',33,13)` (deck 29.5-36.5) |
| `bridge((a1,13),(b0,14.5),3.)` | `bridge((a1,13),(49.5,13),2.2)`; `post(49.5,13)`; ROPES (49.5,13) |
| - | `book['lifts'].append(dict(name='Little lift',wheel=[54.1,27.],gap=1.9,high=17.,low=13.,knot=[54.1,20.]))`; ROPES (54.1,28) |
| market (66.5, 14.5) | stays |
| great lift `high=34.` | `high=36.` (the bells come into the picture at the top) |
| `house('house_wicker',88.5,34)` = c0, c1 | `house('market',93,34)` (deck 84.5-101.5) |
| `bridge((d1,36),(c0-8.2,35),1.6,.8)` and its post | `bridge((66,36),(70.1,35.5),.5,.6)`; `bridge((72.9,35.5),(76.3,35.2),.4,.6)`; posts and ROPES at 70.1, 72.9, 76.3 |
| `bridge((c1,34),(f0,36.5),2.8)` | `bridge((101.5,34),(109.5,36.5),1.2)` |
| `safety((34,7.5),(76,7.5),3.)`, posts | `safety((32,9),(87.2,13),2.6)`, posts. Deepest feet 5.1 |
| `safety((85,9),(121,9),3.)`, posts; `step(80.5,9.)` | **delete** |
| - | `house('house_clay',91,13.5)`; `house('house_wicker',8,19.5)` |
| - | `safety((101,30.5),(125,30),2.2)`, posts; `step(122,33.5)` |
| `step(50.5,25.)` | `step(49.5,25.)` |
| `step(100.2,57.)` | **now: `step(100.2,54.)` and a new `step(108.2,52.)`** (00, "Before the next build"). Step 7 decides again |
| five old bells and their ROPES; `near_dark` (72,57), (110,34) | **delete** |
| `hang('way_rope',33.9,13.4,..)`; `ins` at `[35.,13.]` | `hang('way_rope',30.4,13.4,..)`; at `[31.5,13.]`. Under the Boy's house, off his seat |
| all nine foes in `things` (kiwi_1, 2; scav_1, 2, 3; weaver_1 to 4) | **delete**; the five new ones come in step 5 |
| money_1 (35, 33); money_2 (26.5, 38); secret (100.2, 57) | money_1 (93, 13.5); money_2 stays; new money_3 (8, 19.5); secret **(100.2, 54)**, +1 (00, "Before the next build") |

After it: bake the map, play tests 1-6.

**Step 4, people, windows, lamps, hall, light**

| Piece | Where |
|---|---|
| Boy | (34.5, 13), legs over the edge; after the Weigher (180, 61) |
| Baker | (60.2, 14.5), left of her window so that it stays visible. Table at 58.6 |
| Rope Man | (74, 14.5). His short rope: new piece, from (74.8, 14.5) down to y 10, ends in the haze over the net |
| Washer | **(58.5, 36)**, free of the fire's left wing; the deck begins at 58, so no further. Fire stays (62.6, 36) |
| The lit house, 3 higher (نور) | Its roof stops being ground: **delete `roof house_lit 62.0`**, do not raise it. From the new ridge (44.7) a jump of 7.2 reaches the second bell (60.5, 50) and perch 1, past the first part of the Bell Line; from the old one (41.7) it did not. No way uses this roof [C: `check_town.py` with the new height, 0 failures] |
| Hall, floor y 61, fire 107.2 unchanged | **counter** 110.4-113.2; **nails** on the wall 117.5-119.6, y 62.5-67, 6 x 10 (takes the place of the carved bird at 118.5); **stones** 120.4-122.8; **coats** 123.8-126.8, hooks at y 64.5 (carved bird at 124.7 goes). The hatch 113.6-117.4 stays free |
| Last hall | stool at (184.5, 61) before the window 186 |

Windows (D3). Centre: clay deck + .53, radius .87; wicker deck + .76, radius .93; market left + .70, right + .39.

| Window | Lights |
|---|---|
| Boy (33, 13.5); Washer (62, 36.8); hall (109.2, 115.4, 121.6) | from the start |
| Baker (62.5, 15.2) | 10 sparks |
| Rope Man (70.6, 14.9) | after the Weigher |
| house 8 (8, 20.3) | `birds_3` |
| torn house (36, 33.8) | after the Bell Line |
| last house (91, 14); long deck (89, 34.7) and (97.1, 34.4); pot house (113, 37) | never |

Plain lamps, new small piece `lamp` on a rope, light radius 6: **L0** (49.5, 16) before the cups; **L1** (75.5, 18) over the market's edge; **L2** (84.8, 37) start of the dark deck; **L3** (109.7, 39.5) pot house; **L4** (113, 56.5) under the hatch's left rim, seen from tray 2 on.

### The King's light
One small orange spark (about 6 dots, white core, no round disc: it must not be a second moon), same picture in both scenes. NEEDS نور.

| Scene | `ParallaxLayer` | Put at | Where it is seen [C] |
|---|---|---|---|
| Emberfall | follow (1, 1), anchor (64, 12.75) | (80.5, 17.75), behind the hearth picture, before the far sheets | at the hearth: 16.5 right, 5 up, in the open sky right of the last arch [S, tight: twigs near it] |
| Town | follow (.901, .770), anchor (79.6, 39.8), order -57 | (94.6, 46.8) | top of the lift +15 / +7; upper fire +16.8 / +7; long deck +12.9 / +7.5; pot house +11.6 / +6.9. Hidden on all lower decks. At the hall fire it stands in window 121.6, in the last hall in window 186 |

The higher he climbs, the more it comes down to his own height: in the last hall he looks straight at it.

### Step 5, foes and the wax door
Foes as in the table above; patrol points set with the zone. In `things`: weaver (71.5, 44), (122, 57); kiwi `y` is the middle of the body: (99, 35.2), (42, 33.3); pigeon (47, 40). T1 needs `step(71.5,50.5)` now (her thread hangs from it; he cannot reach it yet).

**Wax door, torn house (36, 33), deck 32.2-39.8**
- The door is the house's own round hole: centre (36, 33.8), radius .9. Red wax over it, the King's seal on it. New picture.
- He stands on the deck, in reach x 34.5-37.5, at 66 % life or less: it melts in 1 s. Saved as `town_wax`.
- **The prize (+1) lies in the hole**, seen only after melting: `Award` with its object at (36, 34.6), not with the usual +2.16, or it hangs in the roof. Check its size in the hole.
- **He never goes inside**, so nobody can be shut in. He leaves as he came over the bridge, or off the left edge: tray (26.5, 38) from the roof, tray (22.3, 27), house 8, arrival net.
- The kiwi's zone ends at x 41: the door itself is quiet.

### Step 7: The Bell Line, trays and bells: (d)

## (d) The Bell Line

He crosses under the whole branch by striking bells from above. Ten strikes, two perches, about 11 s without a mistake. **No Dash needed**, so people can try it in their first hour; each strike adds 5 % speed (Flow), so it gets faster by itself. With Dash he can skip bells and beat his time.
**Seen early:** from the top of the lift (b2, perch 1) and from the fire (b1, perch 1). **Learned:** practice bell, top (22.5, 14), over the arrival net.
**Moved since the draft:** everything 3 to 5 higher, so that T1 and the pigeon keep their places. That costs one more tray on the way in.

**Way in:** torn house roof > `step(43,42)` (gap 4.1, up 4.6) > perch 0 `step(39,47)` (gap .9, up 5). **Way out:** drop from the end onto the long dark deck.

Down strike throws him 4.3 up. Spare = reach at full run minus gap to the middle. Bells catch within ±1.3, perches ±1.9; the moment to strike lasts about 0.2 s.

| From > to | Top of target | Gap | Up | Reach | Spare |
|---|---|---|---|---|---|
| perch 0 (39, 47) > b1 | (50, 49.5) | 9.4 | +3.3 | 12.8 | 3.4 |
| b1 > b2 | (60.5, 50) | 10.5 | +0.5 | 12.0 | 1.5 |
| b2 > perch 1 | (71.5, 50.5) | 11.0 | -0.3 | 13.2 | 2.2 |
| perch 1 > b3 | (81.5, 53) | 8.4 | +3.3 | 12.8 | 4.4 |
| b3 > b4 | (92, 53.5) | 10.5 | +0.5 | 12.0 | 1.5 |
| b4 > b5, **turns back** | (83, 55.8) | 9.0 | +2.3 | 10.1 (1.0 off for turning) | 1.1 |
| b5 > b6 | (71.5, 56.3) | 11.5 | +0.5 | 13.2 | 1.7 |
| b6 > perch 2 | (58.5, 55.5) | 13.0 | -1.6 | 15.4 | 2.4 |
| perch 2 > **b6 again** | (71.5, 56.3) | 11.4 | +1.6 | 13.9 | 2.5 |
| b6 > b7, swings ±1.5 in 3.33 s | (82.5, 56) | 11.0 (9.5-12.5) | -0.3 | 12.6 | 1.6 (3.1 to 0.1) |
| b7 > b8, swings against it | (91, 55.5) | 8.5 (5.5-11.5) | -0.5 | 13.3 | 4.8 (7.8 to 1.8) |
| b8 > end | (98, 57) | 7.0 | +0.7 | 13.0 | must brake: key held 0.35-0.55 s |

- Trays: `step(43,42)`, `step(39,47)`, `step(58.5,55.5)`, `step(98,57)`. Bell with top T: `hang('bell', x, T+4.4, ..)`, trigger 1.3 x 1.2, `PogoTarget` 1.2, one note each.
- Head under the branch: tightest 0.4, from perch 2.
- A try begins with the first strike after a perch; before that a fall is only a fall. It ends when his feet are 4 under the last perch, or he stands on anything else. Back on the perch in under 0.5 s, no life lost. Feathers, time, falls, "without a fall" at the end.
- Reuse `SwiftRoad` / `SwiftPerch` / `SwiftThorn`, with own saved fields and without the one-life rule.
- Too easy: take away perch 2, then 1. Too hard: stop the swinging.
- Prize: the torn house lights up, all bells ring once. No power.

## (e) Coming back

| From | Finds | Changed |
|---|---|---|
| Street, rope to (31.5, 13) | Boy's balcony from below; about 15 s to the hall | rope hangs, Rope Man's window lit, people's second lines; Dash makes the line a race |
| Glass, over the scales | gates open, pans still tilt: gap 5.5, up 5.5, reach 11.1 | trays quickly down; house 8 lights at `birds_3` |

## (f) Tests

| # | Do | Pass |
|---|---|---|
| 1 | 10 s in the middle of every net, then fall in. **Also in today's town: proves or kills a1** | no life lost |
| 2 | New player, net to market | < 40 s, 0 damage, names the Boy |
| 3 | Great lift | up within 40 s of the market's end, never misses the basket |
| 4 | Fall on purpose at 2, 4, 7, 9, 10, 11 | back in < 5, 5, 12, 12, 5, 9 s |
| 5 | At each stop hide the game: "where next?" | 9 of 10 right |
| 6 | Right along every net and deck to its end | nobody walks into nothing |
| 7 | 60 s alone: log every foe | each inside its zone; pigeon never over y 42 |
| 8 | Stand on each perch and bell path for 30 s, foes awake | no foe within 4 |
| 9 | Hold right from fire to lift through T1 | her warning is seen whole; no damage |
| 10 | Wax door at 67 %, 66 %; then leave three ways | shut, melts, always out |
| 11 | "Point at the King's light" at hearth, upper fire, last hall. It is now a far pale tower with a small light, quieter than before | 4 of 5 each. If not: first the **light** stronger (not the tower), then one slow flare of it while the Old Bird speaks of it |
| 12 | New players at the top of the lift | 3 of 5 go to the fire before the trays. If not: gate at x 82 |
| 13 | Bell Line, good player | first finish after 15-80 falls; back in control < 0.5 s |
| 15 | Emberfall: run right from the hearth without stopping, 5 times; then a new player | 5 of 5 stand before the lip unhurt; the new player says "thorns" before he jumps, 0 life lost |
| 18 | Hold left from the first moment of the fall, 10 times; then walk right along every net to its end | 0 life lost; he stands at every end |
| 19 | Newcomer at the market's right end, brief says nothing. Then placed: a blow from every spot in the basket, facing both ways; brush it in passing; cut it in the air and fall; climb by the boards x 45.5 | goes up within 2 turns of reaching the basket, 2 of 2; every blow works; it never leaves without him; back from the net within 2 turns |
| 17 | Fall into the town 5 times, film it | never more than .3 s (18 pictures of 60) without anything but him; no jump at the change; also on the first start of the game |
| 16 | Arrive in the town with 25 life, stand 60 s on the market; then die at the first weaver | 0 life lost; wakes on the market; back at her in < 20 s |
| 14 | Walk, jump, fall below the line without striking | never put on a perch |
| 20 | Newcomer runs to the roots, brief says nothing | Wakes the bird within 2 turns of the first blow on the roots, 2 of 2. "What were you meant to do?" names the bird. Film: her head is up 1 s after the first blow although he keeps striking. Nobody gets over the roots. Does "takes 70 life" frighten him off? |

## (g) Not verified
- Nothing built or played. Turning loss, strike height and swinging are estimates on top of my rebuild.
- a1 is proven (round 1). A fall into that net from above is still untested: the fall landed on the bridge at y 13.
- The new thorns and the lip: computed from one logged run (landing 104.8) and the map file, not built. Whether the lip stops him or he slides up it is for test 15.
- T3: زيد wanted a net within 10 below. The high net is 23 below; the tray at (121.5, 40.5) right under her catches most falls [G].
- T1 from the lift: whether a warning that fires behind a runner teaches anything.
- The last tray jump brushes the hall floor with his head (reach 6.6, needs 3.4): works, feels like a bump.
- Two lifts in one scene; a kiwi run on a flat deck beside an open edge (needs زيد's zone code from step 1).
- The King's light: I checked where it stands, not whether it shows against the orange sky, nor whether far houses pass before it.
- Size of hearth, prize and people beside each other on an 8-wide deck. No new picture was drawn.
- Branch, hall and houses were checked as boxes, not dot by dot.

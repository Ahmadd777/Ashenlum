# 02 Foes, New Game to the Weigher (زيد, round 2; replaces draft_foes.md)

Marks: **[R]** read in a file, **[C]** computed, **[G]** judgement. I played nothing. Picture 40 x 22.5, body 0.65 x 1.48. `decisions.md` wins. Town places are deck + offset; **final numbers in 01_maps.md**.

## a. What is wrong now

**His blows [R]:** 2 / 3 / 5 at life >66 % / 34-66 % / <=33 %, one per .40 / .36 / .33 s ("whole / cracked / burning" below). **New rule (round 1): on ground birds only the beak hurts. The body throws him back 2 units and costs nothing.** Safe 1 s after a hit: of a fast string one blow lands, rarely two. Heal: hold 1 s, +20, every 10 s, free.

| # | Fault | Evidence |
|---|---|---|
| 1 | Scavenger and kiwi are one enemy in two coats | [R] both `hp 6, attackWindup .85, attackDuration .22, attackCooldown 1.9, damage 20, body 15`; only `speed 2.6/2.5`, `playerCheckRange 9/8`, `lungeForce 5/13` differ |
| 2 | A masher never meets the attack | [C] 6 life are gone after .80 s, the first beak is live at .91 |
| 3 | A runner neither | [R] they follow at 2.5-3.5, he runs 15 |
| 4 | Ground birds do not know where their deck ends | [R] kiwi x89 patrols 81.3-92.3 on a deck 84.5-92.5. [C] falls after about 7 s. **Wrong in play: round 1, 143 s alone, stayed 84.4-90.9, 1 of 1** |
| 5 | Three foes in 8 units on the market; weaver x48 stabs the first bridge; two weavers ask the same on one bridge | [R/C] |
| 6 | Pigeon is first met over a scavenger, beside thorns | [R] x121 / x123 |
| 7 | The bird takes 20: 80 % left, still the weakest blow | [R] |
| 8 | A body hurts 15 with no warning | [R] `BodyHit`. **Round 1: this is what hit عمر at x 37 and again at x 121, while running** [logged: 15 lost, the beak takes 20] |
| 9 | Weigher: she always falls on HIS pan; the other pan must be reached in the last .79 s while it hangs 6-9 up, and nothing says so | [R/C] `Drop` picks the side after she has left |
| 10 | After a throw he is in the air about 1.5 s, she is stuck 1.8: at most 1 blow | [C] |
| 11 | `Playtest.Boss` heals him under 40 life | [R] proves nothing about winning |
| 12 | **A new strength asset of +1 does nothing by itself.** `PlayerCombat` multiplies the LEVEL by `damagePerLevel` (2) of its own asset, whichever asset was picked up | [R]. See section g, step 5 |

## b. The foes

| Foe | Question | Warning | Blow | Opening | Damage | Life, blows whole/cracked/burning | Speed |
|---|---|---|---|---|---|---|---|
| **Scavenger** (Emberfall only) | Let it strike first? | neck straight up, beak open, **.85** | stab .28 s, **reaches 3.9 (middle to middle)**, does not turn | **only if it misses: 1.5, beak stuck in the floor, blows count THREE times** (round 3) | 20 | **15: 3/2/1 in openings, 8/5/3 beside them** | 2.6 |
| **Pigeon** | Strike UP in time? | hangs over him, wings up, **.80** | falls at 12 | while it falls | 12 | 2: 1/1/1 | follows at 9 |
| **Kiwi** | Jump, turn round? | beak up, red eye, **.75** | runs 10 through him at 16 | **.99** | 16 | 6: 3/2/2 | 2.5, run 16 |
| **Weaver** | Make her miss? | thread shivers, wings spread, **.80** | falls at 26 on the PLACE | 1.25 | 14 | 12: 6/4/3 | fixed |

**One opening each holds [C]:** scavenger 3 blows of triple worth (.25 s to step back in, then .43 apart), kiwi 2, weaver 4. So the same law three times:

| | whole | cracked | burning |
|---|---|---|---|
| Scavenger 15 | 1 opening, **3 blows** | 1, **2 blows** | 1, **one blow** |
| Kiwi 6 | 2 (2 + 1) | **1** | 1 |
| Weaver 12 | 2 (4 + 2) | **1** | 1 |

**Round 3, this holds; the table of round 2 below is history.** Measured in the game by سلمى and آدم: pressing 2.9-3.1 s, -40; stepping back 4.6-4.8 s, 0. The right answer was the slower one because three double blows give 12 and the bird has 15: he had to wait for a second warning with one blow missing.

| Changed | From | To | Why |
|---|---|---|---|
| `StuckBeak.worth` | 2 | **3** | 2 x 3 x 3 = 18: one opening is enough. Cracked 9 x 2, **burning 15: one blow** |
| `StuckBeak.stuckTime` | 1.17 | **1.5** | the third blow came at 2.36 s, the beak was free at 2.30. Now free at 2.63 |
| Beak box (`attackCollider` left and right) | 1.46 high, top 1.45 over the floor | **3.0 high, offset y +.25: top 2.95**, same lower edge | hopping beside it let the beak pass under him, 12 of 12. The head comes down from above, so the box may be there |

| Whole, from the first warning | Seconds | Life |
|---|---|---|
| only pressing (measured) | 2.9-3.1 | -40 |
| step back, answer [C] | **about 2.4** | 0 |
| one blow, step back, answer: on every warning after the first [C] | about 2.2 | 0 |
| two blows into the **first** warning | slower | -20. **Stays so:** he needs half a second to get there, and greed shall cost. The promise of 0 in test 3b is out |
| **jumping over it** in the last .8 s of the warning | as the step back | 0. **Stays so: it is a right answer too**, and the prettier one. He is above 2.95 from .11 to .95 s after the jump |

At x 42 the bird falls in three blows, behind the roots (30 life) the same bird falls in **one**. That is the hook in one picture.

**One button must not win (round 2, checklist 1 and 2).** Step 2 as first written did not answer it: he paid 20, but pressing one key was still the *fastest* way. New rule for the scavenger, one sentence: **if its beak hits him it is free again at once; if it misses, the beak sticks in the floor and every blow counts double.** [C, `fight.py`: a sum with a man as a point, not play]

| | life 100 | life 60 | life 25 |
|---|---|---|---|
| as first written (9 life): press and walk in | 2.6 s, -20 | 1.5 s, -20 | .5 s, 0 |
| **now (15 life): press and walk in** | **3.4 s, -40** | 2.2 s, -20 | 1.4 s, -20 |
| press and stand still | dies | dies | dies |
| **now: wait, one step back, answer** | 4.0 s, 0 | 2.1 s, 0 | 1.7 s, 0 |
| **now: two blows into the warning, back, answer** | **2.6 s, 0** | 1.7 s, 0 | 1.4 s, 0 |

So the good player is the fastest and pays nothing; who only presses pays 40 for each of the first two birds and has little left for the sleeping one. Less life still means a faster kill in every row: the hook stays.
With +1 (wax door) a whole blow is 3: one opening is enough.

Pigeon and weaver both come from above and stay different: she is tied to one place and is hit after the miss; it is over HIM and is hit during the fall. Window about .25 s (1.5 units of travel at 12 + .14 s of blade), or jump and cut it while it hangs (6 up, jump 7.2).
Kiwi: starts 9 away: .75 + .45 s before it reaches him; 1.5 high; a jump is above that for .85 s, it passes in .32.

## c. Every encounter in order

| # | Foe, place | Zone | First seen | He learns | Why here |
|---|---|---|---|---|---|
| E1 | Scavenger, Emberfall x42 y5 | 26-56 | from x21 (21 away), facing left, head low to the floor; notices at 14. **Its first warning comes from 9 away, later ones from 3.4 like all others** | **a step back is enough:** he strikes from about 3, steps back 1.2-2, the beak stops short, answer | alone, flat, low hall. **Runner [C]:** the warning starts 9 away, he is thrown back by the body at .6, the beak comes at .91 and reaches him: he has seen the whole warning. Who stops, sees it strike the air and has 1.17 s |
| - | Hearth x63 | | | | no foe within 13 |
| E2 | **Pigeon** x80 y13, hearth hall | 76-84 | from the hearth (17), circling in the tall light | strike up | was x121: now alone. NEEDS هالة: `Up + strike`, first time it hangs over him (she has 16 words spare) |
| E3 | Scavenger **x126** y-6 | **118-133** | from the thorn steps, walking away, then it turns | E1 with thorns 7 behind his back | its partner is back, but 9 further on: pigeon (135, 2), 00 "Before the next build" |
| E4 | Sleeping bird x147 | | | **04_hook.md holds:** leaves 30: burning | |
| E5 | **Scavenger** x171 y-6, behind the roots | 166-175 | through the cold roots already, 6-8 away, its back to him; turns when they burn | the bird that took two openings dies in **one**, two blows. No words (04) | D1. At 25 left he is burning: 2 blows; one stab leaves 5: still alive |
| - | Town: net, first deck, first bridge, market | | | people | D5: nobody |
| T1 | **Weaver**, left upper bridge, its start **+7.7** (x74), hangs at y 40 | width 2.6 | from the lift top, 3-5 away, 5 up, mending the bridge | she hits the place | The lift gives 1.1 to the left, 4.7 to the right: most go left to the lit window. NEEDS لينا: two missing planks under her, so he cannot run through in .35 s |
| T2 | **Kiwi**, right upper bridge, its start **+10.5** (x103) | bridge start to far end of the clay deck, 93-115 | from the empty dark house (18 away), picking up grain, facing him; notices at 13 | jump, turn | needs 14+ of length; the dark house deck (8) has not. That deck is empty: he looks first, then steps out |
| T3 | **Weaver** over the third tray (x122, y 57; tray y 50.5) | width 2.6 | from the tray below: 11 up, 6 across | T1 where he must land: touch, jump back, go while she hangs. .9 s to leave 3.1 units | high net below: falls cost about 3 s |
| - | Hall, rest x107 | | | | |
| M1 | **Kiwi** (torn house side **+2** of the left wing bridge, x42) + **pigeon** (bridge middle, x48, y 37), off the way, before the wax door | kiwi 34-52, pigeon 45-50 | from the fire deck, 10-16 | the only mix: the run makes him jump, the pigeon waits in the air | the choice below |

**Distances to the Bell Line (D6) [C]:** T1 body to perch (71.5, 46.5): 6.5. Pigeon at most y 38, perch 0 (41, 42) and the first flight: 5+. Her thread still crosses the flight as a picture: shorten it (`tied 12->3`, tied to the branch's hanging rope, NEEDS لينا) or move her 2 right. Code for the pigeon: it ignores whoever is higher than itself, and never rises over y 38 (`recoverCeiling`, today used only when it pulls back). Near the fire it then cannot dive: a quiet end of the bridge.
The kiwi stops 10 short of the Washer; the weaver is 11 from her and tied. Closer than هالة's 14; I think it is fine.

**The choice to fight hurt (M1):** wax door melts at <=66 %. He can rest at the fire and stand before a shut door, or go cracked: kiwi in one opening instead of two, 65 life against blows of 16 and 12. Nobody takes life from him there; being hit, or not healing, is his key. NEEDS هالة: nothing (D8).

**Gone:** town scavengers x62, 66, 112; kiwis x70, 89; weavers x48, 52, 96, 104; `ember_pigeon_1` at x121.
**Not covered:** kiwi and pigeon have no test alone before M1. Accepted unless 01_maps has a flat deck of 14+.

## d. The Weigher, first fight

**Every blow of hers costs 25** (00, "Before the next build"; was 16).

He reads which pan she wants and stands on the other. Nobody else asks that.

**Start, first time** (the words are هالة's)

| s | |
|---|---|
| 0 | he passes x138. She stands on the right pan with her BACK to him. `Next.` 1.5 s. He keeps control |
| 1.5 | she turns, puts her feet down: **his pan rises**. `Not heavy enough. You go down.` 2 s |
| 2.1 | name on the bar. Her first move is always the Fall: squat |
| 3.9 | lands. First blow of the fight |

Later tries: `Next.` with her back turned, .8 s, no second line, squat at 1.0. Dying to fighting: about 3 + 2.3 walk + 1 = under 7 s.

**The Fall:** 0 squat, her head turns to the pan she wants (**decided here; from part 2 not always his**, 05 b). **.50 she leaves and the shadow is already there**, and stays with that pan. Pans swing level. Shadow follows him on that pan, lies still for the last .62 s. **1.79 lands.**
- *Crosses:* 1.29 s from leaving to landing; 9.5 units need .68; other pan 4.6 up after .6 s, 3.8 after .8 [C]. Thrown over her (1.52 s), she is stuck **2.8**: 1.28 s left = **3 blows whole, 4 cracked, x1.5**.
- *Steps aside:* 2.8 units = .24 s of .62. Stuck **.9**: 2 blows x1.5.

**Strings.** Inside a string nothing is random, ever: same blows, same gaps, a dance. **Which string comes next, and which pan she wants, is her mind: `05_minds.md` (b).** Never the same twice running; **every third is the Fall alone.**

| Part | String | Seconds | Open |
|---|---|---|---|
| 1 | A Fall | .50 .42 .70 .17 | .9 / 2.8 |
| 100-68 % | B Sweep | .50, .24 | .9 |
| 2 | A2 Fall, sweep | 1.67, .12, .27, .24 | .9 |
| 68-34 % | B2 Sweep, sweep back | .45 .24, .08, .27 .24 | .9 |
| | C Three pecks | .38 .11, .27 .11, .27 .11; 2.4 nearer each | .9 |
| | A | 1.67 | .9 / 2.8 |
| 3 | A3 Fall, fall | 1.57, .22, .25 .42 .52 .17 | .9 / 2.8 |
| 34-0 % | B3 Three sweeps | .41 .24, twice (.08 .25 .24) | .9 |
| pans sway | C3 Pecks, fall | 1.16, .12, 1.57 | .9 / 2.8 |

Between strings .28 / .20 / .12. Between parts 1.2 s, nothing hurts.

**Each blow can be avoided [C]:** sweep 1.7 high, he is above it .07-.93 s after jumping; sweeps come every .57-.59: one full jump clears two, then .2 s to jump again. Body top 4.04: above it .19-.83 s. Pecks gain 6.5/s, he runs 15; at the rim jump over her. Fall: shadow still for .51-.62 s, needs .24. Hop: .40 + .48 s with mark.

**Her body hurts nobody (01-02):** not when she steps nearer, not in the sweep. Only the bill does, 1.7 high, and its box reaches from her middle to 5.5 before it, so nobody stands unhurt between bill and body, nor inside her. Who jumps the bill has answered right, even if he brushes her back. He passes through her; she does not carry him along.

**Shorter absence (تالا, 01-02):** she is out of the picture 13 % of the time. From leaving to landing: part 1 stays 1.29, part 2 1.22 -> **1.12**, part 3 1.16 -> **1.10**, taken from the time the shadow follows him; it still lies still for .50. Crossing takes 1.01 with a reaction of .22, but her neck shows the pan half a second earlier. Who reacts late steps aside (.24). First play decides: if crossing fails in more than half of a practised player's tries in part 2 or 3, back to the old times.
A straight jump, fully held (1.3 s), does not save him from the Fall. Meant: the Fall is answered with the feet.

### Does it last 60-100 s? The sum
Openings of .9 s: first blow .25 s after the string ends, next .40 later = **2 blows** (2 in every tier). Crossing: 3-4. Blow on her stuck back 3 / 4 / 8, otherwise 2 / 3 / 5. Misses one in four. The draft, fought whole and without crossings: part 1 gives 8 life in 5.0 s, part 2 10 in 8.5, part 3 14 in 11.3: 95 s without a miss, **about 130 with: too long.** So every opening after sweeps and pecks is now .9 (was .7-.8): 10 life in 5.2 s, 14 in 9, 16 in 11.5.

**`maxHp` 125 -> 135, since round 7: 150** (05 b2, 6). Fight in seconds (blows landed / strings) [C]; add 4 s for the start:

| Player | 2/3/5 | with +1 |
|---|---|---|
| New: whole, cracked, burning in parts 1, 2, 3; crosses one time in three | **81** (40 / 24) | **61** (31 / 18) |
| New: never crosses, cracked from part 2 on | **93** (45 / 30) | **66** (32 / 21) |
| Worst: whole to the end, never crosses | 116 (56 / 37) | 82 (39 / 26) |
| Good: crosses every time, misses nothing | 77 (50 / 19) | 57 (37 / 14) |

Parts of the first row: 33, 27, 18 s. Worst case is under 120. He falls at the sixth hit or so; with 3-4 heals at the ninth or tenth. In 24 strings that asks for 6 of 10 answered: [G] try 2-5. If a cold tester is still losing at try 6: landing 20 -> 16 before touching anything else.

**How she ends:** takes off iron after iron (.6 s each), her pan rising each time. 1 s of nothing. **`Now weigh me.`** Her pan rises above his, she goes up out of the picture. The dash lies in the pan. The four irons stay on the right pan.
**The clip:** the leap over the gap with the shadow closing, the throw, and he comes down burning on her back: 8 a blow instead of 3. One still picture.

## e. Full Weight (step 8, last)

He stands at the irons: `Hang the weights back` (hold E). Whoever passes never meets it. No gates: walking out left ends it. He has Dash (distance only; I found no safe moment in it).

**Exactly three new things:**
1. **His life is his weight** (`Scales`: 3 / 1.5 / .75 instead of 1, by his three tiers). The other pan hangs [C] 9 up when he is whole: he **cannot cross**; 4.5 cracked; 2.3 burning. And stepping aside opens nothing here. So only who is hurt can win, and healing over 66 % locks him out again. Each round she weighs him down to 60 (`Drain`, as the bird does).
2. **Part 3: the left rope tears**, one pan is left, her shadow covers ALL of it. He steps off into the deep, the net throws him, he comes up through the pan onto her back. .98 s from stepping off to pan height [C].
3. **Again in about 1 s:** a hook in `PlayerHealth` before `Die()`; the rest (`Lost`, `Anew`, `Again`) is the Swift's.

**Reused:** Fall, sweep, pecks, hop, sway, one-way pan, net, `Interactable`, `Toast` for the end: time, tries, life left. Cut from the draft: board, irons on the wall, paying life beforehand, new strings.

| Part | Strings (first warning .40, then .18; sweeps every .46) | Open |
|---|---|---|
| 1 | Fall (1.47) / three sweeps + hop on him | stuck 2.3 after a crossing = .78 left / .45 |
| 2, sway 2 | Fall, fall on the other pan: thrown by the first, he must steer in the air to the pan without shadow | same |
| 3, one pan | Full Weight: squat, up, shadow .60, fall: 1.6 s in all / pecks | stuck 1.5: down-strike + 1-2 |

Life 180, fall 24, sweep 20. [C] per 7.2 s a cracked man takes 11, a burning one 29: **118 s or 45 s**. How near to death he dares to stand decides how long it lasts. That is what gets filmed.

## f. Tests

| # | Step | Test | Pass |
|---|---|---|---|
| 1 | 1 | leave town and Emberfall alone 60 s, log every foe | nobody off its ground |
| 1b | 2 | new player runs at E1 without stopping, 5 times | 5 of 5 thrown back by the body for 0; hit by the beak only after the whole warning; afterwards he can say what hit him |
| 1c | 2 | warning begins at 3 away; he goes to 4.0, 4.5 and 6, ten times each; then stays at 3 | 0 of 10 hit at each; 10 of 10 hit if he stays |
| 2 | 2 | stand still 15 s before each foe | each warns and hits; all within 5 s |
| 3 | 2 | **one button, walking in, whole, on E1, 10 times; then once through the whole first area without healing** | loses 40 each time, needs over 3 s; the area is not won this way in 3 of 3 |
| 3b | 2 | step back at the warning, answer, 10 times | at least .4 s faster than test 3, one opening, nothing lost in 9 of 10 |
| 3c | 2 | hop beside it and strike without looking, 12 times; then jump over it on purpose in the last .8 s of the warning, 12 times | the first loses life in most fights; the second in none |
| 3d | 2 | E5 with 30 life, one blow on the stuck beak | dead, 10 of 10 |
| 4 | 2 | right answer x10: whole, cracked | 2 openings, 1 opening; no damage in 9 of 10 |
| 5 | 2 | bird at 100, 50, 30 life; E5 after it, in its opening | 60, 25, 25; dies in 3 / 2 / 2 blows, one opening |
| 6 | 5 | runner holds right | each foe's warning is in the picture; note life lost |
| 7 | 5 | weaver whole / cracked; kiwi whole / cracked | 2 / 1 openings each |
| 8 | 5 | run the Bell Line with all foes alive | no pigeon follows, nothing within 4 |
| 9 | 5 | wax door at 67 and 66 % | shut / melts |
| 10 | 6 | flight after the throw, 20 times | 1.3-1.7 s, at least 3 blows; else set `stuckTime` = flight + 1.3 |
| 11 | 6 | stand / mash | loses both |
| 12 | 6 | cold tester, no healing by the tool, with and without +1 | wins in try 2-5, 60-100 s; crosses by himself by try 3; names what hit him |
| 13 | 6 | log every string twice | same gaps to .02 s |
| 14 | 8 | whole man; script without a mistake; 20 deaths | cannot win; can win unhurt; control back in <=3 s, rope and pan whole again |

Afterwards the owner plays. Nothing replaces that.

## g. Field changes by step

**Step 1: nobody leaves his zone.**
- `BasicEnemyAI`: patrol, chase and lunge stop at the ends of `CombatZone`; patrol points outside it count as its ends.
- Until step 3, in town: kiwi x89 zone 85.5-91.5; scavenger x112 zone 103-115.5. **The three on the market and the weaver at x48.2 are deleted now** (01 c, step 1).

**Step 2: Emberfall.**

| What | Old -> new |
|---|---|
| **Scavenger, the stuck beak** | `BasicEnemyAttack`, new: `sticks` (only the scavenger), `stuckTime` ~~1.17~~ **1.5**, `afterMiss` .3, `afterHit` .6, `stuckWorth` ~~2~~ **3**. The blow ends with one question: did this beak cost him life? **Yes:** beak off, next warning may begin after .6. **No:** beak off, it stays in the floor for 1.17 (`IsAttacking` stays true: no step, no turn), then .3. These replace `attackCooldown` for it. A push by the body is not a hit |
| **Double** | `BasicEnemyAttack` is an `IArmoured`: `Soak` gives damage x **3** while stuck, else the damage. `EnemyHealth` asks it already |
| To see and hear | the floor picture of the bite stays while it is stuck, then the lift-off as drawn; a deeper knock and the bigger spark for a double blow |
| Scavenger prefab | `hp 6->`**`15`**, `knockbackStrength 6->`**`0`** (at 2 three blows carried it out of its own reach), `playerStopCheckRange 2.82->`**`3.4`**, **`lungeForce 5->1.5`**, `playerCheckRange 9->14`, `attackCooldown 1.9->2.3`, `BodyHit 15->`**`0 with push`** |
| `EnemyHitbox`, new switch `push` | on touch only `ApplyHitRecoil` (2 units in .2 s) and a dull knock. **Not** through `TakeDamage(0)`: that would make him safe for 1 s and the beak would miss. At most once in .5 s |
| `ember_kiwi_1` only | new field `firstWarnRange` 9 in `BasicEnemyAI`: used instead of `playerStopCheckRange` until its first blow is over, then never again; back after a rest or a death |

**Why 1.5 (question from آدم, 6 of 6 hit after stepping back to 4.5):** the beak's box ends 3.13 ahead, his half body is .33, the lunge carries `lungeForce` x .28 s [R]. With 5 that is 1.4: he is hit up to 4.9. With 1.5 it is .4: hit up to **3.9**, safe from 4.0 [C]. He strikes from about 3, so one step of 1.2 saves him, and he has .91 s for it. `playerStopCheckRange` must stay under 3.9, or the bird pecks the air in front of somebody who stands still. If the drawn beak still looks longer than that, the picture is shortened, not the rule.
| Scavenger x123 | to **x126**, zone 114-133 -> **118-133**, patrol 124-131 |
| Scavenger new | `ember_kiwi_4`, x171, zone 166-175 |
| Pigeon prefab | `hp 4->2`, `chaseSpeed 3.5->9`, `recoverSpeed 4->8`, `recoverDuration 2->1`, blow `20->12`, `BodyHit 15->6` |
| Pigeon x121 | to (80, 13), patrol -4..+4 |
| `HungryLamp` ember_bird | `price 20->40`, new field `leaves` 25; roots wait for one blow |

Who else uses these prefabs [R, scene files]: scavenger only Emberfall and Town (gone there in step 5; until then 15 life there too). Pigeon and kiwi also in the old scenes `Start` and `Right`, which `Town` and `Glass` replaced: they change along.

**Step 5: town.**

| What | Old -> new |
|---|---|
| Kiwi prefab | `attackWindup .85->.75`, `attackDuration .22->.6`, `lungeForce 13->16`, `attackCooldown 1.9->2.4`, blows `20->16`, `BodyHit 15->`**`0 with push`**, `playerStopCheckRange 3->9`, `playerCheckRange 8->13`, `knockbackStrength 6->2` |
| Weaver (`TownAssets.cs` and prefab) | `hp 14->12`; T3 `tied 12->.5`; T1 `tied 12->3` |
| Pigeon code | ignores who is above it; ceiling for the chase |
| `things` in town.py | as section c |
| Strength +1 | **كريم decides:** (A) `damagePerLevel 2->1` for the whole game and shop `maxLevel 3->6`; smallest change, later regions get weaker blows until the shop is used. (B) a saved field `bonusDamage`, added in `StrengthBonus`. I advise B: nothing else in the game moves |

**Step 6: Weigher** (`TownAssets.cs`, prefab, `Weigher.cs`, `Scales`).

| What | Old -> new |
|---|---|
| `maxHp` | 125 -> 135 |
| `squatTime`, `shadowTime`, later falls | .45 -> .50, .62 -> .70, x.8 -> x.9 |
| shadow follows for | .45 -> .35 of its time |
| pan chosen | after the rise -> when she leaves, then kept |
| `stuckTime` | 1.8 -> 2.8 if he was on the other pan, .9 if not |
| `drawTime`, `scoopRest`, `againTime` | .46 -> .50, .55 -> .90, .24 -> .30 |
| strings | table in d; first move always A; every third A |
| body (12) | hurts only in sweep, peck, fall |
| `Scales.topSpeed`, `pull` | 7 -> 12, 16 -> 50 |
| `Enter`, `Ending` | own, with the three lines |
| stays | landing 20, scoop 16, `scoopSpeed` 36, `hopTime` .48, `riseSpeed` 52 |

**Step 8:** the three new things in e; numbers there.

## h. Pictures needed

| Step | يزن (movement) | نور (art) |
|---|---|---|
| 2 | **Scavenger stuck: beak in the floor, two or three small tugs (2-3 pictures), 1.17 s**; until then the one floor picture holds. Scavenger: head lifts from the floor and turns round (2-3), for E1 and E5. Pigeon: struck out of the air (1-2) | nothing for foes |
| 5 | **Kiwi: fast legs, 4 pictures, and a skid at the end (2)**; without them it slides 10 units. Kiwi picking grain (2). Weaver mending: needle in and out (3) | two missing planks under T1; spilled grain; wax on the torn door: shut, melting (3), gone |
| 6 | Weigher from behind or turned away, looking over her shoulder (2); head turning to one pan before the squat (2) | her shadow in two strengths: following, lying still. Irons lying on the pan (exists: `iron.png`) |
| 8 | He falls past the pan, looking up (1-2) | torn rope, end swinging (3); shadow as wide as the pan |

Sheets looked at: Weigher, weaver, kiwi, scavenger, pigeon. Warning poses of all five are already drawn.

## i. Not verified
- No video watched, nothing played. What rests on watched.md: short frequent openings and strings are "played" there; "the place changes before the numbers" is "strip" only.
- The sum in d is arithmetic with three guesses: .25 s to react, one miss in four, which tier he is in. Healing (1 s each) is inside the misses. Tests 10 and 12 decide.
- Flight 1.52 s depends on the roof stopping him; the code's comment says "almost two".
- `lungeForce` as speed (mass 1, no damping): a sagging bridge may shorten the kiwi's run.
- Pans at the new speed may jolt him.
- The scavenger's beak starts 2.3 ahead of its middle [R]; closer than about 1.8 only its body hurts. Look at it in step 2.

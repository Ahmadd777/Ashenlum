# 05 Minds: bosses that answer him (كريم, 2027-01-02)

Ahmad, 2027-01-02: the bosses should have intelligence. Our reading: **a boss sees what he does and answers it, and he can see that she has seen it.** Each one is clever in another way, or ten clever bosses feel like one again.
Read from the code: today `RegionBoss.Next()` draws the next move by lot. Nobody in the game remembers anything he did.
State: designed from code and sums. Nothing built, nothing played. **Build the Weigher alone first, play it, then the next.** The others are built when their area is rebuilt.

## (a) Rules for all. Without them cleverness is only unfair
1. **She thinks between two strings, never inside one.** Once a warning has begun, nothing about that string changes any more.
2. **She judges what he has done, never which key he presses now.** No answer to a blow, jump or heal in the moment of it.
3. **No warning gets shorter, no blow faster, no life or damage changes.** An answer is another place or another order.
4. **He sees it coming:** first a sign that she noticed, then a sign that she will use it. Each boss has one sign, with one sound, used for nothing else. A change he cannot see is for him the same as chance.
5. **Every answer can be turned against her.** Who knows her mind shows her something false and gets a longer opening than by plain good play.
6. The first time a move comes it is plain. Only then she watches, and a sign is followed by its answer **at once**, not later (round 7).
7. After an answer she forgets. Never two answers running, and one kind of answer per boss.
8. No life-saving help, no hidden easing. If somebody fails again and again we change numbers for all.

In code, once for all: `Next()` asks `protected virtual string Choose(List<string> may)`; left alone it draws by lot, as today. What a boss remembers is cleared in `Anew()`.

## (b) The Weigher: she counts your habits. First version, built; (b2) changes it
Strings, times and openings stay as in 02 (d). One question of the fight stays: *which pan does she want?* Until now the answer was always "yours". Now it is not.

**1. What she wants is decided when she squats, and her neck says it.** Second 0 of the Fall: target pan fixed, neck stretched to it until she leaves at .50 (**she turns to the PAN, not to or from him:** standing with him on her pan and wanting the other, she looks over the gap, also when he is on that side of her), shadow on that pan from .50, lands on it at 1.79. Today `side` is set only after the rise (`Drop`, `side = scales.SideOf(...)`): move that line to the start. The shadow follows him only while he is on the target pan; is he not, it lies in the middle of it.

**2. She counts.** Only the Fall that stands alone (A), and the first fall of A3. At the landing:

| He did | It counts as |
|---|---|
| stood on the target pan at 0, on the other at the landing | `cross` |
| stayed on the target pan, was not hit | `step`, and whether to the left or right of where the shadow lay still |
| was hit | nothing, count back to 0 |

The same as last time: count +1. Another: count = 1. When she frees herself (the .30 s of `free`) she taps her belt instead: **one iron, one clang at 1; two irons, two clangs at 2.** Two clangs say: next time she has an answer.

**3. She answers** with the next counted Fall. From part 2. **Always 2 in the count, never less: two clangs, then an answer** (one rule for the whole fight, آدم). The count is kept from part to part.

| Habit | Answer | What is right now | What it gives |
|---|---|---|---|
| `cross` | **target = the pan he is NOT on.** Neck away from him | **stay.** He is thrown over her | stuck 2.8, as for a crossing |
| `step` | target = his pan as always, but the shadow is **1.5 to the side he always steps to, from its first moment**, follows him like that and lies still like that. Only if 2.0 of pan are left on the other side, else no shift | step the **other** way: 1.3 instead of 2.8 | stuck **1.4** instead of .9: 3 blows instead of 2 |

Both can be survived also by who falls for it [C, running 12.4/s]: crossed into the shadow: .62 s of still shadow, needs .24. Stepped the old way: 4.3 units, .35 s of .62.
After an answer: count 0. When he did not fall for it her irons hang silent for the first .4 s of the stuck time (`outwitted`).

**4. Between the Falls she picks by where he stands, not by lot.**

| Part | He is | String |
|---|---|---|
| 1 | | A, B in turn, A first always |
| 2, 3 | on her pan, 4.5 or nearer | C / C3 |
| | on her pan, further | B2 / B3 |
| | on the other pan | A2 / hop, then **two** sweeps, not three: her landing sinks the pan, and a full jump would come down inside the third (يزن, simulated) |

Every third string is A (A3) as before. Never the same twice running: then the next line of the table. So he can **call** the string he likes best by standing in the right place. That is meant.

**What a whole fight gives [C]:** about 24 strings; 4 counted Falls in part 1, 2-3 in part 2, 2 in part 3. Who always does the same gets about 2 answers. In A3 whoever saw through her has his opening at once, the second fall is left out. Length as in 02 (d): no opening was taken away.

**How he learns it, without a word:** clang (part 1) - two clangs (part 1) - her neck goes the other way (part 2) - he is hit or not - silence - clang again.
**The clip:** he crosses twice on purpose, hears both clangs, stays where he is with his arms down, and she throws him over her own head.

**Code for آدم** (`Weigher.cs`): fields `int habit` (0 none, 1 cross, 2 step left, 3 step right), `int seen`; `Choose` from the table; `Drop(..., int want, float shift)`; judge in `Drop` after `Hit(landing)`: on which pan, hit or not (his life before and after). Clips from تالا: `count1`, `count2` (.30, instead of `free`), `squat` with two neck directions (`squat_near`, `squat_far`), `outwitted` (.4). Until they exist: flip her with `Face()` toward the target pan and play `Clang` once or twice; that is enough to test the mind.

**Full Weight (02 e)** takes the same mind, 1 in the count from the start.

## (b2) The Weigher after round 7. THIS HOLDS where it differs from (b)
Nobody saw her mind: one answer in a whole fight, 12 s after its sign, and the sign was on her belt while every eye was on the shadow. Now: **sign, answer, reward in one place, the shadow, and right after each other.**

**What he can learn in one sentence: when the eye opens, do not do what you did just now.**

**1. When.** One look is enough: a counted Fall, two clangs, **and the very next string is the Fall that answers it.** About 4 s apart instead of 12.

| Part | Order of strings |
|---|---|
| 1 | Fall (teaches, not counted), sweep, **Fall counted, Fall answers**, sweep, counted, answers ... |
| 2, 3 | **counted, answers**, two strings by where he stands (table in b), counted, answers ... |

- What he did in the counted Fall is what she expects: cross, left or right. No second time needed. `count2` (two irons, two clangs) is always the sign; `count1` is not used any more. So two clangs never lie.
- He was hit, or was below the pans: no clang, one other string, then a counted Fall again. What she knows already is kept over a change of part.
- After an answer she forgets. Never two answers running.
- "Never the same twice running" compares with the last string that was **not** the lone Fall.
- Part 3: the counted Fall is single. The second Fall follows only if he **fell for the answer** (hit, or he did the old thing).

**2. The shadow shows it.** In an answer, counted from the moment she leaves:

| s | |
|---|---|
| 0 | The shadow lies under him as always, **but an eye is open in it.** Habit cross: the pupil looks over the gap, as her neck does. Habit step: it looks straight up at him |
| .30 | Habit step: **only now the side is chosen**, from where he stands now, and the pupil turns there. One clang. **The shadow leaves him**, .12 s, to where he always goes |
| .42 to still | it follows from there as now |
| last .62 / .50 / .50 | lies still, as now |

- Habit step: **3.2** to that side (was 1.5). **No room there, because he stands near the rim: 3.2 to the OTHER side.** From there he can only run one way, and she knows it. So every two clangs are followed by an eye, always (before: 114 of 356 answers came without one).
- Habit cross: the **middle** of the other pan (the inner end caught too few: 62 of 246 who did not look, the middle 111 of 252); once he is over that pan it is under him. Until .30 the shadow is drawn on HIS pan although she wants the other (`Mark` takes `Floor` of `side`: give it the pan).
- **So the right answer is always the same: stand still, or turn round.** Standing still is never hit, in both cases.
- Counted again [C, `mind2_check.py`, a man without a dash]: stands still: 0 hits. Falls for it and turns .25 s after the shadow left: 0 of 288 in each part. Does the old thing without looking: hit in about 45 of 100.
- A plain Fall has no eye, ever, also the Falls inside other strings.

**3. What he gets.** Fooled by standing still after a step habit: stuck **2.0** (was 1.4), 4 blows. After a cross habit he is thrown over her: 2.8 as before. The .4 s of silence stays, and the eye shuts.

**4. What is a crossing.** At the landing he is over the other pan, **or in the air and on his way to it** (off her pan, moving towards the other, more than 3 a second). Then `crossedTime` as well.

**5. The net is not a room.** It was meant to throw him up at once, but while he heals his speed is set to 0, so it never does. Now: **whoever touches the net is thrown up, and a heal he has begun is broken.** That is all. No blow from below, no trembling, no Fall because of it (a first version with these struck nobody in 80 heals: يزن). Who begins to heal high above the net may finish before he sinks into it; that is skill and stays.

**6. Life 135 -> 150.** Simulated with 160: good man, cracked 51-60 s, whole 82-95 s, a middling one who stays whole 130-175 s: too long. 150 takes 6 % off all of these. In round 7 the players took 2.5 and 3.6 life a second from her, which gives 42 to 60 s. About 4 answers a minute, so **three in a first fight**. **Damage 16 -> 25** (00, "Before the next build"): one blow, one life tier. This is the one change of a number; an answer of hers still hurts no more than any other blow.

**7. Box of the sweep:** x 0 to 5.5 before her middle (centre 2.75, width 5.5). Inside her was a safe place for hammering. The last .6 of the bill stays free, in his favour.

**Blows into her warnings** make half of her losses. Left alone for now: he pays for it with the sweep. If mashing still wins after this: outside her openings 2 / 2 / 3.

**More variety** (the expert called her "a small set of moves"): not now. First the same moves with a mind that is seen. If he says it again: one thing for the last tenth of her life, when one pan tears off and the end is fought over the net that throws.

**Pictures:** the eye is drawn (`weigher_eye.png`), it opens on the front of the pan, under his feet.

**Simulated by يزن, all rules together, 40 fights per kind, no dash:** stands still 0 of 198; falls for it and turns .25 s after the slide 0 of 207; never looks: crosses 101 of 228, left 168 of 236, right 190 of 245. Chosen earlier than .30, who stopped at the rim was hit 25 of 25. With life 150: good man 54 s cracked, 86 whole; middling 91 and 142. *Fooled* = not hit, and he did not go where the shadow went. Known and accepted: at the rim the old step fools her by luck about half the time.

## (c) The others. One mind each
| Boss | How she is clever | Sign | What she does | How he turns it against her |
|---|---|---|---|---|
| **First Gardener** (Glass) | **guards.** She learns how he protects his plant | looks at the plant, then over his head, shears snip twice | Held off twice by a man standing between her and the plant: next time she goes **over him** (`High`, landing beside the plant), then cuts with the usual .8 s warning | wait on the far side of the plant; her landing .5 + .8 s is time for the three blows that turn her |
| **Lamp Eater** (Street) | **listens.** Under water she cannot see | her light stops, grows small, turns in a circle of 3 | `Burst` goes to the **last noise** (running, landing, a blow, a dash), not to him. 1.2 s of silence: she searches. 2.0 s: `Skim`, to flush him out | make a noise, then stand still beside it. A burst 5 or more away from him counts twice for the bell |
| **Waker** (Engine) | **burnt once.** Stupid, but he never forgets what hurt | he stops, head up, eye on that hammer, one beat | The hammer that struck him last: he stops 3.4 before it, lets it fall once, then goes on. He never leaps to a place under it. Only that one, only if two or more are awake | his eye tells where he will stand for a whole beat. In `Run` he forgets it: lure him through |
| **Matriarch** (Sky) | **plans.** One blow prepares the next | she looks at the kite she takes first, then at the one she will come through | Fixed order from part 2: `Pull` on the kite **beside** his, then `Rise` under him. Always one kite in reach is left | who sees the plan is on the last kite before she rises, and she hangs beside it: first blow half a second earlier |
| **Librarian** (Book) | **remembers the last try** | she turns a page back before she begins | Kept over his death: which sentence killed him. It comes first in its part, and she is so sure that she writes `HE FALLS HERE AGAIN.` | `AGAIN` is a red word like the others and hangs there from the start: struck, it is one word less for her. Her pride costs her |
| **Other Self** (Lake) | **does what he does** | his own flame: it flares in the way of the blow to come | Counts his last 6 s: mostly blows: `CUT`; mostly dashes: `DASH`; mostly in the air: `DIVE`. Has he healed: it stands still as well and waits .6 s | lead it: dash three times, and it will dash, and after a dash it is open |
| **Wax King** (Wax) | **is afraid of his fire.** He reads the life tier | sleeve before his face, one step back | Whole hero: bold, `charge`, `sweep`. Cracked: as now. Burning: keeps 9 away, `light`, `stamp`; after two of these he must `charge` | life is the bait: heal before his eyes and he comes near; burn, and he backs into a wall |
| **Last Phoenix** (Bones) | **understands.** It is an animal in pain, not an enemy | feathers rise before it shakes | With each joint he puts out it trusts him more: warning before a shake .8, 1.1, 1.4, 1.7 s | nothing to outwit. The only mind that becomes kinder |
| **The Swift** | **aims ahead** | the line stands in the air where he *will* be | In every string the last line but one is laid through the place he reaches if he runs on. Same warning as the others. Places of `Net` stay free of it | turn round. Never by chance: always that one, so it can be learnt by heart. One life, so no surprise may kill |

Each keeps its own warning and opening times from the code. Waker, Matriarch, Gardener and Swift need only an order or a place to change; Lamp Eater needs noises (a static `Noise.At(x)` from step, landing, blow, dash); Librarian one saved word.
The villains of the old scenes (`Mire`, `CinderWorks`, `Spires`, `DimArchive`, `MirrorLake`, `Finish`) get nothing until it is settled which of those scenes stay.

## (d) Tests for سلمى (the Weigher)
Briefs say nothing of a mind.

| # | Who | How | Passes when |
|---|---|---|---|
| 1 | program | 20 fights, always crosses | first Fall never counted; after every two clangs the next string is an answer; never two running; 3 or more in a fight of 60 s |
| 2 | program | 20 fights, always steps left | shadow leaves him at .30 and lies 3.2 to the left, or no answer |
| 2b | program | 20 fights, stands still whenever the eye is open | 0 hits from answers |
| 2c | program | falls into the net and holds heal | thrown up, no life gained |
| 3 | program | falls for every answer, then reacts .25 s after the shadow lies still | 0 hits in 20: it can always be saved |
| 4 | film | neck at .15 s of the squat, as a black shape | the pan is named right, 10 of 10 pictures |
| 5 | newcomer, after the fight | "What was the eye?" then "Does she always do the same?" | says she notices / remembers / learns; not "random", not "unfair" |
| 6 | expert | told: fool her | does it within 3 tries, and gains by it: more blows per Fall than by crossing honestly |
| 7 | all | length | as 02 (d): 60-120 s |
| 8 | streamer | which 15 s would he cut? | one of them is an answer, won or lost |

5 fails with "random": louder clang and longer neck, not more answers. 5 fails with "unfair": 3 in the count. If in test 1 a rigid player gets fewer than 2 answers a fight: part 3 needs 1, with a double tap.

**First results (يزن and تالا, 01-02, a simulator, not the game):** 1 to 3 pass, 20 fights each. Falling for it and reacting within .25 s: hit 0 of 117. Always stepping left and never reacting: hit 49 of 64. The tap is long enough for the ear at .30 s, not for the eye alone: the irons swing on for .77 s over her next clip. **The shadow follows him with 40 a second** (not 16 as in the film: a dash would leave it behind); counted again with 40: 0 of 120 and 49 of 64. The simulated man never dashes: سلمى, try it. If a newcomer misses it in test 5, first make the tap **.40**, then the clang louder.

## (e) Not verified
All of it in play. Whether .30 s is enough for a tap that is understood; whether a newcomer survives long enough to meet an answer at all (he falls at about the sixth hit). Comparisons with other games were not made here.

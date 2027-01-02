# 03 Story and teaching: New Game to the town's end (هالة, second round, 2027-01-01)

Replaces `draft_story.md`. Obeys `decisions.md` (D1-D13). Marks: **[read]** in the project's files, **[guess]** my judgement, **[own]** from memory.
I played nothing and watched no video. Words in `this` are on-screen text, exact. Key caps: keyboard (gamepad).

## (a) The story the game tells today
**What a player can reach by walking** [read]

| Where | What it says | File |
|---|---|---|
| New Game | Nothing. Straight into Emberfall, no film, no words | `MainMenu.cs`, `GameManager.cs` |
| Emberfall | Key lessons and prompts. Not one story word | `Lessons.cs` |
| Town | Name card: `Nobody here has touched the ground in years`. No person | `RegionCard.cs` |
| Anywhere, about 108 s above 66% life | `The King grows wary of you`: the first mention of a King, by nobody, unexplained | `KingWatch.cs` |
| Shop, Engine | Dealer: "Looking for something?" Smith: blades for a king, put "in the hands of children" | `Shop.asset`, `Smith.asset` |
| Book | Writes his deeds, the Librarian crosses out HE and writes NOBODY | `Chronicle.cs`, `Librarian.cs` |
| Finish | A stock villain: "I only ever wished for a perfect world." Credits | `King/*.asset` |

**Built, but I found no door to it** [read]: scene `Wax`, the small frightened King with both endings (`WaxKing.cs`, `LastWords.cs`).
- Keep: `YOU TOOK THE LAST FLAME. / IT IS WARM HERE. / NOBODY ELSE IS WARM. / SIT DOWN. IT IS YOURS NOW. FOREVER.`
- Give: `YOU GAVE EVERYTHING. / THE NIGHT CAME. / IT WAS ONLY ONE NIGHT. / THEN IT WAS MORNING.`

**D10 chooses this King.** So: one King took the one fire, out of fear. Since then no night and no morning, only this evening. The villain's three texts in `Finish` must go before release, and `Wax` needs its door.
**A new player today** [guess]: "A bird with a burning head. There is a king. I go right."

## (b) The first 12 minutes
Times are guesses. Top speed is 13.8 units a second [read], so the stops decide.

| Time | Place | He sees | He learns | Words, key (pad) | Begins -> ends |
|---|---|---|---|---|---|
| 0:00 | black | Words, one by one | Who, what was taken | (d) | New Game -> last line or skip |
| 0:16 | (1, 30) -> ground | A flame falls into a dead bird. It stands up | "That is me" | none | he stands -> control |
| 0:20 | x 1 | Flat ground | Walk | `A` `D` `Walk` (LS) | as now -> x 6 |
| 0:25 | x 14-19 | A step | Jump, hold | `Space` `Jump - hold it to go higher` (A) | as now -> on the step |
| 0:35 | x 42 | Scavenger, **15 life: two of its openings** | Strike, wait for the beak | `LMB` `Strike` (X) | **now at (40, 9.5), over the bird, not at (34, 11) behind him** -> 3 swings or past it |
| 0:50 | there | White sparks fly to him, the counter shows | The beaten leave sparks | none | |
| 0:55 | where he is hurt | **The icon under the bar appears for the first time**: from his chest to its place, blinking with the line | Heal, and what that icon is | `F` `Hold to heal` (LB) | below 80%, nobody near -> held 0.6 s |
| 1:20 | hearth x 63 | Cold bowl, the **Old Bird** grey with frost | Fire = rest | `E - Light the fire` (RB) | in reach -> pressed. Free |
| 1:25 | same picture | The frost runs off her. **She lifts her head to one orange light, far, high right** (D4) | **The goal** | `The King took our fire.` / `Bring it back, or your daughter freezes.` | fire catches, or he passes x 70 without it -> 2 presses. Raises `told_goal` |
| 1:45 | x 80 | Pigeon hangs over his head, wings up | Strike up | `W` + `LMB` `Strike up` (LS up + X) | **only while it hangs over him (0.8 s), time does not stop; comes back each time it hangs** -> it dies, or 3 upward blows. Gone for good at x 86 |
| 2:00 | x 87-133 | Thorns, then a scavenger with the thorns behind him | Practice | none | |
| 2:40 | x 140-175 | Sleeping bird, roots, E5 | **Less life, harder blows** | (c) | |
| 3:40 | x 173-182 | Washing, a bell, a tray, warm light from below | Down is the way, people are there | `The hanging town lies below. Jump in.` | **only after `hook_seen`** (E5 dead, or he is past x 175); never while the roots are shut or E5 lives -> he falls |
| 3:55 | arrival net | Card. A lit window, **the Boy in front of it** | Someone lives here | `The Hanging Town` / `Nobody here has touched the ground in years` | as now |
| 4:00 | bell (22.5, 14) over the net | A bell in reach | Bells answer from above | see "The bell" below | |
| 4:10 | (34.5, 13) | The **Boy**, stones on his legs | Weight decides who stays | 2 boxes | E -> 2 presses |
| 4:25 | little lift x 54 | **One cup sinks under him, the other rises: what the Boy said about weight** | Weight | none | |
| 4:40 | market left (62.5, 14.5) | The **Baker** sets out a loaf for nobody | How many are gone. What sparks are for | 2 boxes, then `E - Light her lamp (10 sparks)` (RB) | talk -> lamp burns |
| 5:05 | market edge (74, 14.5) | The **Rope Man** | How they left. The way up | 2 boxes. **Next: he stands in the basket, cuts the knot, shoots up** | talk -> knot cut |
| 5:30 | (62, 36) | The **Washer**, lit window, fire | Who chose | 2 boxes, `E - Rest` (RB), free | optional |
| 6:00-8:30 | upper bridges, trays | Foes of زيد; the hall windows lit; the orange light, nearer | No word. Play | none | |
| 8:30 | hall x 103-128 | 60 nails, 4 without rings | What she did | none | |
| 9:00-11:00 | scales | The Weigher | (f) | 10 words | |
| 11:00 | the pan | The dash | Dash | card `Dash` / `Cross the gap.`, then at the gap `Shift` `Dash` (B) | taken -> first dash |
| 11:30 | last hall x 175 | The Boy, no stones, at the window; the light | **Where next** | his 2 boxes | E -> 2 presses |

**The bell.** The key for striking down is taught nowhere, and the Bell Line is made of it, so a word is needed. But it must not fight with the first sight of the Boy.
- On the net: **nothing**, until he strikes the bell from the side. It rings and swings; then `S` + `LMB` `Jump, strike down` (LS down + X), until he has bounced once or left the net. Raises `bell_learned` (new).
- Who never touched it gets the same words once at perch 0 (41, 42), where he needs them.

**Names and small words:** the coins are **sparks** everywhere (talisman texts still say "lumens"). No line at the first death (the daughter took its words). The word "light" means fire only, never "not heavy".
No word about the wax door (D8).

**Windows** (D3): Boy's, Washer's and the three in the hall burn from the start. Baker's: 10 sparks. Rope Man's (market right): after the Weigher. Torn house: after the Bell Line. House 8: `birds_3`. All others stay dark for good: sixty became four.

## (c) The sleeping bird, second by second (x 140-175)
**`04_hook.md` holds for the price (leaves 30, so he burns), for what changes on him, and for the words below, which are out.** As first written: it takes **40, and never leaves him under 25**. From full life: 60%, blow 3 instead of 2, the flame on his head 0.36 -> 0.58. At 25 or less it takes nothing.

| Second | What happens |
|---|---|
| before | He may run past her and meet the roots (x 154, close beside her since round 3). **See "Cold roots" below.** Behind them he sees E5 |
| 0 | `E - Wake the bird (you keep 30 life)` (RB; round 4, 04 e). That piece of the bar which goes blinks, as now. At 25 or less: `E - Wake the bird` |
| 0.0-0.6 | He kneels, his chest opens, sparks cross to the bird. The piece of the bar flies to the bird too |
| 0.6-1.4 | Colour runs through its feathers from wing to neck. One slow breath |
| 1.4-2.2 | It lifts its neck and looks at him. Silence |
| 2.2-3.0 | **His flame jumps to its bigger size, his blade turns orange.** His burning pictures for one second. He can move again from 2.2 |
| 3.0-4.0 | 20 sparks jump out, as now |
| next | The roots glow. **One blow burns them.** They no longer vanish by themselves |
| next | E5, x 171, zone 166-175, 15 life: turns round. **Three blows, one opening.** At x 42 it took two openings |
| 1 s after its death | `Less life. Harder blows.` for 4 s. Raises `hook_seen` |

**Cold roots (round 3, this holds).** Round 2's answer was never seen, and the reason is in the code: every blow starts the answer again (`SleepingBird.OnStruck`), the spark alone takes .4 s, and he strikes every .43 s. So her glow was cut off each time. It was also orange light on a pale sky, and she stood half out of the picture.

| Second after the blow | What |
|---|---|
| 0 | Dull wood, grey dust. **No hit spark, no hit sound, no pause, no shake:** those say "you are hurting it" |
| 0-.2 | the root that lies on the floor from the gate to under her breast (x 153 to 149, always to be seen) goes hot, from the gate to her. Opaque colour, not added light |
| .2-1.0 | `stir`: her eye opens, warm; colour runs over the near feathers; her head comes up out of the sleep and **looks at him**. One breath, heard |
| after | `listen`, a loop: she stays like this, breathing, eye open, until he wakes her. **Not back to stone** |

- While `stir` runs, further blows give only dust and the dull sound. In `listen` a blow starts `stir` again, never cut off.
- Not kept in the save. No new word: `Wake the bird` is over her anyway.

- **No lock:** once the bird is awake any blow burns the roots, healed or not.
- `Hold to heal` is silent from x 140 until `hook_seen`; the key still works. Leaving x 175 raises `hook_seen` too, without the words.
- What the 40 bought: harder blows, a burning way, sparks for a window two minutes later.

## (d) The opening
Five lines on black before the fall, in the way `LastWords.cs` already writes. A key skips one line, held it skips all. About 17 s.

1. `THE KING TOOK THE FIRE.`
2. `THE COLD CAME. YOU FROZE TO DEATH.`
3. `YOU HELD YOUR DAUGHTER. SHE LIVES.`
4. `ONE SPARK FELL INTO YOU.`
5. `GET UP.`

During the fall only the flame is shown; his body already lies at x 1. Flame in, one second of nothing, he stands. (Today he falls in whole, which contradicts line 4.) If this is late, the five lines go in alone.
A cutscene of five stills in our own pixels can later lie behind the same words.

**Decided by the owner, 2027-01-01: he climbs for his daughter.** Line 3 and the Old Bird's second box carry it. Nobody else names her before the Weigher is beaten; where she is and how it ends is not written yet.

## (e) The people
**What happened** (D11): no fire, no bread. The town asked the bread-weigher to choose who could stay. Who was not heavy enough went down a rope into the fog. Sixty became four. She never stopped.
**Each tells one step:** Boy: she weighs us. Baker: we were sixty. Rope Man: I let them down. Washer: we asked her to. Nobody needs the one before to be understood.
**Open question at the end:** are they alive down there? The street and the lake already hold lit windows [read].

| Who, where | Wants | Window |
|---|---|---|
| **Old Bird**, Emberfall hearth x 66, y 5 | The fire back | none |
| **Boy**, first house (34.5, 13); after the Weigher x 175 | To be heavy enough | his house, lit from the start |
| **Baker**, market left (62.5, 14.5) | That someone sees she is home | market left, 10 sparks |
| **Rope Man**, market edge (74, 14.5), own short rope | His brother | market right, after the Weigher |
| **Washer**, upper fire (62, 36) | To have said no | the lit house |

**Lines.** One row = one `Conversation` asset. `|` = next box.

| Asset | speakerName | voice | sentences | State, flag |
|---|---|---|---|---|
| OldBird_1 | Old Bird | VoiceOld | The King took our fire. \| Bring it back, or your daughter freezes. | first. Raises `told_goal` (new) |
| OldBird_2 | Old Bird | VoiceOld | I am warm now. Go. The town is below. | `told_goal` |
| OldBird_3 | Old Bird | VoiceOld | More birds pass here now. They fly up. | `birds_3` (new) |
| **Shop** (the trader in the old shop, scene `Shop`; not on the road to the town, so outside the 200 words) | **Trader** | VoiceDealer | You still burn. Then we can trade. \| The dead left these. I carry them. \| I take sparks. They keep me warm. | first. Raises `met_trader` (new) |
| Shop_2 | Trader | VoiceDealer | You again. Show me your sparks. | `met_trader` |
| Shop_burning | Trader | VoiceDealer | So little left of you. And so bright. | `met_trader`, 33 % life or less |
| Boy_1 | Boy | VoiceBird | The Weigher puts us all on her scale. \| Not heavy enough? You must leave. I carry stones. | first |
| Boy_2 | Boy | VoiceBird | You won. I put my stones down. \| See that light? The King keeps it there. | boss `Weigher`, x 175 |
| Boy_3 | Boy | VoiceBird | I jumped from the window. I did not fall. | `birds_3`, x 175, blue coat |
| Baker_1 | Baker | VoiceSoft | We were sixty. Now we are four. I still bake. \| It is dark here. Give my lamp ten sparks. | first |
| Baker_lamp | Baker | VoiceSoft | Now they can see that someone is home. | once, when it burns. `town_lamp_baker` (new) |
| Baker_2 | Baker | VoiceSoft | Nobody weighs my bread now. \| Sit. It is made of ash, but it is warm. | boss `Weigher` |
| Baker_3 | Baker | VoiceSoft | Real flour came up the rope today. \| I burned the first bread. Then I cried. | `birds_3` and `town_rope` |
| RopeMan_1 | Rope Man | VoiceSmith | My brother was not heavy enough. I let him down. \| You go up. Stand in the basket. Cut the knot. | first |
| RopeMan_2 | Rope Man | VoiceSmith | So nobody else has to go down. \| Then I can call him up. | boss `Weigher` |
| RopeMan_3 | Rope Man | VoiceSmith | The rope moved today. Somebody pulled back. | `birds_3` |
| Washer_1 | Washer | VoiceSoft | We had no bread. We asked her to choose. \| She chose my son. I said nothing. | first |
| Washer_2 | Washer | VoiceSoft | Nobody has to leave now. \| I still wash his coat. | boss `Weigher` |
| Washer_3 | Washer | VoiceSoft | The boy wears the coat now. It fits. | `birds_3` |

- `birds_3` = three sleeping birds woken. The game has one today, so `FirstGardener` beaten stands in for it.
- Fewer than 10 sparks: `E - Light her lamp (needs 10 sparks)`, nothing is taken.
- **After the fight, a cut of 3 s to the market:** the Rope Man's window lights and he lifts his head. Most players will not walk back [guess].

## (f) The Weigher, the hall, the two hard things
**Why she fights:** the town once begged her to choose, and nobody ever told her to stop.

| Moment | Words | Trigger in زيد's timeline | Until |
|---|---|---|---|
| She calls him | `Next.` | `RegionEncounter.Begin` (x 141), second 0 of her own `Enter()`, she sits on the right pan facing him. First try only | 1.2 s |
| He is weighed | `Not heavy enough. You must leave.` | In `Enter()`, first try only: his pan, risen under him, stands still; she bends and looks over the gap. Her name on the bar comes after it, at 3.0 s | she leaves the floor in the first Drop: about 2 s to read |
| She weighs herself | `Now weigh me.` | `Ending()`: the clang of the last iron (`left == 0`) | 1.6 s, while her pan goes up past his |

If he never steps onto the left pan in the first 3 s, moment 2 waits until his pan first rises. Over her head in the world, no box, he keeps control. Later tries (1.0 s): no words.

**The hall, left to right, no words:** a bread counter worn hollow, with a small scale; a wall of 60 nails with small leg rings on 56, low nails hold smaller rings; a heap of stones and strings (others tried the Boy's idea); folded coats by size, one hook empty. Last hall: bare, one stool at the window, turned to the light.

**The hard fight: `FULL WEIGHT`.** That is its name on the bar and on the board. Its one prompt, at the four irons on the right pan: `Hold E - Hang her weights back. Fight again.` (RB). Feeding the scales: only the cap `E` and the blinking piece of the bar, no words. Board: `FULL WEIGHT` / tries / time / life left.

**The Bell Line at its end: a sign, no power.** All its bells ring once from first to last, the torn house lights up gold. Two seconds of nothing. Then **one bell answers from far down in the fog.** No words. Somebody is down there and heard it; the street below really is full of bells [read]. The board shows time, falls, best; without a fall `NOT ONE FALL`.

**Close to others** [own]: Dark Souls (a tired one by a fire gives the goal): she says two lines, never mocks, the word "bonfire" is never used. Hollow Knight (an emptied town that fills): ours hangs, is orange, and shares a guilt. Ori (stolen light, big bird): the daughter brings us a little closer: keep her out of every picture with the big bird. Ours, as far as I know: stones to be heavy enough, a boss who weighs herself last, sparks that light windows, giving life to hit harder.

## (g) Word budget
Counted from the words above; key caps, life bar and map label not counted. **Ceiling 200.**

| Part | Words |
|---|---|
| Opening | 25 |
| Lessons in Emberfall, with the word at the hole | 20 |
| The bell | 3 |
| Prompts (fire 3, bird 6, lamp 5, rest 1) | 15 |
| `Less life. Harder blows.` | 4 |
| Town card | 11 |
| Old Bird | 12 |
| Boy 17, Baker 19 + 8, Rope Man 20, Washer 16 | 80 |
| Weigher | 10 |
| Dash card and key | 5 |
| Boy in the last hall | 15 |
| **Everything, first visit** | **200** |
| The least (no talk in the market or at the fire, no lamp, no bell, no rest) | 111 |

The daughter adds 6 (both lines were shortened for it), so the first-death line is gone and the word at the bell stays. **Round 4: one word more in the price (197 with the four words of the hook gone).** **Round 8:** `Jump in.` instead of `The hanging town lies below. Jump in.` (-5); `(your sword cools)` at heal and at rest (+6): **198**. **The budget is full:** a new word needs an old one to go, also the hard fight prompt (6).

## (h) What needs new code, by the steps of D13
"None" = words or values in parts that exist.

| Step | Line or thing | New code |
|---|---|---|
| 1 | `E - ...` prompts show RB with a pad | `InteractPrompt`: the switch `Lessons` has |
| 1 | King lines silent until the Weigher is beaten | `KingWatch`: one test of `defeatedBosses` |
| 1 | `E - Rest` free in the town | none for the price (0); the builder must set it |
| 2 | Opening, five lines | small: a screen like `LastWords` before the first control |
| 2 | Only the flame falls | small component |
| 2 | Walk, Jump, Strike, hole words | none |
| 2 | `Strike up` | `Lessons`: a lesson bound to a hanging pigeon; needs the pad label for `W` |
| 2 | Icon under the bar first appears with `Hold to heal` | small, `AbilityCooldownUI` |
| 2 | `E - Light the fire` | `CheckPoint.PromptVerb`: a free cold fire says `Rest` today |
| 2 | OldBird_1 | starts **when the fire has caught**, or when he goes past x 70 without lighting it. Before that she only lifts her head and looks at the hearth (round 4: she spoke first, and the fire was never lit). Raises `told_goal` |
| 2 | OldBird_2 | none: `Dialogue` with `giftId` = `told_goal` and no gift |
| 2 | **Why he climbs, for who pressed through her words (round 5)** | small line on the map under the name of the place, from `told_goal` on: `Your daughter is freezing. Bring back the fire.` Whoever is lost opens the map. Not counted in the 200, as the map's other labels. `MapUI`, under `title` |
| 2 | Old Bird's two boxes | the first press only finishes the line, the next one turns; a press in the first .4 s of a box counts for nothing |
| 2 | `Wake the bird (you keep 30 life)` | `HungryLamp.PromptVerb`: life less `Cost`; holds for every lamp that takes life |
| 2 | Roots burn by a blow; `Less life. Harder blows.` | small, both |
| 3 | `Jump, strike down` | `Lessons`: begins with a struck bell |
| 4 | Boy_1, Baker_1, RopeMan_1, Washer_1 | none: `Dialogue`. The place list needs the kind "person" |
| 4 | Baker_2, RopeMan_2, Washer_2 | none: `afterBossId` = `Weigher` |
| 4 | RopeMan_3, Washer_3 | none: `giftId` = `birds_3`, no gift |
| 4 | Boy_2, Boy_3 | two Boys, one hidden after and one before the boss: small switch (`OnlyAfter` does one half) |
| 4 | OldBird_3, Baker_3 | `Dialogue`: a fourth state; a second flag |
| 4 | Lamp for sparks, Baker_lamp, windows, `birds_3` counter, 3 s cut | new, small each |
| 5 | none | none |
| 6 | Her three moments | a line over a head in the world; calls in her `Enter()` and `Ending()` |
| 6 | Dash card | none (text of the asset) |
| 6 | `Shift` `Dash` | `Lessons` in the town; new cap `Shift` |
| 7 | Bells in turn, answer from below, board | end of the line; the board is that of `SwiftPerch` |
| 8 | Prompt, name, board | with the fight; holding E is new |

## (i) For نور and يزن
**نور: each in one line**
- **Old Bird:** thin grey heron, folded small, frost down one side, sacking round the shoulders, claws in cold ash. Three pictures: frozen, head up, warm.
- **Boy:** half-grown sparrow, five stones on strings round legs bent by them. Second picture without stones, standing tall. Third in the blue coat.
- **Baker:** broad dove, white with ash to the elbows, a small hand scale hanging at her belt.
- **Rope Man:** long dark cormorant, both hands closed round a rope that goes over the edge, palms rubbed white.
- **Washer:** narrow wagtail, wet sleeves, one small blue coat in her hands; she never turns her face to him.
- **Hall:** bread counter worn hollow; small scale; 60 nails, 56 leg rings in three sizes; heap of stones and strings; coats on hooks, one hook empty; stool. Board and iron hooks for later. Nothing may cover the three windows, the hatch (113.6-117.4) or the fire (107).
- **The light** (D4), one picture: a small steady point, orange, with a thin line of tower under it, so that it is not a second moon.
- All adults are worn by work, not by monsters. No big eyes, no smile.

**يزن: the one habit each repeats** (stops when he is near, goes on when he leaves)
- Old Bird: turns the cold ash over with one claw, as if fire were under it. After the fire: holds both hands to it.
- Boy: ties a stone tighter, tries one small hop, does not leave the ground. After: hops, and stays up a moment too long.
- Baker: sets the loaf out, looks left, looks right, takes it back.
- Rope Man: pulls the rope a hand's width, waits, lets it go back.
- Washer: wrings the coat, holds it up, sees that it is clean, puts it back in the water.

**يزن: sounds of the bird scene**

| Second | Sound |
|---|---|
| blow on cold roots | dull wood, no ring |
| 0.0-0.6 | music steps back; a breath out, small crackle crossing from him to the bird |
| 0.6-1.4 | feathers like dry leaves, then one very deep breath in |
| 1.4-2.2 | nothing but wind |
| 2.2 | his flame catches: one low, soft thump, warmer than any blow |
| 3.0-4.0 | sparks: light glass, 20 quick, rising |
| roots burn | dry, fast, over in a second |
| his three blows | the same stroke as before with a lower body under it; this stays as long as he is cracked |
| the words | one note of the tune of the fire, no more |

## (j) Tests
A person who knows nothing, no help; 5 people, pass = 4 of 5. **P** = a program can measure it.

| # | When | Question or measure | Pass |
|---|---|---|---|
| 1 | After the opening | "Who are you? What happened?" | Dead or frozen; fire taken |
| 2 | Leaving the hearth | "What are you trying to do? Point at it." | Fire back, points at the light |
| 3 P | Pigeon, x 80 | It dies by an upward blow | within its first 3 dives |
| 4 P | Scavenger x 42 whole, E5 cracked | Blows | 5 and 3 |
| 5 | At the hole | "What did waking the bird do for you? When do you hit hardest?" | Harder blows; with less life |
| 6 P | Bird at 100, 50, 30, 20 life | Life after it; roots burn | 60, 25, 25, 20; always, also after healing |
| 7 | After the Boy, before the lift | "Why the stones?" | To be heavy, or he must go |
| 8 | After the little lift | "What did the cups do?" | Weight |
| 9 | After the market | "Who have you met? What does one of them want? What are the sparks for?" | One person and wish; lamps |
| 10 P | Market edge to the knot cut | Seconds | under 40 |
| 11 | Small picture under the bar | "What is it?" | Heal |
| 12 | After the Weigher | "Was she evil? Why did she do it?" | Not "just evil"; the hunger or the town |
| 13 | End of the town | "Who are you, what was taken, where next?" | All three |
| 14 P | New Game to `told_goal` | Time, also without lighting the fire | under 3:00 |
| 15 P | No King line before the Weigher | 10 minutes at full life | none |
| 16 | End of the Bell Line | "What was that last sound?" | A bell from below, or somebody |
| 17 | Any line, first-year reader | Says it in his own language | none misread; watch weigh, scale, spark, knot, ash |

If 5 fails, add no words: make the change on his body bigger.

## (k) Not verified
- Nothing was played. Times are guesses; damage and life come from files and D1.
- Whether ten words fit on one line of the talk box; whether 0.8 s is enough to read `Strike up` the first time (it comes back with each dive).
- Moment 2 of the Weigher has about 2 s for six words, taken from زيد's plan, not from a running fight.
- At the end her irons fall where she stands. They must lie on the right pan for the hard fight, so زيد must decide what happens when she ends on the left.
- The answer from the fog can be heard only if the music is quiet then.
- The door to `Wax` was searched by text only. Comparisons with other games are from memory.

# Design, New Game to the end of the town (كريم, 2027-01-01)

Read this page, then only the part you build. Where the files differ, **this page wins**, then `01_maps.md` for places, `02_foes.md` for numbers, `03_story.md` for words.
Made by لينا (maps), زيد (foes, first boss), هالة (story, teaching). State: **designed and computed, not built, not played.** Every time and size is a first try until سلمى's testers have been through it.

## What should be different for the player
1. By minute 3 a person has told him what to do and why, and he has seen the light he is going to.
2. He learns "less life, harder blows" by doing it: the bird that took two openings falls in one. Nobody tells him (`04_hook.md`).
3. The town has people below, danger above. No foe before the lift.
4. Each foe asks something else: wait / strike up / jump and turn / make her miss.
5. The first boss: read which pan she wants, leap to the other, come down on her back.
6. Two things for those who want to show off, both optional: The Bell Line (route) and Full Weight (the boss again, harder).

## Before the next build for Ahmad (01-02, after his play)
His photos and the log show the December build. **Story, hook and teaching are not redesigned on that play**; his points are سلمى's checklist (`Docs/Studio/round9_user_checklist.md`). Three things are open in today's version too, and are decided here. Computed, not played.

1. **The shard (town_secret): reachable, and the way shows itself.** Today it cannot be reached: from the board (115.5, 55.5) his head meets the hall floor (57.8) after .8, he flies under 5 of the 12.2 units he needs.
   - `step(100.2, 57.)` becomes **`step(100.2, 54.)`**, prize at **(100.2, 54)**. New board **`step(108.2, 52.)`**.
   - From 115.5 down left to 108.2: gap 4.2, he can 6.2. On to 100.2: 4.9, he can 7.0. Back to 108.2: 4.9, can 7.1. Back up to 115.5: 4.2, can 5.3 (the tightest). Counted with run 13.8, jump 7.2, head room under the floor. Count again with the new movement.
   - Falling costs time only: the high net is below (x 94-125).
   - Gives **+1 a blow, not +2**: `bonusDamage` (way B, row "Strength +1"). `StrengthUpgrade` gives 2, which doubles a whole man's blow right before the Weigher.
   - **If either half is not ready for the build, the shard is out.** Never again in sight and out of reach.
2. **Her blows cost 25, all of them (were 16).** Whole, cracked, burning, dead: each of her blows moves him one step nearer to the fire, so this fight shows the hook to everybody. Four unhealed blows kill; a heal gives 20, less than a blow takes. Warnings, times and her life (150) stay. Goes in **with** the second mind (05 b2), not before.
   - Wanted: a cold player needs 2 to 5 tries, the expert wins without healing. All win at once: her life 165. Nobody in 5 tries: 20.
   - From death to the first blow of the next try: under 7 s. To be measured; it matters more at 25 than before.
3. **One real fight before the sleeping bird.** Every foe of Emberfall stands alone today, so he never has to choose. The scavenger at x 126 gets a pigeon: **(135, 2), patrol 131-137, zone 118-139**, notices at 9. Running past the scavenger wakes both; who steps back and kills it first has the pigeon alone. Thorns 7 behind him as before. Who hit him is shown by ink and bone.
   - Wanted: some cold players die here once and say what killed them. Nobody hurt: foes' blows 20 to 25 as the next step, not more foes.
   - Nobody gets past in 3 tries: pigeon out again.

**Questions for سلمى, without naming the thing:** "Was there a moment you were afraid to lose?" and "What did you see and could not get?"

## Order of building. One step, then play it, then the next

| Step | What | Where it is written |
|---|---|---|
| 1 | **Faults, whatever the design.** Net 34-76 hangs in "The deep" (proven); **no foe on the market, and a return point there** (round 1); nobody leaves his zone; **the new lift (01 c, round 5)**; bridge end gets a post; town fire free; King lines and Hunter silent until the Weigher is beaten; pad label in `InteractPrompt` | 01 c step 1, 02 g step 1, 03 h step 1 |
| 2 | **Emberfall:** five opening lines, Old Bird, the light, pigeon alone, **first bird warns from 9 away, thorns made new, E3 to x 126**, bird takes 40, **scavenger's beak sticks when it misses**, scavenger behind the roots, rim before the shaft | 01 b, 02 g step 2, 03 b-d |
| 3 | **Town ground.** `town_step3.txt` replaces the block "WHERE EVERYTHING HANGS" in `town.py`; it has run through the real painter and gives the lower picture of `town_before_after.png` | 01 c step 3 |
| 4 | People, windows, lamps, hall | 01 c step 4, 03 e, h |
| 5 | Foes of the town, wax door | 01 c, 02 g step 5 |
| 6 | The Weigher, **with her mind** | 02 d, g step 6, 03 f, `05_minds.md` b |
| 7 | The Bell Line | 01 d |
| 8 | Full Weight | 02 e |
| 2b | **The hook is felt, not told.** Blow, picture, sound per life tier; the bird leaves 30. After bundle A has been replayed; its own order of four parts | `04_hook.md` |

**Steps 1 and 2 first, then stop and let it be played.** Steps 7 and 8 wait until 1 to 6 have passed.

## Settled where the files still differ
| Thing | Holds |
|---|---|
| Life tiers, price of the sleeping bird, the words `Less life. Harder blows.` | **`04_hook.md`**: the bird leaves him 30 (always burning), the words leave the road |
| Foe places in the town | 01: weaver (71.5, 44) `tied 5.25`, `width 5`; kiwi (99, 34) zone 86-100.5; weaver (122, 57) `tied .8`; kiwi (42, 32) zone 41-54; pigeon (47, 40) patrol 45-49, leash x 44-54, y 31-42. What 02 says about other places is out |
| Body of a ground bird | pushes, costs 0. Only the beak hurts, and a step back saves him: it reaches 3.9 |
| Scavenger behind the roots | x 171, zone **166-173**, because of the rim |
| Strength +1 behind the wax door | way B: a saved field `bonusDamage` (in `GameRunProfile` and `RunSave`), added in `StrengthBonus`. Nothing else in the game moves |
| Boy after the Weigher | (180, 61), not x 175 |
| Baker, Washer | (60.2, 14.5), **(58.5, 36)**. The roof of the lit house behind her is picture only (01 c step 4) |
| Perch 0, where the down-strike lesson may show again | (39, 47) |
| How she begins | her back to him, `Next.`; then she turns, his pan rises, `Not heavy enough. You must leave.` Later tries: no words, start after 1 s |
| Her irons | wherever she ends, when he leaves the scales and comes back they lie on the right pan |
| Full Weight | no board: one toast with time, tries, life left. Torn to the three new things in 02 e |
| King's light, hall nails, Rope Man's window | نور's numbers hold (`Docs/Studio/Art/HANDOFF.md`, second half): light at Emberfall (76.15, 17.75), town (95.64, 46.8), with the follow values written there; nails 36 x 66 dots; window deck +.54. Not moved further from the edge: test 11 decides |
| Which King | the small frightened one (scene `Wax`). `Finish` keeps its place until `Wax` has a door: a later job, not in these steps |
| The daughter | **yes, decided by Ahmad on 2027-01-01.** Words in 03 d and e: opening line 3, Old Bird's second box |

## Checked by كريم himself
Picture is 40 x 22.5 (`PixelFrame.cs`), the town's deep box, the wary King's clock, strength counted as level x own asset (`PlayerCombat.cs:124`). `check_town.py` was run again: 0 failures. Steps 3 and 7 were drawn with the real painter.
Nobody in this department watched a video for these pages. What rests on other games comes from `Docs/study/watched.md` and `players_2.md`, with their own marks.

## When testing finds something
سلمى sends: where (scene, x, y), what the player did, what he said, how many of how many. We answer with changed numbers in these files and one line in the list below.

| Date | Found | Changed |
|---|---|---|
| 01-01, round 1 (عمر, a program, 1 run) | Net 34-76 takes 10 again and again, 3 of 3. Net 85-121: 0, 2 of 2 | Step 1 stays as written (`deep` top 1.0); our guess about the second net was wrong and is out |
| | Kiwi x 87 did not leave its deck, 1 of 1 | Our guess was wrong. Zones stay, they cost nothing |
| | Market x 60-73: three birds, dead, fire an area back | The design had the market empty, but only from step 3. **Moved to step 1**, and a silent return point on the market, new (01 c step 1). Checklist 16, 17 |
| | Thorns x 102: walked into them unseen | **The design had missed this.** Longer bank, stone lip, thorns higher and narrower, next bird further off (01 b). Checklist 15 |
| | First bird x 37: struck while running, not noticed | **The design had halved it, not solved it.** Body pushes for 0, warning from 9 away, `Strike` stands over the bird (02 b, c, g). Checklist 1, 2. يزن: the knock of the body and the blow of the beak must sound different |
| | Roots x 163: "Jump in" while shut | Words only after `hook_seen` (03 b). Checklist 19 |
| | Does not know why he goes on, what the sparks are, what the bird gave him | Already answered in step 2 (Old Bird; bird and E5) and step 4 (Baker). Nothing changed: ask again after step 2. Checklist 4, 14 |
| 01-01, repairs of round 1 | Step 1 holds: net 0 lost in 12 s at 3 places, a death after the market returns him to the market | Nothing |
| | First bird: stepping back to 4.5 is still hit, 6 of 6 | **A step back is enough.** `lungeForce` 5 -> 1.5, `playerStopCheckRange` 3.4; the 9 only for its first warning (02 g step 2) |
| | Fall into the town: about 1.5 s pure black | Not wanted. .3 s at most (01 b "The fall") |
| 01-01, round 2 | Arrival: falls off on the left, 10 of 10. Net end x 121, 2 of 2. Lift underside, 6 of 6 | Ends of the ground closed: 01 c "Now", `town_now.py`. Return point from the first net on |
| | One button wins every fight in the first area | **Step 2 did not answer it, now it should:** the scavenger's beak sticks when it misses, blows count double then (**three times** since round 3), 15 life (02 b, g). Checklist 1, 2 |
| | Roots struck for 3 turns | The sleeping bird answers every blow on cold roots (03 c) |
| | "Hold to heal" stays | آدم's 7 s per wound holds |
| | Waking the bird nearly dead, then the fall: best moment of both players | **Keep.** Nothing may be put between the bird, the one bird behind the roots and the jump |
| | Dull: arches to the fire, town without foes | Open. Ask again when the Old Bird and the people of the town are in |
| | Nobody noticed that less life hits harder | **The design had trusted a sentence, and led a whole man to the one tier that shows nothing.** New page `04_hook.md`. Checklist 3, 4 |
| 01-01, آدم's bench | Right held through the whole jump: over the shaft, to an empty ledge x 184-189 | **Closed** (01 b, E-a2). Nothing may stand between the bird and the fall |
| 01-01, نور on real screens | The King's light looked like a lamp post close by. The passage to the town had night in its middle | New far tower, same place and follow values; the passage is drawn all the way (01 b "The fall", test 11) |
| 01-02, round 3 | Shut roots: 2 of 2 struck them 4-7 turns, never woke the bird, never saw the town | **Our answer was cut off by the next blow** and she stood 16 away. Roots now at her side (x 154), her words stand over her while he strikes, she opens her eye and looks at him and stays so (01 E-c0, 03 "Cold roots") |
| | Nobody can say when he hits hardest | The "before" of `04_hook.md`; part 1 goes in |
| | First bird: pressing 2.8 s, right answer 4.6 s; two blows then back costs 20; hopping wins free 12 of 12 | **Bench and play agree.** Blows on the stuck beak count three times, it is stuck 1.5 s, its box is 3 high: the right answer about 2.4 s and free (02 b, "Round 3"). Jumping over it stays a right answer |
| 01-02, Ahmad | The bosses should have intelligence | New page `05_minds.md`: rules for all, the Weigher in full, one different mind for each of the others |
| | The trader only says "Hey." | Words in 03 e, rows Shop |
| 01-02, round 4 | Sleeping bird woken unaided 1 of 1, town reached 1 of 1 | The roots stay where they are |
| | Lift: the knot is silent from the low tray, 3 of 3. 13 of 43 turns, then gave up | **The design's own fault.** Cut from anywhere; the left basket comes down and waits for him (01 c "The lift", test 19) |
| | "Takes 64 life" sounded like all of it | The prompt says what is **left**: `Wake the bird (you keep 30 life)` (04 e, test 13) |
| | "I didn't feel any difference", third round in a row; the big flame was read as low life, rightly | **A bigger number cannot be felt, a different blow can.** Burning, every blow throws fire 4 units (04 i). Test 1b |
| | Upright net: a wall, a long way for nothing; shop square without a shop; red curtain on an empty hut | Fallen bird and 15 sparks; marks put right; curtain only where he can enter (01 c, with نور) |
| | The Old Bird spoke before the fire was lit, so she never lit it | Nothing changed: the code was right already, the newcomer had run past x 70. She tells the goal there on purpose. If a second newcomer leaves the fire cold: after her words she turns her head back to the hearth and its ash glows once, no new number |
| 01-02, round 5 | Lift: second newcomer of two stopped; waited in the tray, which looked like the lift. 24 of 55 turns | **Designed anew** (01 c "The lift"): one basket, level with the deck, tied down, no jump. Trays become boards, two of them lower so they really lead up |
| | Fallen bird in the net drew her there, 6 turns | Out. Lower net ends at x 97, in sight of the lift |
| | Right answer 2.6-2.7 s, free, 5 of 5; pressing 2.9-3.2 s, 40, 5 of 5. Hopping: free 2, 20 twice, 40 four times of 8 | **The first fight stands.** Hopping is a gamble, as it should be |
| | Did not name the daughter; had pressed through the Old Bird | One line on the map under the name of the place (03 h). No longer talk |
| | "Nothing I saw told me", fourth newcomer | 04 (i), after this build |
| 01-02, round 6 | **Through the town, 1 of 1, 80 turns, never wanted to stop.** Named the daughter from the map's line | Lift, map line and price stand |
| | Lift took 6 turns: waited, pressed E, then struck | The basket strains at its rope (01 c, after round 6, 1) |
| | Fell through the empty lift shaft to x 96.7 | The lift stays up while he is up (2) |
| | 34 life lost on the bridge, did not know to whom | One foe per place (3); whoever hits him turns ink and bone for a moment (4) |
| | The hook, fifth newcomer | 04 (i), right after the Weigher |
| 01-02, round 7 (programs, game stood still while they thought) | The Weigher beaten at the first try by both, 55 and 38 s. **Nobody noticed her mind**: one answer a fight, 12 s after its sign, sign on her belt | **05 (b2):** two clangs, and the very next string answers; an eye opens in the shadow and the shadow leaves him. Right answer: stand still |
| | Two clangs in part 1 without an answer | They never lie any more |
| | Net: 75 s, 0 hits | The net throws him up and breaks a heal (b2, 5) |
| | Jumping over to the other pan was counted as a step | On the way counts as a crossing (b2, 4) |
| 01-02, round 8 | Fell beside the lift four times, quit. "Up to the town 12 dollars, after that no" | Gap at the top closed, an upright stops him in the basket, the basket is home in 1.7 s (01 c, after round 8) |
| | First right answer on the hook, but "the bird gave me the fire" | Sword on the bar; `(your sword cools)` at heal and rest; the same foe with fire and without (04 j) |
| | Orange flash taken for a warning | Ink and bone, **and the hero changes with the foe** in the same .12 s (نور): "this one, you" |
| 01-02, Ahmad's own play (**December build**, `Ashenlum-Test`) | No fun, nothing new, no danger, hook and story not felt, first boss at the first try | Not answered by a redesign: he had not seen rounds 1 to 8. Checklist for the next build |
| | The shard at (100.2, 57): how do I take it? | **He is right, also today.** We had found it on the first day and only wrote "out" into a step that was never built. Two boards, top of this page |
| | In today's version too: too little danger, boss beaten at once | Her blows 25; one pair before the sleeping bird (top of this page) |

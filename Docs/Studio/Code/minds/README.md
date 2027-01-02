# The Weigher thinks (prepared 2027-01-02, compiled outside Unity, NOT in the game, NOT played)
1. `py -3 Docs/Studio/Code/minds/apply.py go`, refresh, `MindBuilder.Weigher()`.
2. Bench in Town: start her fight, then `weigh cross 2 90`, `weigh fool 2 90`, `weigh left 2 90`, `weigh foolstep 2 90`, the same with part 1 and 3.
   Pass: two clangs before every answer; `cross` is answered on the other pan; `fool` gets stuck 2.8; `foolstep` gets 1.4; same string, same gaps to .02 s.
Also `weigh fool-gap 2 90`, `weigh fool-rim 2 90`, and part 3: she must look toward the pan she lands on before every answer.
A player who always does the same has to get 2 answers a fight or more; fewer: report it, part 3 goes back to one clang.
Chosen here, confirmed by كريم 2027-01-02:
- Her very first move stays the Fall (02 d), also when he stands far away (05 b wanted B first then).
- She answers only after two clangs, also in part 3: carried over from part 2 with one clang she waits one more Fall.
- Part 3: who sees through her answer in the first fall of A3 has his opening at once; the second fall is left out.
- A led shadow follows him already 1.5 aside, so he can see it early.
Not in it: her two lines, her back at the start, `Now weigh me.` at the end, and the clips `count1/2`, `squat_near/far`, `outwitted` (used as soon as the sheet has them).

# Round three: first bird and the trader (round3.py, compiled outside Unity, NOT in the game)
`py -3 Docs/Studio/Code/minds/round3.py go` AFTER apply.py, refresh, `RoundThree.Build()`. Design: 02_foes.md b "Round 3", 03_story.md e.
Bench: `fight press 5`, `fight answer 10`, `fight hop 12`, `fight over 12`; E5 at 30 life with one blow on the stuck beak by hand orders.
The stuck picture still runs 1.18 s and holds its last one until يزن has the longer one; then set `pictureTime`.

Times of the Fall (تالا): away 1.29 / 1.12 / 1.10 s; the shadow lies still .62 in part 1 (as it was), .50 in parts 2 and 3. Two sweeps after a hop in part 3.
Her second line, when the clips come: `Not heavy enough. You must leave.`

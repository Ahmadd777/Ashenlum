# How things move: hero, blow, enemy (night school, 2026-12-25)

Numbers are read from YouTube pictures, stepped one video picture at a time (1/60 s on 60 fps uploads).
Good to about 2 pictures (0.03 s). Uploads can drop or repeat pictures, so treat anything under 0.05 s as "a few frames".

## A. Measurements

| Game | Video id @ second | What | Seen |
| --- | --- | --- | --- |
| Hollow Knight | Epv_0UctLAQ 521.75 | standing to full run | full speed in the first picture, no ramp; constant after that |
| Hollow Knight | 523.65 / 524.88 | jump takeoff | full upward speed in the first picture, no crouch pose held |
| Hollow Knight | 763.80-764.50 | high jump | rise about 0.50 s, very fast at first and slow at the top; fall to a ledge 0.2 s |
| Hollow Knight | 524.2 | landing while running | no pause, no lost speed |
| Hollow Knight | 723.63-723.73 | sword blow | pose changes, arc is full 0.02-0.03 s later; arc lives about 0.07-0.1 s, taller than the hero |
| Hollow Knight | 723.67 | blow that wounds | hero still about 0.05 s; white cross and orange burst at the contact about 0.15 s |
| Hollow Knight | 724.65-724.77 | blow that kills | hero and arc frozen about 0.13 s, shards keep drifting; then he recoils; streaks longer than half the screen; body flies off |
| Hollow Knight | 601.28-601.55 | hero is hit | whole picture frozen about 0.28 s (black burst, white bolts), then black bits burst, then hero blinks about 0.7 s or more |
| Hollow Knight | 600.95-601.27 | big husk, overhead blow | leans back then lifts arm about 0.3 s; blow 1 picture smear; after its earlier blow it stood about 0.7 s (599.95-600.7) |
| Hollow Knight | 1249.53-1249.80 | spitting flyer | curls and tips back about 0.27 s, then a slow glowing shot |
| Blasphemous | 8jiiNtDkQQw 1357.13-1357.27 | sword blow | step and crouch about 0.13 s, arc about 0.1 s |
| Blasphemous | 1357.27-1358.07 | blow that wounds | enemy turns gold-white 0.17-0.2 s; red splash and orange sparks; 3 blows in about 0.6 s |
| Blasphemous | 1410.10-1410.57 | heavy guard, body slam | holds the arm out about 0.45 s, falls on you; about 0.6 s getting up |
| Blasphemous | 1410.6-1412.1 | hero thrown | knocked across the screen and lies down more than 0.8 s |
| Silksong | TW0BilZ2jSY 504.20-504.45 | needle blow | lean back 0.07-0.1 s, crescent about as large as the hero, contact about 0.12 s after first pose change, hit stop about 0.05 s, hero recoils, enemy knocked up |
| Dead Cells | nb84OJuiqxM 404.18-404.52 | blade blow | blade pulled back, huge yellow smear for about 3 pictures (0.05 s) wider than two bodies, thin arcs, blade held out 0.1-0.15 s; enemy flashes red; kill: burst and chunks 0.25 s or more |

### Warnings of ordinary enemies (theirs)

| Game, id @ second | Enemy | Warning | Pose or sign | Open after |
| --- | --- | --- | --- | --- |
| Hollow Knight Epv_0UctLAQ 600.95 | big husk | about 0.3 s | leans back, lifts arm | about 0.7 s |
| Hollow Knight 1249.53 | spitter | about 0.27 s, shot is slow | curls, tips back | not measured |
| Blasphemous 8jiiNtDkQQw 1410.1 | heavy guard | about 0.45 s | arm held out | about 0.6 s |
| Dead Cells nb84OJuiqxM 405.0 | archer | about 0.5 s | "!" then a red line | not measured |
| Dead Cells 417.0 | shield bearer | about 0.35-0.4 s | "!" | not measured |
| Nine Sols dCThny67KNc 1200.8 | first swordsman | about 0.5 s, FIRST time the game stops at the top until you press | blade raised | not measured |
| Nine Sols 1670.5 | second kind | about 0.5 s | white star glint, then strike | not measured |
| Ender Lilies NWHowQNP3nI 1126.8 | shooter | 0.6-0.8 s | thin red aim line | not measured |

The shortest ones (0.27-0.4 s) are slow shots or carry a "!" mark.

### Ours (read from code and prefabs, not measured in play)

| What | Ours | Theirs | Where |
| --- | --- | --- | --- |
| stand to 90% speed | about 0.32 s (computed); to stop about the same, slides about 2 units | first picture (HK) | Player Physics Data.asset, runAccelAmount 6.67 |
| top speed | 15 units, about 7 hero heights a second | about 4 (HK, estimate) | runMaxSpeed |
| jump rise / height | about 0.50 s, 7 units = 3.2 hero heights | 0.50 s, 3.5-4 heights (HK) | jumpForce 32.3, gravity 49.7, drag 1 |
| fall gravity | same as rise, no hang at the top | hang, then faster fall (Pittman, GMTK) | fallGravityMult 1, jumpHangGravityMult 1 |
| coyote / jump buffer | 0.15 / 0.15 s | fine | asset |
| blow: wait before hit | 0 (same frame as the press) | 0.03-0.13 s seen | PlayerCombat.cs:266-272 |
| blow: live time / picture | 0.1 s, checked once; slash picture 0.1 s; weapon swings 0.1 + holds 0.07 + returns 0.14 | arc 0.05-0.1 s, pose held after | PlayerCombat.cs:270-279, WeaponView.cs |
| blows apart | 0.4 s (prefab) | about 0.2-0.4 s | Player.prefab:1053 |
| stop on wound / kill | 0.05 / 0.08 s | 0.05 / 0.13 s (HK) | Player.prefab:1066-1067 |
| hero hit: freeze / safe / push | 0.2 s / 1.0 s / impulse 50 sideways, 10 up | 0.28 s / blink 0.7 s+ / short | Player.prefab about 1106-1112 |
| enemy flash | 0.15 s ramp up and down | full white at once, 0.17-0.2 s (Blasphemous) | EnemyHealth.cs:245-265 |
| warnings | kiwi 0.4+0.06, pigeon 0.4, harpy 0.45, shooter 0.5, gulper 0.55/0.7, grub 0.85 | 0.3-0.8 | prefabs, GulperAI.cs:32-40 |

Camera shake in the videos: on a Hollow Knight kill the background shifts 1% of screen width or more during the freeze
(724.57-724.87); I could not fully separate it from camera follow. Enemy sounds were mostly NOT checked.
Start, stop and jump times were measured on Hollow Knight only.

## B. Rules (most useful first). Each is a check.

1. Run: 90% of top speed within 0.10 s, stopped within 0.08 s. (HK; GMTK Celeste yorTG9at90g @139: 6 pictures up, 3 down.)
2. Turning round: under 0.10 s, on ground and in air. (Same, @266.)
3. Press to first picture change: 1 picture. The body jumps far into the ready pose at once. (Sakurai LewXWM7HDd8 @52.)
4. Hero blow: contact 0.03-0.07 s after press; heavy weapons may take longer. (AdamCYounis nJbzBSVy1u0 @350, @997; Silksong.)
5. Hit starts in the first 1/5 to 1/3 of the move; the rest is follow-through. (Sakurai cIB0BUe6Ihk @63.)
6. The follow-through pose still shows where the blade went; player may cancel it once it looks recovered. (Same, @184-226.)
7. Smear: 1-3 pictures, wider than the body; then thin and gone by 0.1 s. (Dead Cells footage; nJbzBSVy1u0 @1670.)
8. Stop on contact: wound 0.05-0.08, kill 0.10-0.15, longer for heavier blows. Both freeze; the victim shakes more. (Sakurai tycbMSjDDLg @4-185.)
9. Shake: on contact only, fading, sideways only if both stand on ground. (Sakurai @101-143; Nijman AJdEqssNZ-U @985.)
10. A struck enemy changes in the SAME picture: full white, hurt pose, pushed a little. Test: pause on the contact picture, can you see it was hit? (Nijman @726-775.)
11. Effects run on unscaled time or are set before the freeze. Test: the frozen picture shows the flash at full.
12. Dead things fall and stay until the room is left. (Nijman @783-872.)
13. Warning, first region: 0.8-0.9 s for melee; never under 0.45 anywhere. (GAME.md 8; footage above shows 0.5 as their usual.)
14. A warning is: fast snap into a new outline, a slow creep, a still moment, plus its own sound. Test: black silhouettes of idle and warning are told apart.
15. Every attack ends open: 0.6 s or more for melee, with a pose that reads as "stuck". (HK husk; STUDY.md 4.)
16. Jump: fall gravity 1.3-1.6 times rise, lighter gravity near the top, low maximum fall speed kept. (Pittman hG9SzQxaCm8 @864-977.)
17. Early release cuts the jump, with a minimum height. (Pittman @987.)
18. Buffer attack and dash presses for 0.10-0.15 s, as jump already is.
19. Being hit: loss of control no longer than 0.2 s; push under 2 units; safe 1-1.3 s with blink. (1.3 is a choice to try, not a measured HK value.)
20. Draw the fewest key poses that read; add in-betweens only before or after keys. (Vasseur, "Art Design Deep Dive", gamedeveloper.com; video iNDRre6q98g @85 on their pipeline.)
21. Contact and ready poses cross the body's middle, are not symmetric, twist the torso. (Sakurai 99gdMDF7V2E @29-135.)
22. A new enemy type is first met alone, on flat floor, with room to back off; its first attack can be watched safely. (Nine Sols footage.)
23. Each enemy kind demands a different answer. Test: write the answer in three words; no two match. (Design Doc RvrVicqDhKI @460.)
24. A heavy sound has layers in different bands: air, material, low body (under 150 Hz), short crack. (McGee vGM7dFFfmJ4 @77-257; Dumais dQNWtltN6qg @34-73.)
25. Test movement with effects, scenery and sound off; if it is dull there, effects will not save it. (GMTK 216_5nu4aVQ @61.)

## C. Recipes (times from the press, at 60 pictures a second). Starting values; Ahmad's hands decide.

### One hero blow (sword)

| Time | Body | Blade and effect | Game |
| --- | --- | --- | --- |
| 0.000-0.033 | 1 drawing: weight on back leg, torso twisted away, blade behind | none | swing sound starts (air) |
| 0.033-0.066 | 1 drawing: front leg planted, chest thrown forward, blade past the middle | crescent smear, as tall as the hero or more, out about 1.3 hero widths | hit box on; checked every physics step until 0.10 |
| 0.066-0.117 | same pose | arc thins, breaks, gone | hit box off at 0.10 |
| 0.117-0.25 | 1 drawing held: blade low across the far side, cloak still travelling | none | run, jump, dash may cancel from 0.12 |
| 0.25-0.33 | back to stand (1 in-between) | none | next blow buffered from 0.20 |

On contact: freeze 0.06 (kill 0.12); victim full white and hurt pose in that picture; victim trembles 0.05 unit; white cross
plus 4-6 long thin streaks along the cut direction, feathers that fall and stay; push victim 0.4 unit, hero back 0.2;
shake only now (0.08 s, small; kill 0.15 s, twice as big). Sound: swing (mid air), then at contact a low thud
(60-150 Hz), a mid body falling in pitch, a short dry crack (quill and bone); kill adds a 0.6-1 s low tail.

### One enemy blow (first region)

| Time | What |
| --- | --- |
| 0.00-0.10 | snap into ready outline (neck coiled or raised, feathers lifted), own cry |
| 0.10-0.65 | slow creep further back; weight visibly loads |
| 0.65-0.80 | dead still; eye glints frost white (#CFE4F2) |
| 0.80-0.90 | strike: 1 smear drawing, hit box only while the smear and landed pose show |
| 0.90-1.50 | stuck: beak in floor or wing spread on ground, head low. Free hits |
| 1.50-1.80 | pulls free, shakes feathers |

Effects: dust where it lands, a low thud with a short stone crack. It does not turn during 0.65-1.50.

### Hero is hit

0.00: freeze 0.15, screen edges dark, black feathers burst from the contact, hero white for that picture.
Sound: low thud 50-90 Hz with a long fall, then his own short cry; music ducks for 0.5 s.
0.15-0.32: thrown 1.5 units, hurt drawing, no control; shake fading over 0.2 s.
0.32 on: control back; blink until 1.3.

## D. A bird that looks alive and dangerous (poses drawn as code)

Draw head, neck, body, wing, two legs as separate parts; then one set of drawings gives much motion.

| Action | Drawings | How |
| --- | --- | --- |
| stand | 2 | long stillness, then head snaps to a new angle in 1-2 pictures and holds. Breath only in the chest. Never a steady bob |
| walk | 4 leg poses | on its toes; leg folds, lifts, unfolds. Body nearly level. Head darts forward in 1-2 pictures, then stays put while the body catches up (chicken walk z3FvkwGcWtU @40-175) |
| turn | 1 | head and eye turn first, hold 0.2 s, body follows through one front-on drawing |
| notice | 1 | everything stops; neck rises to full height, crest or ruff up, one call. Hold 0.4 s |
| strike | 3 | loaded, smear, landed; then the stuck pose (rule 15) |
| hurt | 1 | head thrown back, one wing out, two loose feathers |
| fly | 3 | wing up, wing down flat and wide with feathers closed, upstroke folded at elbow and wrist with feathers apart; body rises on the downstroke (Blaise 2FR982O37dw @186-1109) |
| die | 3 | legs give way; wing drags, neck follows last; lies still, one slow breath, stops. Stays |

About 15 drawings for a walker. What makes it an animal and not a toy: stillness, sudden head moves, weight before
every move, parts that arrive late (neck, tail, wing tips), and it looks at you before it moves.

## E. Six enemies for the first two hours

Real birds; I did not check them against every game's bestiary.

| Bird | The question | Silhouette | Shown safely | Warning, blow, opening | Why it frightens |
| --- | --- | --- | --- | --- | --- |
| Marabou, the gleaner | how far can it reach? | very tall, bald head, hanging throat sac, hunched | picking at a heap behind a railing you cannot cross | sac swells and neck coils 0.9; beak spears a long line ahead; beak stuck 0.7 | patient undertaker; it sorts what is left of other birds' belongings |
| Nightjar | did you look before stepping? | flat lump like fallen leaves, huge mouth | one lies in lit floor; another creature walks past and it bursts | eye slit opens, throat rattle 0.8; leaps up in an arc; lands on its back-side, open 0.8; a down blow also catches it | the floor was watching you |
| Shrike, the larder keeper | jump now or wait? | small, big hooked head, long tail | seen across a gap, fixing something to a thorn | tail swings faster, then stops 0.7; flies flat at knee height; sticks in wall or thorn 0.8 | rows of hung keepsakes and empty feather coats |
| Bearded vulture | where will it land? can you keep moving? | wide wings high above, beard tuft | drops a bone on stone far ahead; you see it shatter | a shadow grows on the floor 0.9; bone falls; it comes down to eat, open 1.2 | it looks at you the way it looked at the bones |
| Shoebill | can you wait? | still grey statue, enormous shoe-shaped bill | stands in a niche as if carved; its eye follows you | does nothing until near or struck early; bill opens with a clatter 0.8; one huge downward bite; bill wedged 1.0. Strike it early and the bill blocks | the stillness, then the noise |
| Barn owl | can you aim up, and listen? | pale heart face, no visible body in the dark | crosses the back of a hall silently, never attacking | face turns toward you and brightens 0.8, one hiss; silent swoop from above; an up blow drops it, open 1.0 | you do not hear it move |

## F. Ten worst faults today, in order. All feel values marked (H) need a human hand.

1. Slow start and stop (H). PlayerMovement.cs:562, Player Physics Data.asset runAccelAmount/runDeccelAmount 6.67: about 0.32 s. Try 20 and 25.
2. Warnings too short, the same everywhere (H). Kiwi.prefab:743 (0.4), Pegion.prefab:364 (0.4), Harpy.prefab:704 (0.45). Try 0.8 with the snap/creep/still shape.
3. A hit enemy barely shows it. EnemyHealth.cs:245-265 ramps the flash on game time, so the 0.05 freeze holds it near 20%. EnemyAnimation.TriggerHit (line 16) is never called: no hurt pose. Set flash to full at once; add the pose.
4. Death deletes the body. EnemyHealth.cs:239 switches it off; only particles remain (Corpse.cs). Add the 3 death drawings, body stays.
5. Being hit (H). Player.prefab about 1108: push impulse 50; PlayerMovement.cs:422 runs Run() at once, so no hurt state and the result depends on what is held (computed, about 6 units with no input). Try push 12-15, 0.17 s without control, a hurt drawing.
6. Weightless jump (H). fallGravityMult 1, jumpHangGravityMult 1. Also PlayerMovement.cs:389-394 does nothing it says (same gravity; Mathf.Max with one value). Try fall 1.35, hang 0.6 under speed 4.
7. Blow has no body (H). PlayerCombat.cs:266-277: live in the press frame, no ready pose; Attack.anim is 3 drawings, state speed 0.2. Use recipe C.
8. Hit checked once. PlayerCombat.cs:270-277: what enters the arc during 0.1 s is missed. Check each physics step, one hit per target.
9. No attack buffer. PlayerCombat.cs:212: a press during the 0.4 s cooldown is lost. Keep it 0.12 s.
10. Shake on air swings at Mid and Low (H). PlayerCombat.cs:264, Player.prefab midSwing/lowSwing amplitude 2 and 3, as big as a real hit (2). Remove, so shake means contact.

Also seen: takeoff and landing have sound but I found no dust or squash (PlayerMovement.cs:274-275); each blow event asks for one
sound id, so layering must be baked into the clip or add ids. Our clips themselves were not listened to tonight.

## Not checked

- "Juice it or lose it" (no transcript), no Blasphemous animation talk (only a Blasphemous II art diary, xFxpFE5g2To, about levels and UI).
- Enemy warning sounds; start/stop times in games other than Hollow Knight; Hollow Knight safe time.
- Our game in motion: every "ours" number comes from files. Body drawings in play, rigidbody behaviour and feel are unverified.
- Blasphemous 1410 rows: the "body slam" may be the guard falling.

# The passes

Share of energy in % under 120 Hz / 120-500 / 500-1k / 1-2.5k / over 2.5k. `att`: ms to 80 % of the peak. `-10`: s until 10 dB down for good. `spk`: loudness through a laptop's 180 Hz high-pass. Tool: `compare.py`. Pictures: `Pictures/pass1..3.png`. `pass1.py` to `pass3.py` are kept as a record; `sfx.py` is what counts.

**Target** (STUDY 13): Souls blows 60-90 % at 30-90 Hz and 0.5-2 s to -10 dB. We also have to work on a laptop, so I aimed at 50-65 % under 120 and 25-35 % at 120-500, not at 90.

| | old | pass 1 | pass 2 | pass 3 | in sfx.py |
| --- | --- | --- | --- | --- | --- |
| HitDealt | 66/17/14/3/0, att 2.8, -10 .32, spk -13.8 | 94/5/1/0/0, spk -19.6 | 71/18/6/4/1, att 5.4, -10 .28 | 54/25/12/8/2, att 5.7, -10 .18 | 51/36/7/5/1, att 2.0, -10 .18, spk -16.1 |
| Footstep | 77/21/1/1/0, spk -40.8 at loud -35 | 88/2/0/9/1 | 30/36/20/13/0 | 14/46/22/17/1 | 23/43/18/15/1, att 0.7, spk -35.2 at loud -34 |
| Attack | 0/37/52/11/0, att 83 | 1/62/32/5/0, att 78 | 1/60/34/5/0, att 63 | 1/60/33/6/0, att 52 | 0/49/40/11/0, att 40 |
| VoiceSoft | 0/70/21/8/0 | 18/75/6/1/0 | 26/65/7/2/0 | 7/44/22/24/3 | 10/65/16/8/1 |

**What was wrong, pass by pass**
1. First recordings in. HitDealt: the made sub ate everything, 94 % below 120. Footstep: a thump and a hiss with a hole from 150 to 1500 Hz, two sounds and not one foot. Voice: too long an echo.
2. HitDealt: claps slowed to less than half are wet flesh, a box drum gives the 150-500, all pressed together so it is one thing. Footstep: a notched gourd and a shaker at a fifth of their speed fill the hole, and the foot has a heel and then toes. Voice: closer, but the mouth was shut too much (9 % over 500 Hz).
3. HitDealt: less made sub, a big hand drum for the body, slowed lips as breath knocked out. Voice now too bright (24 % at 1-2.5k).
4. Wide. Recordings cut so that their hardest moment stands at the start, and the first 4 ms raised: all blows now under or at 5 ms. HitDealt quieter to leave room for heavy and last. The blows of a dying hero were all the same noise of fire; fire cut by half, the material raised, so bone, wood and stone differ again. Pigeon: was one clean gliding note (strange in the old way); slowed lips and overtones put in. Kiwi: 45 % was under 120 Hz and lost on a laptop, now 17 %. Clang: a note at 300 Hz rang over a second, damped.
5. A longer tail for HitDealt was tried (more sub, open drum): -10 dB stayed at 0.19 s and the laptop loudness fell by 1.1 dB. Taken back. The long tail belongs to Heavy (.32), Kill (.33) and Last (.45).
6. Warnings after the first mock scene: the kiwi's second warning was heard for 40 % of its length under two blows. More bristles and bill clicks at 1-2.5 kHz, where our blows are thin, and 2-3 dB up: 60 %.

Why the old voices beeped: the pictures (`Pictures/voices.png`) show one band ringing for half a second with no voice note under it. A throat has its own low note, overtones, and a mouth that closes. The new ones have those.

# Round two

| | round one | round two |
| --- | --- | --- |
| HitDealt | 51/36/7/5/1, att 2.0, **-10 .18**, loud -13.8, spk -16.1 | 26/63/6/3/1, att 0.7, **-10 .35**, loud -13.4, spk -15.2 |
| HitFleshHeavy, Kill, HitFleshLast: -10 | .32, .33, .45 | .53, .45, .70 |
| Footstep every .18 s: how far it falls between two steps | 23 dB (the old one 24) | 33 dB |
| Same bird recognised from its other kinds of sounds: carrion bird, weaver | 54 %, 42 % | 96 %, 77 % (all four: 75 to 92 %) |
| Nearest sound is the same bird | 100 % of 106 | 98 % of 98 (two weaver sounds strayed) |
| Nearest warning is the same warning, 9 kinds, 43 takes | - | 43 of 43 |

7. HitDealt. Just adding open drums did not help: they die by themselves in .2 s, and louder ones came after the edge and pushed the attack to 15-50 ms. What worked: skins between 120 and 420 Hz with their own dying taken out and a new one put in, held back 35 ms, the first 4 ms raised more, a smaller darker room. Price: the share under 120 Hz fell from 51 to 26 %. Heavy, Last and Kill got the same tail, or the light blow would have outlasted the heavy one.
8. Carrion bird: water and slowed lips through one neck of fixed length, in every sound it makes. First at 13-30 pulses a second: the same speed as the pigeon's purr (25). Halved to 7-16. Weaver: dry thread (1-3 kHz) and a steel tick without a ring, in every sound.
9. Warnings of carrion bird and kiwi were loudest too early (.58 s of .85 and .75). Steeper: .69 and .66.
10. Weigher. Her squat was 64 % under 120 Hz and gone on a laptop (spk -21.8): her string an octave up, more wicker: 5 %, spk -20.0. Her sweep was 84 % at 1-2.5 kHz, thin for a bill that long: 53 %, with stone under it.
11. Steps: heel and toes were 65 ms apart, at .18 s a step that is eleven even taps a second. Now 30-45 ms, half the room.
12. Buy was 73 % one low thump (now 23), ColdRoots lost on a laptop (still weak: spk -27.4).
13. A mistake of mine: I took what covers the sweep's warning in the mock fight for the tail of her own pain. Taken out one by one (`safety.py`): it is his blow.

Pictures: `Pictures/weigher.png`, `signatures.png`, `world.png`. New tools: `cadence.py` (steps in a row), `apart.py` (are the warnings different things), `safety.py` (the compressor), `bank.py` (the loudness plan everything is mixed through), `make.py` (renders all, about 7 s).

# Round three

| | before | now |
| --- | --- | --- |
| Kiwi's warning under two of his blows, heard for (scene of four fights / its own scene with town music) | 50 % / 56 % | 62 % / 88 % |
| Likeness of kiwi's and carrion bird's warnings (1 = the same) | .86 | .75 |
| Carrion bird, pigeon, kiwi, weaver known from their other kinds of sounds | 96, 100, 96, 77 % | 96, 100, **58**, **69** % |
| Sleeping bird, sound left in the silence from 1.4 s | -35.8 dB, louder than the wind (-37) | -51 dB |

14. Kiwi. The carrion bird's neck had been slowed to 7-16 pulses a second in round two, and the kiwi's snort shook at about 10: two warnings with one beat. The kiwi now draws one breath without a stop, rising, and dry seed runs out of it (ديما drew it cut open and sewn up, always losing grain). The seed is in every sound it makes instead of the bristles. First too bright: it took the weaver's place (62 %), moved down to 0.4-2.3 kHz: 69.
15. Its warning began so softly that under a blow nothing stood out for .35 s. Now the bill snaps up with a clack at 0.
16. Run: one sound of six feet instead of six calls, so the beat cannot drift. Its old attack had four feet of its own at .085 s: taken out.
17. Habits made again: shorter, smaller rooms, a lower lid, six takes. The Boy's stone had a hop in it that his pictures do not have at that moment: out.
18. Sleeping bird against the table in 03_story i: three things did not match. The tail of the feathers ran into the silence; the crackle did not cross (now left to right, 3 dB, still slight); the sparks clumped (now even, each a little higher). The rest was left as it was. Its preview had no music, so nobody could hear it step back: it has now.

Pictures: `Pictures/round3.png`. New tool: `mock3.py` (the people by their own clips, the Old Bird, the kiwi).

# Round four: the pictures lead
19. Old Bird. My clock was three times too slow for her 2.3 s. FrostRun 2.0 -> .72 s (.17 to .89), the note there within .4 s and 9 dB down 1.35 s after its start. First the fire covered the frost (2 dB over it): fire 2 dB down and quick to settle, frost 3 dB up: 6-21 dB over it. Her voice lies 31 dB over the note, fire and music in its loud moments.
20. Kiwi. Seven feet in .66 s. Skid: the pictures stand still, so the long scrape is out: two feet strike, the planks groan while the body swings. Death: the body was .13 s late, now down at .29 with dead_4. The pecks were on the wrong picture (bill up). New: KiwiTurn.
21. Films with sound (`film.py`): every event on the first frame of its picture, found again in the finished file by correlation.

# Round five: the stuck bill
| over HitDealt | HitDouble, first try | HitDouble |
| --- | --- | --- |
| loudness | -0.6 dB | **+0.8 dB** |
| weight under 120 Hz | +4.1 | **+3.8** |
| phone (over 300 Hz) | -0.5 | **+2.8** |
| falls before the next blow at .33 s (HitDealt 7 dB) | 25 dB | **25 dB** |

22. First try: heavy, but on a phone weaker than the light blow: a sharp edge had eaten the room under the peak. Edge down, the hollow skull and the split (40 ms after it) longer and pressed. Six of six takes find their own kind among HitDealt, HitBone, Heavy, Last and Kill, also through a phone; nearest stranger is HitBone (.9).
23. Stuck: no flesh, no snap of the bill, a stop that is 10 dB down in .04 s, then ash and the neck.
24. Against the film: the body in ScavengerDeath fell at .66 s and the neck at 1.02, the pictures at .23 and .33: moved. The gap of ScavengerTug (.12) would have eaten the second of the last two pulls (90 ms): .05. ScavengerFree only with LiftOff.
25. Blow, hurt and swing together went to 1.62 of full scale in the film: 4 dB down and held, as asked of the game's mixer. Without that mixer the game clips here.

# Round six: less life, harder blows
| normal blow: whole / cracked / burning | first try | now |
| --- | --- | --- |
| summed peak | .89 / 1.74 / 1.59 | **.89 / 1.32 / 1.24** |
| loudness | -13.4 / -11.9 / -11.5 | **-13.4 / -13.1 / -12.1** |
| phone (over 300 Hz) | -18.1 / -17.3 / -16.5 | **-18.1 / -18.0 / -15.7** |

26. HitUnder as it was made cracked as heavy as burning, and added its whole peak. Driven, shorter, lighter. HitBurn first was only weight: nothing for a phone, and its fire lay on the crack of HitDouble (5 dB apart). Now the fire opens behind that crack (.1 s), 11 dB apart.
27. Burning no longer plays ...Last for every blow: it falls only 5 dB in .38 s and has no room for a double blow above it. It is the end of the chain now.
28. FlameNear: no crackle, no beat; strongest return of its level .31. FlameDown sinks (359 to 269 Hz) without a note, FlameUp rises (197 to 333).
29. Against تالا's table: FlameUp was too long and too loud over HitTaken (-4 dB, peak at .04 s), FlameDown's breath was full too early (.09, now .17) and knocked at .34 (now .2), BurnAway was strongest at once (now .25 s).
30. Film `tiers_sound.mp4`: 25 of 26 events (one FlameUp lies under HitTaken and reads 17 ms off) found in the finished file within one frame; the life bar in the picture falls and rises in the same frames as FlameUp and FlameDown.

# Round seven: each step harder
31. Cracked was .1 dB over whole (A-weighted, first 150 ms) and nothing on a phone. HitUnder now has two or three dry splits 20 to 50 ms behind the edge; HitBurn has them deeper and its fire opens sooner: +1.4 and +1.4 dB on a normal blow, +1.5 and +1.5 without bass. Every step of every row rises, also under 120 Hz. Price: the peaks, and the crack of HitDouble stands only 3 to 5 dB over them (11 before), though it is still told apart 36 of 36.
32. The burning last blow lay under the cracked one: it gets HitBurn too. One rule for all rows.
33. BurnAway made for نور's cinders: ticks, fire to .6, loose cinders to 1.2. FlameDown 4 dB up.

# Round eight: she is alive before she is woken
34. SleeperBreath: one loop of six breaths, each beginning with the breath out, so the start rule needs no offset in the sound. Air through a long throat (two ridges, 300-430 and 820-1060 Hz, sinking), folds barely touching, no pulses. It swings 48 dB between breath and stillness, the wind 13: that is what tells them apart.
35. First the breath opened in .35 s and a runner had nothing for the first .2 s (-15 dB); now .25 s, two thirds open after .045. Her feathers and the half voice are SleeperStir. No heartbeat.
36. The wake: faded in .08 s, no step larger than in the breath itself (.0108 against .0123).

# Round nine: the shut roots beside her
37. ColdRoots had 65 % of itself under 120 Hz, a punch that says "it hurts": now 7 %, drier, six takes. The old SleeperStir is SleeperTwitch.
38. SleeperStir lies at 400-900 and 1300-2300 Hz, over his swing. First 3 dB louder than needed: down.
39. Listening is the same loop with the floor taken out (320 Hz) and 4 dB more. The loop is baked 4 dB louder and played 4 dB lower, or the source would pass 1.
40. Film `sleeper_near_sound.mp4`: all 34 single sounds within one frame. Against the final clips: `sleep` begins with the breath out (no 1.9 s offset), `stir` begins with the blow (not .2 s later), `listen` begins with the breath out, `stir_again` is new and gets SleeperTwitch.

# Round ten: the Weigher's whole fight, and the tongue of fire
**First pass.**
41. Her sign is a ring and the rest of her is not. A suspended brake drum (679 Hz in the recording, one tone) at 880 and 1175 Hz with bowed iron as its tail. All irons on her belt made again without ring.
42. Nine old sounds fitted to the new clips. Level when the next thing begins: Sweep before the short draw -16 dB, now -28; Stuck before free -18, now -23; IronOff before the iron lies -8, now -15. The pecks were right already (-25 after .38 s) and were left alone.
43. New: Outwitted, SquatFar, Step, TurnQuick, Spent, Gather, StuckLong, IronLand. Left out because they only add noise: brake, peck_next, peck_turn, free_short, straw as a sound of its own.

**Second pass, after measuring them in the fight.**
44. CountTwo: the level fell only 3 dB between the two irons. Now the first is stopped before the second: 14 dB. The gap went from .054 to .14 s.
45. WeigherLeave rang on into the shadow (-4 dB where it begins in part 3): shorter, -17. Share of the shadow that is heard 59 to 74 %.
46. Out of sight is .53 and .51 s in parts 2 and 3: WeigherShadowShort. As a copy of the long one it began too softly (68 %), now it opens earlier: 85 %.
47. Near and far squat were nearly one sound (.89). Near sinks now (its middle stays at 280 Hz), far climbs 344 to 671. By the picture of the whole sound they are still .88 alike: the difference is the way, not the colour.
48. Outwitted lay under her own landing (42 %): 2 dB up, and landing, pan and music step back with it: 67 %. Its clunk at 70 ms, where the picture stands still.
49. WeigherHurt and WeigherFree lay on warnings .1 s later: two rules in HANDOFF. The short squat went from 33 to 83 % in the place where it was worst.
50. FireTongue: first 5.5 dB over the plain swing and a burning last blow summed to 2.77; now 1.2 dB softer and drier, 4.7 dB over it. SwingBurn is unused.
51. Films: `weigher_fight_sound.mp4`, 381 of 444 sounds found within one frame in the finished file, the others are his steps, jumps and landings under something louder, one step of hers and WeigherPart under his last blow. The whole mix lies on the film to the sample. `scavenger_stuck_sound.mp4` made again for the 1.5 s.

# Round eleven: the eye in her shadow, and the net
52. First pass of WeigherEye: the D an octave lower (587 Hz). The figure closed, but it was .31 like count two and .82 like her peck: no kin. Now the A of the first iron, 880.
53. Second pass: the thump under his feet and the slide made it .81 like the peck again. Both are only a hint now: .66 like count two, .70 like the peck, 97 % on one frequency.
54. The lid lay under WeigherLeave: a little louder, and Leave at .6 in an answer.
55. NetTremble was heard 35 %: louder and quicker to grow, 58 %, but it took a quarter of the shadow in part 1 (75 to 51 %); 1.5 dB back: 54 % and 61 %.
56. NetStruck drowned in WeigherLand (61 %): a slap with more skin and palm in it, and Land at .7: 82 %.

# The film of the eye, and the net taken out
57. كريم took the net rule out: `NetTremble` and `NetStruck` are in `unused/`, out of every list; `WeigherEye` is the last id. `weigher_eye_sound.mp4`: four pieces, at a cut the old piece fades in .06 s and her music runs on. The first mix laid some sounds one frame late (times in the events file are rounded to a thousandth and were rounded up again); now each lies on its own frame. The same rounding is in `weigher_fight_sound.mp4`: up to one frame late there, not mixed again.

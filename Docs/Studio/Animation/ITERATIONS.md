# Hero movement, passes (Tala)
Every pass: render the sheet, look at it enlarged, write what is wrong, change, look again.

## Run
1. Rig with two-bone legs and four linked strands. **Wrong:** cloak half as long as the old one and crumpled, lit edge wriggles like a worm, shins too long and too bright, blade broken into dashes. **Changed:** longer strands, colours by sheet instead of by strand, trousers reach over the knee, blade drawn with exactly one dot for each step on its long side.
2. **Wrong:** sheets pinch together. **Changed:** pushed them apart inside the simulation. Worse: the cloth rolled up into a ball, because the push fought the shoulders.
3. **Changed:** every strand is a chain of its own; how far the sheets lie apart is added afterwards, across the flow. Now it reads as cloth: rim, folds, torn hem. **Wrong:** it whips over his head.
4. Turning the wave down did not help. The cause was the hip: it moved by whole dots within one step of the simulation, which cracked the cloak like a whip. **Changed:** the simulation gets the smooth hip, only the drawing is set to whole dots; cloth has inner friction. Now as good as the old pictures one by one.

## Run + running strike + turn
5. Starting, stopping, turning added (keyframes, the cloak carried over from the run). **Wrong:** blade goes through the floor, cloak flies over his head when he starts, disappears while he turns, stands as a thin pillar at rest; he does not lean back when he brakes. **Changed:** the point is lifted until it touches the floor; cloak hangs wider at rest; the turn bends the real run-cloak round him (length shortens, sign changes) and the simulation goes on from there; heel in front, chest back.
6. Blow as a layer over the running legs: right at once, the legs keep their stride. **Wrong:** the standing blow throws the cloak over his head like a hood; my first inner friction glued the cloth to the shoulder. **Changed:** how high a point may fly depends on the air from below (flat in a run, over the head only in a fall).
7. **Wrong:** the sheets cross and tangle after the turn; the arc is ahead of the blade, because the picture was taken from the middle of its time. **Changed:** the sheets take their direction (not their place) from each other; pose from the first moment of a picture, cloak from its middle; the leading end of the arc is where the blade is. Black lump behind his neck in the blow: elbow of the far arm turned forward.
8. **Wrong:** when he brakes the cloak falls together in the first picture, since a fast shoulder pushes the links into each other. **Changed:** the cloth is carried along with the shoulder (all of it at the neck, half at the hem). Now it hangs in the air for 100 ms and sinks. Same change made rise, top and fall flow into each other.
9. Put into motion beside the old one (preview.py, same keys, same speeds). **Wrong:** after the turn the cloak sinks for 100 ms although he is at full speed: the wave running through the cloth was out of step with the run. The turn did not fire at all: one physics step eats most of his speed, so the speed of the picture before has to be asked. **Changed:** both.
10. Old and new side by side, still by still: **the old run cloak was better**, larger, more of the middle blue, two sheets with air between them. **Changed:** strands 3-4 dots longer, the whole upper sheet in the middle blue, a deep slit between upper and lower sheet.
11. **Wrong:** turn, last five pictures: cloak crumples. Measured the strands: 15 dots long instead of 26. The links were pressed together by the turning and then shot apart. **Changed:** pulled to full length before the simulation takes over. Now it opens behind him picture by picture.
12. **Wrong:** in the last pictures of the running blow the blade went through his head. **Changed:** three pictures over the shoulder (up, over, behind), then the run takes over. Third blow sank two dots into the floor because its legs had another hip: same hip now, wider stance.
13. Cloak flares further in standing blows. Filled black: every move is told apart; **wrong:** one dot of air between skull and shoulders in run and air. **Changed:** skull one dot lower.
14. Near death, contact strip: the flame jumps between large and small while he kneels (the "small" flames are a fire going out, not a loop). **Changed:** one fixed flame. Cloak no longer cut flat at floor height while he is in the air. Hip of the blow set to the middle of the run's bob: the arc moves at most one dot up or down on the run and never sideways.
15. Start: the first two pictures still stood upright for 50 ms, which reads as slow. **Changed:** he is thrown forward from the very first picture. Dead and kneeling with fists and spear dropped or held the wrong weapon: fixed.

## Numbers of the last pass: `python3 check.py`
```
standing soles, dots that do not stay: [('near', 0, 0), ('near', 1, 0), ('near', 2, 0), ('near', 3, 3), ('near', 4, 0), ('far', 8, 0), ('far', 9, 0), ('far', 10, 0), ('far', 11, 3), ('far', 12, 0)]
change from picture to picture (share of his dots), new / old
  idle [0.33, 0.11, 0.16, 0.3, 0.13, 0.3, 0.35, 0.27, 0.09, 0.3, 0.11, 0.29] / [0.35, 0.31, 0.04, 0.38, 0.31, 0.12]
  run [0.22, 0.37, 0.61, 0.61, 0.29, 0.4, 0.53, 0.57, 0.23, 0.37, 0.61, 0.62, 0.3, 0.42, 0.55, 0.57] / [0.74, 0.66, 0.69, 0.68, 0.64, 0.72, 0.69, 0.71]
  run_start [0.91, 0.64, 0.71, 0.41, 0.61, 0.6, 0.36]
  run_stop [0.86, 0.62, 0.38, 0.72, 0.73, 0.66, 0.57]
  turn [0.77, 0.92, 0.85, 0.69, 0.62, 0.44, 0.33, 0.29]
  air [0.77, 0.71, 0.67, 0.52, 0.54, 0.48, 0.71, 0.63, 0.58]
  land_soft [0.82, 0.68, 0.87, 0.73]
  land_hard [0.84, 0.61, 0.24, 0.78, 0.74, 0.78, 0.75]
  hurt [0.75, 0.57, 0.81, 0.77, 0.93]
  kneel [0.48, 0.52, 0.18, 0.1, 0.09, 0.07, 0.44, 0.12, 0.64, 0.15]
  idle_look [0.06, 0.33, 0.09, 0.28, 0.31, 0.37, 0.29, 0.09]
  fall [0.1, 0.11, 0.09]
  dash [0.15, 0.67]
  seam run_start -> run 2 0.49
  seam turn -> run 4 0.76
  seam dash_run -> run 15 0.44
  seam run_stop -> idle 0 0.72
  seam land_soft -> idle 0 0.65
  seam takeoff -> air 0 0.81
  seam air -> fall 0 0.37
  seam dash_air -> air 5 0.7
  seam wall_jump -> air 1 0.89
  seam idle -> idle 0 0.29
  seam idle -> run_start 0 0.94
  seam run -> run_stop 0 0.77
  seam run -> turn 0 0.95
loose dots of cloth or limb: {}
  reach strike old (-10, -46, 39, -11) new (-10, -46, 39, -11) with blade old (-10, -46, 39, -3) new (-10, -46, 39, -9)
  reach strike2 old (18, -42, 39, 0) new (18, -42, 39, 0) with blade old (2, -42, 39, 0) new (2, -42, 39, 0)
  reach up old (-12, -49, 31, -16) new (-12, -49, 31, -16) with blade old (-13, -50, 31, -5) new (-13, -50, 31, -14)
  reach down old (-3, -30, 34, 9) new (-3, -30, 34, 9) with blade old (-3, -32, 34, 9) new (-3, -30, 34, 9)
  reach strike3 (-17, -46, 39, -10)
   cinder-fists strike old (-5, -43, 23, -3) new (-5, -43, 23, -12)
   cinder-fists strike2 old (4, -39, 23, -2) new (2, -39, 23, -2)
   cinder-fists up old (-11, -36, 28, -5) new (-11, -36, 28, -14)
   cinder-fists down old (-3, -32, 30, -1) new (-3, -24, 30, -1)
   lumen-spear strike old (1, -30, 63, -3) new (2, -30, 63, -8)
   lumen-spear strike2 old (1, -30, 63, -3) new (2, -30, 63, -8)
   lumen-spear up old (-14, -69, 12, -5) new (-14, -69, 12, -14)
   lumen-spear down old (-13, -32, 14, 25) new (-13, -24, 14, 27)
   moonless-katana strike old (-12, -40, 45, -3) new (-12, -40, 45, -8)
   moonless-katana strike2 old (2, -41, 45, -3) new (2, -43, 45, -3)
   moonless-katana up old (-13, -54, 25, -5) new (-14, -54, 25, -14)
   moonless-katana down old (-2, -32, 27, 13) new (-2, -30, 27, 13)
   moonless-katana-drawn strike old (-16, -40, 61, -3) new (-16, -40, 61, -7)
   moonless-katana-drawn strike2 old (2, -41, 61, -3) new (2, -46, 61, -3)
```

# Round two (after Yazan's comparison)
16. Idle: his hand-drawn bodies instead of the rig, 12 pictures: a slow wave only in the back hem, skull one picture after the chest, flame on its own time. Same mass as before at once.
17. Cloak of the rig at rest: the four strands now move round a shape traced from that drawing (`FALL`), with a fold and a longer lit rim. Standing blows, landings, kneel, death all got their mass back.
18. Dash: old pictures 1 and 2 held, old 3 as first picture out. First try: the cloak out of the dash was a loose sausage with a wave in it; shorter and no flutter.
19. Hurt: first the cloak blew ahead of him and he stood there bare, with a shred under the floor. Half the wind, and the cloak keeps its shape. 9 pictures, ends in idle.
20. Up blow: pushed sideways, so the hem swings out and back. Blade comes round to the front at the end (before it jumped there).
21. Spear: head no longer flips, it goes from the thrust to upright (standing) or forward (run, air). Two pictures were missed by the first fix (no blade point there) and threw the spear flat; fixed. Hurt: foot of the spear stays on the floor.
22. Katana: two pale dots on the grip. Rest of the sword beside his thigh in the hand-drawn idle removed (spear and katana).
23. Preview: second script with wall, glide, hurt, kneel, death, up, down and four weapons. Loose-dot check over 1120 + 1120 pictures: none.

Enemies
24. First sheets: turn had the beak lying on its own back, invisible: head raised. Death and bite smear left the cell or the floor: cut and lowered.
25. Weaver: her wings were full out from the first picture of the warning. Now they open by degrees, close for a blink, and are thrown out in the last .15 s.
26. Pigeon warning changed a third or more of its outline every picture: trembling made smaller (now about a quarter).
27. Filmed beside the old ones on the same paths; weaver hung too high for the picture, lowered.
Numbers: old pictures identical in all three sheets, no loose dots. Outline change while the warning is held: Scavenger .08-.13, Weaver .16-.25, Pegion .19-.28; accent .27-.37 / .35-.49 / .28-.35. The pigeon's accent is the weakest.
28. Preview showed that my rule (vy < -17) gave the heavy landing after EVERY jump, 335 ms on his hand: slow. Now only after half a second at full fall speed; a jump ends in `land_soft` (170 ms).

## Round 3: idle_look, the five people, the Weigher
29. `idle_look` front skull: own skull `f`. Inner upper corner of both sockets gone, left side of the beak in bone shadow. Old against new at 8 times: the elephant is a crow. `turn` and `turn_stand` keep `F`. Diff: 8 pictures in Hero, 8 in HeroHot (idle_look_4 and _6, four weapons), nothing else.
30. People: ديما's five functions copied with more strings to pull. Proof before moving anything: strings at rest give her 16 pictures dot for dot (the Washer's drip was one dot off, mended).
31. Old Bird, ash: first claw was a dark leg before a dark leg, and the ash moved by two dots. Not readable. Now the raised leg is pale with open toes, goes out far, and drags a heap up to her.
32. Old Bird, thaw: the warm edge of the melting frost was too thin (.07 to .12); the last frost went in one picture, now it melts while she turns to the fire. Open beak was a fat beak: thinner lower half, wider gap.
33. Head turns (Boy, Baker, Rope Man): the picture in the middle was as thin as a pin. Never narrower than .7 now.
34. Boy with coat: his feet hung so low that he hardly left the boards. Feet drawn up.
35. Baker: the crust of the loaf crawled while it moved. It moves by whole dots now.
36. Rope Man: the big lean left the cell on the left. He sits deeper and pulls from the hips instead, rope up by 5 dots.
37. Washer: drops fell through the wood of the tub, now they end in a ring on the water; twisted coat came out in front of the rim, now behind it.
38. Waiting for the next rest took up to 9.8 s when he came near. Rests are now told apart (`out_`, `hold_`, `water_`), the way to them is hurried, and the habit goes on where it stopped.
39. Weigher: her own body code with the head set on anew. Third aim picture for the pan before her.


## Round 4: the two birds, the Kiwi
40. Old Bird, thaw again: no gift, no sparks. Frost off, a look over her shoulder up to the King's light, held 1 s, then to him. The look was small in the whole hall: film has her enlarged in a corner.
41. New `told_talk`, `told_wait`: between the thaw and the warm claws she had no picture to speak in.
42. Sleeping bird: breath in the sleep tried in thought and left out, stone is stronger. First: crest floated off the neck, colour came as a straight flag. Crest tied to the nape, colour front slanted and ragged.
43. Kiwi, walk_1 and walk_4: far foot behind and clear. Skid: legs apart, feet planted, body swings over them.
44. Kiwi, run: four pictures between hers (6.4 dots each instead of 12.8); clip loops, because the code runs .66 s and hers ended at .60.
45. Kiwi, new: turn, notice, hurt, dead. First versions had toes under the floor and the glint out of the cell; both mended.
Numbers, Kiwi: run into skid changes .36 of the outline (before .50); heel on the ground at 9.0, 8.1, 8.8, 10.9 (rolls off) over 19 dots of way; skid feet on the same dots from .03 to .58. End of the warning into the run still .63.
46. Skid: ديما's braced legs. My in-between pictures keep her legs dot for dot and move only the body. First try: ribs hung in a black gap over the legs; thigh added, ribs within one dot of hers.
47. Sleeping bird: gold of the wing one step darker. Feather edges: first as outlines, looked like cracks; now flat pale tips with a shadow under them, old creases gone where the colour is, upper rim of the wing stepped.

## Scavenger, stuck
48. Beak held by its tip: it lay along the floor, looked like resting. Now it goes in with a third of its length under the line, 13 degrees steeper, slabs pushed up on both sides, split under it. Solved backwards: the head's place follows from the angle, so the beak cannot slide.
49. Black outline test: the slack pose was too near the walk (both a low hump). Wings stay half open and the body hangs back: now wings up + neck down to the floor = stuck, wings up + neck up = warning, no wings = walk.
50. Three tugs: .24 small, .50 with wings, .82 stamps a foot and pulls twice. End of StuckHurt moved nearer to the middle of them: outline change back into Stuck .13-.40.
51. Death: neck down in one jump (.52); one old picture (`die_5`) put between, now .15 and .45.
52. Stuck, first tenth: two single crumbs were not seen. Now earth stands up on both sides and lumps with a dark rim fly; the neck buckles, then is jerked straight; wings are swept back flat, not up, so it is no warning. Change from the last picture of Bite .33 (before .25 or less). First try left the cell on the right: spout cut narrower.
53. HitDouble: two cuts through each other, gold inside. First size (71 wide, thick) hid his chest and half the bird: now 60, thinner, and hollow from the second picture (45 ms) on.

## Three tiers
54. Cracked flame: made from the great one, drawn smaller, each colour as a surface. At .62 hardly larger than the small one in a blow; .74 still near; now .80.
55. Cracks: single dots looked like confetti on the cloak. Now joined lines: skull, chest up and down, one down the cloak, carried by it. They stay when he burns.
56. Cracked arc: a rim of one dot was lost in grey. Now two to three dots orange, then gold, pale inside. Burning arc: gold inside, orange rim, red where it goes out, no white in it: white is only in his flame.
57. FlameUp in front of him hid his face in `hurt`: now one order behind. FlameDown in one picture did not fit: from flame to chest is -4 to +10 dots sideways by pose. Two parts, each at its own place.
58. BurnAway: first 100 ms nothing, then all gone between 300 and 400. The front moves slower and starts earlier. Charred at once, so the shape is still read.
59. Track: the licks looked like red legs under him. Smaller, and 14 dots behind. The dash lacked its last piece.
60. Embers: died before they fell. Nine, heavier, living to the end.
Grey, strike_1: dots over 230 bright 163 / 57 / 55, fire dots 192 / 308 / 585 (whole / cracked / burning). Weakest pair in grey: cracked and burning in the last thin pictures of the arc.
61. In grey the burning arc was darker than the whole one. Dots over 230 in strike_0: whole 207, burning 52, now 218. White is no longer only in his flame; a dark line still parts flame and arc.
62. Pale Emberfall: orange has the grey of the sand. Dark red rim outside. The cracked arc there keeps only its pale half in grey (sheet left as it is by order).
63. Burning arc ends in embers: six, then five, thrown a little outwards, cut at the floor. Cracked stays a line in the third picture, chips in the fourth.

## The sleeping bird hears him
64. Both players ran past: stone without breath was my choice (42) and it was wrong. She breathes now (ديما).
65. First on the old grey bird. Then ديما's sheet came: not new colours but a new bird. The first three pictures of `stir` are hers with the colour running into them; when the neck rises it is my shape in her soot and umber.
66. Colour from the shoulder to the tail, towards the back: so it starts beside the eye, where one looks. Near wing only; neck and breast wait for the kneel.
67. `stir` in `listen` would throw the head back on her back: `stir_again` instead.
68. In `wake_heard` the glow first crept under the belly for .4 s and nothing was seen: now it starts at the breast.
Outline change: any sleep picture into stir .03-.08, inside stir at most .17 (the head leaves the back), stir into listen .01, any listen picture into a wake at most .05. Weak: between the third and fourth picture of stir her ragged wing turns into my smooth one, under the bright edge.
69. 66 was wrong: with the whole wing lit in `stir` she looked awake already, and the kneel had nothing left to give. Rebuilt on ديما's four keys, untouched dot for dot. Only ember, near feathers, eye and head wake.
70. Between her keys: her own heads and bodies, neck drawn again in her way along a line. Head narrower while it swings round (two pictures of 35 ms).
71. First the head shot over the key by 3 dots: crest cut at the top of the cell. Now it comes from below; `stir_again` ducks instead of stretching.
72. `wake_heard`: behind the colour my shape, before it her key. First a scrap of dark feathers hung over the bright edge, and the head dropped 4 dots when the colour reached it: edge rule changed, my neck raised to hers.
73. Film had her at 1.13. Now 1.
Outline change now: sleep into stir at most .07, sleep into a wake .08, inside stir .15, stir into listen 0, listen into a wake .11. Weak: her crest folds down as the colour passes the shoulder (wake_heard, about 1.0 s); the head swinging round is a little muddled when stopped.

## The Weigher's whole fight
First round, every clip as a strip, then the film near her at 15 a second:
74. Sweep: a hump where the neck leaves the body, and the apron hid the legs. Neck lower than the back, apron blown up, six leg pictures, dark side underneath when she lies flat.
75. Spent looked like the sweep (both long and low). First: bill down, wings down. Still .51 of the outline common with the warning `draw`. Second: body almost on the wicker, both wings spread on it, eye shut: .46, and the bill points down only where he may strike (spent, stuck).
76. The turn was a plank: body 30 % wide in the middle. A sack is round: never under 58 %.
77. Wings that close went through a line of loose dots: the fan is never under 36 degrees now. Crumbs under 7 dots are taken away; none left.
78. Hop was told like the step: wings now back and up, body low, looks AT him. Common outline at .095 s of any two different warnings: at most .51 (squat and hop), draw and pecks .22.
Second round, in the fight:
79. Warnings stood still from .15 to .40 s. Now: sweep scrapes the wicker twice with the hind foot, slides back and ruffles; squat beats and sinks; peck lifts the foot twice.
80. `spent`: three dots of breath cannot be seen from there. Seven up and down now, and the wings go with it.
81. Splinters were lost: same brown as the sky, and they began under her. More, longer, pale and dark ones, from beside her.
82. Irons fell beside the pan when she ended at the rim; she turned her back on him while saying the last words. Both mended.
83. Feet slid 6 dots in the last picture of a peck. Mended. In the sweep they do slide: 24 dots a picture, legs cannot follow that.
84. Shadow was too faint for the first .6 s of her absence: .55 and beating now.
85. His last faults in the film were the scripted man's, not hers: he stood still in the opening of A2 (.47 s in which nobody acted), and thrown up with her at the rim he fell off the pan beside her. He strikes now, and lands on the side that has room.
Numbers, `preview_weigher.py sim`, old (12 s) / new (65 s until she is beaten): longest single picture .58 / .18 s; time she stands in a picture older than .1 s 34 / 0 %; out of the picture 12 / 13 %, at the longest .75 / .85 s; longest time in which nobody moves, strikes or threatens .22 / .22 s. The last two are not better than before: the gain is in how she moves, not in less waiting. The two fights are not equally long.

## Her mind
86. Head back over her shoulder for a gap behind her: as a black shape it vanishes before the wing. She turns instead, in .075 s, and the neck is out by .12.
87. near and far had to differ by more than the bill: near bends down until the bill almost touches her own pan, far is neck and bill in one line, twice as long as before. Common outline at .15 s .65 (wing and body are the same on purpose: both are a Fall), with the hop .42 at most, with any other warning .44 at most.
88. Tap with a claw: the legs are thin and brown, not seen. With the bill: seen, and it is the movement of the end, when she takes the irons off.
89. First irons of the tap were as small as on the belt: lost at full picture. Nearly half as big again in the air, pale rim, longer strap. And they swing on for .77 s over the next clip.
90. His blows turned her white just while she tapped. No white in the count clips.
91. `outwitted` first sank with the whole bill through the pan. Bill stays in the hole, body sinks.
92. Tugs when stuck: wing went from high to under the belt in 60 ms. Smaller way now. Wings in flight stay quick.
93. End: irons are thrown over to the other pan, it sinks, hers rises.
94. The scripted man jumped too early to the high pan and missed it. He waits at the rim until it is less than 9.4 higher.
Numbers: whole fight 77 s until she is beaten, real life 135, he is hit twice (once because he fell for it), 22 strings, three answers. Out of the picture 11 %, longest .85 s; longest single picture .18 s. Nobody acts for .57 s at most, in the strings cut out of the film, where he holds his blows back so that the last answer is seen; before that was added .37 s.

## Small things after that
95. Scavenger's `Stuck` 1.17 -> 1.5: the .33 between second and third tug. Not a hold: it hangs on its beak out of breath, sinks, lifts, its eye finds him, sinks, shoves once in vain. Wings low (.3), so that the big third tug stays the biggest. New pictures put at the end of the sheet, old ones dot for dot the same.
96. كريم's tests 1-3 written as a program (`test_weigher.py`). First run of test 3: 45 of 65 not saved. It was the scripted man: out of the shadow in time, then back in to strike while the landing still hurt (.12 s). He waits for that now: 0 of 106.

## The Weigher, final cut
97. Settled times in: 1.29 / 1.12 / 1.10, still shadow .50. Found on the way: my simulator had counted the still time without the .17 of the fall, so the old films were kinder than the page.
98. He crosses so late that he is in the air when she lands: no throw, he stays over there and she has to choose. In part 2 that gives A2, in part 3 the hop with two sweeps.
99. While he holds back he moves to and fro instead of standing: nobody acts for .20 s at most (was .57).
100. Last answer: three burning blows, the third one ends her.
Numbers, whole fight: 86 s until she is beaten (81.9 s of film with three pairs of strings cut out and 6 s of the old fight), life 135, he is hit twice, 37 blows. Out of the picture 12 %, longest .85 s, in parts 2 and 3 shorter.

## The tongue of fire (burning only)
101. First drawing: one line per blow (down-stroke, up-stroke, the heavy third, up, down), the fire drawn along it. Read well at once; the second picture looked like a fish: round head, little tail. Torn open towards the hand now, two frayed ends. Third and fourth picture were too little after it: longer strokes.
102. Brush: the flames were a row of spears. Coloured layer by layer over all of them, uneven heights, less lean.
103. In the film, first look: the tongue lay under the foe and seemed to stop at him. Over the foes now, so it is seen to go through. Lines moved 1-3 dots, so that the picture lies round the middle of the hit box.
104. Second look, blade and tongue together: for .09 s of pause the struck bird was gone under arc, HitHot, embers and tongue. When the blade strikes, the tongue goes under the foe, and the HitHot embers are gone for good. The bird is there again.
105. World or hero: it stays in the world. Running (13.8) he walks into its root just as that burns away; falling, the arc sinks away from it or into it, both look thrown. Not tried the other way in a film; it would sweep over foes whom it does not hurt.

## The Weigher's eye (after round 7)
106. Where can an eye lie that he does not stand on? Not in the shadow strip, 8 dots high. On the front of the pan under it: 62 dots wide, 24 high, nothing ever passes before it.
107. First drawing: a cat's eye, slit pupil. Not hers. Flat heavy brow that cuts the eye off above, round pupil, a point when she aims. Pupil further out, so that left and right are told by where the bright part is.
108. First film: at the landing the eye shut and opened again .1 s later to be fooled. Now it stays open under her until it is known.
109. The shadow over the gap jumped from pan to pan. Long thin eye, three pale copies, height runs along.
110. Net: first in pieces of 24 dots, would have torn. Column by column, as the game draws it. The camera of the film sits 3.2 lower so that the net is in the picture.
111. Found by the tests: the sunken pan of part 3 is lower than the line for "in the net". He hung in the air over the net in my picture: the net is a curve for him too now.
112. Second look: cuts between the cases trimmed, so that no new string begins in them; he crosses without falling into the net.

## The Weigher's eye, كريم's answers
113. Net: no Fall, no trembling, its formula gone. It throws and breaks the heal, so nothing is drawn for it, and the film's camera is the game's again.
114. Cross to the middle of the other pan, rim answer to the other side. First test: who stood still was hit every time at the rim (25 of 25). She chose the side at `leave`, he was still running, the shadow was stopped short and came down on him. Now chosen at .30, as the shadow leaves him, and the pupil follows until then: 0 of 198. At .15, .20, .25 it was still 33, 29, 8 hits in the worst case.
115. My man walked back into the landing box to strike and was caught. He waits out the .12 s now: the old rule, not a new one.
116. Film anew, 24 s: the rim as a fourth case. Cuts begin just before the counted landing, so that one sees the clangs and then the eye.
117. Before .30 she cannot know his side: of looking ahead and looking up, up reads better (`ahead` looks at the player, `up` at him). `up_0` at the end of the sheet; only the 3 x 9 frames of it changed in the film.

## The tongue in the game, seen on real screens
118. Striking down a gap of 8 dots: 6 of them are mine, the places said "foot point" but not how high his transform lies above it (13, not 19). Written down from the transform too.

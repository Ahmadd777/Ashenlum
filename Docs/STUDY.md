# What we have learned, and where from

Started 2026-12-24, after Ahmad played the new first region and could not tell what to press, where the enemies came from, or
what the story was. **Nothing is built until this study and the full plan that comes out of it are finished.** We take methods, never
pictures, places or words. Each line says whether it was *seen* (watched with `Tools/watch/watch.js`: picture and sound together),
*read* (a transcript or an article) or is *our own* conclusion.

How we watch: the browser plays the video, the script lays out pictures with the sound drawn under them. It shows when a sound comes, how
loud and how high. It cannot tell whether music is beautiful: that stays with Ahmad and with real players.

## 1. The first two and a half minutes of Hollow Knight (seen, a longplay, seconds of the video)

| Time | What is on screen | What is heard |
| --- | --- | --- |
| 0-15 | Title, one still picture, five words to choose from | Low music |
| 28-53 | Black. A poem of four lines, one line at a time, signed with a name | Wind, nearly silent |
| 57-66 | Very close, very dark: chains, a cloth, a head hanging down. You cannot tell what it is | Slow rise |
| 67-77 | An eye lights up from inside. Two eyes. A burst | The music opens; the loudest moment so far |
| 78-83 | A sealed egg with three masks. It goes dark | One hit, then it dies away |
| 84-90 | **Six seconds of black** | Almost nothing |
| 91-102 | Blurred lights that come into focus: a small town at night | Wind, two single bells |
| 103-122 | A lantern. Feet walking. The face. The weapon on the back. He stands on a cliff and jumps | Quiet |
| 128-131 | The same fall, now in the game itself. He lands | A heavy thump, the loudest sound since the eye |
| 132-137 | Birds scatter. **Five seconds with no words, no bars and no enemy** | Echo dying |
| 138 | He strikes the first barrier. The health bar appears with the first strike | The strike |
| 139-146 | Two more barriers of the same kind | Each strike the same clear sound |
| 148 | The first enemy, alone, on flat ground, walking slowly, seen before it arrives. Two strikes | A strike, a splash of orange |

What it does (our own):
1. Two short films, 27 and 31 seconds. The first is a question (what is chained in there?), the second shows who you are and what you carry.
   Neither explains anything. The shots are still pictures that move slowly; no faces talk. This is within our reach.
2. The film ends in the same movement the game begins with: he jumps in the film and lands in the game.
3. Order: you are safe, you move, you strike a thing, you strike it twice more, and only then something alive.
4. An enemy is never a surprise the first time. It stands or walks in view, alone, with room around it.
5. Silence is used as much as sound.

## 2. Why nobody understands our first room (our own, from the code)

- **The keys are never shown.** `ControlsHint` switches itself off for good when the player is 9 units away. In Emberfall he starts at
  height 30 and the hint hangs at height 7, so it is gone before he lands. Claude saw it missing in a test picture and did not say so.
- The only words in the region are "Give light (25)". Nothing says what light is, what it costs, or why anyone would.
- **The first second shows a mistake.** The far spires in the shaft end in a straight cut line in the middle of the air (recording, second 8).
- **Living and dead things look the same.** On the road stand white bird skulls and white flowers that do nothing, and black kiwis on black
  grass that hurt. The brightest things on the ground are decoration, the enemy is the darkest. This is where "the enemies come from nowhere" comes from.
- The hero is black on black grass, and black mounds are drawn over his feet.
- The only key on the screen is M for the map, from the first second, before there is anything to look for.
- The health bar, the diamond and the two small circles are there from the first second and nothing says what they are.
- After landing nothing happens for as long as you stand still: 14 seconds in the recording with no sound but the music, no movement that calls you.
- The main menu gave no sound at all in the recording (0.0 for four seconds) although a track for it exists. To check: a fault, or the recording?
- He met the first kiwi at second 25 and lost 15 health to it. The test script walked into it; a new player would too.

How we test from now on: his saves are copied aside first (`Tools/watch/saves.sh keep`, `back`). A test deleted his own game once.

## 3. Teaching the player

**Half-Life 2's invisible tutorial (read, Game Maker's Toolkit, MMggqenxuZc)**
- Show the rule, then hand over the tool, then the problem walks in. Ten seconds, no words.
- Almost every enemy is first seen from a safe place: behind a fence, behind glass, or with its back to you. You see what it does to
  something else before it does it to you.
- The same puzzle comes back with one thing added. Never two new things together.
- Where a character does explain, it happens inside the world, in a place where you can try it at once.

**How I got my mom to play through Plants vs. Zombies (read, George Fan, GDC 2012, fbzhHSexzpY)**
- Nobody enjoys minute 30 if they do not get through the first five.
- Doing beats reading. Once is often enough: the player does it, sees the result, knows it.
- Ask of every lesson: does he need this now? The shovel came at level 5, money at level 10, the shop at level 25. Patience for being taught grows
  with the time already spent in the game.
- Give a new thing its own easy level, then the same thing mixed with the old ones, harder.
- No more than about eight words on the screen. One sentence gets read, four get read by nobody.
- Never stop the game to say something. Words painted on the wall of the level, right where they are needed, leave the screen by themselves.
- Help appears only for the player who is getting it wrong.
- Best of all is a rule of the game that makes the right move the natural one: he made the sunflower the only thing you can afford at the start.

## 4. Fighting and bosses

**Why the Mantis Lords fight works (read, -AIbUkJoi0U)**
- A boss starts long before the fight: other characters warn you, its people fight you first, its hall shows it in the background. A boss that
  comes from nowhere has to be memorable by its fight alone, and few are.
- The road to it is an exam in the skill it asks for (there: keep moving, use the new climb).
- You start the fight yourself. That single choice makes you feel brave, and lets you come back later if it is too hard.
- Few attacks, each with its own answer, its own timing and a clear opening. First phase: one enemy, three moves. Second phase: two of them
  with the same three moves. Harder without one new thing to learn.
- The reward has three parts: a thing in your hand, a new road, and **the world treats you differently afterwards**. The third is what people remember.

**How Hollow Knight does so much with one sword (read, JyVP577gIoY)**
- Four directions, one button. The depth comes from where enemies stand, where you land, and the push you get from your own strike.
- Hitting fills what heals you, so low health pushes you forward instead of into a corner.
- Every way of moving is also a way of fighting. An ability that only opens doors is half an ability.

What this means for Ashenlum (our own): our hook, stronger when closer to death, already answers "why go forward when hurt". But
nothing in the game says so, and the first time a player could notice it is by accident. It has to be the first big thing we teach.

## 5. Why anyone would play, stay and pay

**Your Game Must Do These 2 Things (read, Indie Game Clinic, rTxKsBclbxk)**
- *Appeal* makes someone click, *engagement* makes them stay. A game needs both and they fail separately.
- A good action game is a handful of toys tied together with goals. If swinging the sword in an empty room is not fun, no level saves it.
- The two commonest faults: a row of challenges with no decisions in it, and **a beautiful place with nothing to do in it**.
  (Ours: Emberfall today is the second one, and the older regions are the first.)
- Do not make ten weapons before one feels good. Make one small piece complete and very good before making any more of the game.
- Look for the word "but": you want this, but it costs you that. No "but", no decision.
- Appeal comes from a mix nobody else has, and from things outside games. "Hollow Knight, but birds" is a description, not an appeal.

**55,000 refunds of a game with 90% good reviews (read, 7lhasLGrVHw; one man's opinion, weak source)**
- A fifth of the buyers gave it back, many after finishing it inside two hours. Steam takes a game back within 14 days if it was played less than
  two hours. So for us the first two hours are the shop window, and they must end on a wish for more.

**Refunds in numbers (read, GameDiscoverCo's survey, through a search summary; not checked at the source)**
- The middle Steam game gets about 9.5% of its copies back. No figure for metroidvanias was found. Another site says a slow opening
  makes it worse for them, without showing how it knows.

**Attacks you can read (read, Mike Stout, gamedeveloper.com)**
- Every enemy asks two questions: can you avoid me, can you hit me. If the player cannot tell which question is being asked, it is not hard, it is broken.
- Before the blow a pause with a picture and a sound. Difficulty comes from several clear questions at once, never from one unclear one.

## 6. How such games are really made

**When we made Hollow Knight (read, MCV/Develop 2018)**
- Four people. The hero is the simplest shape that says "bug" and "knight", because he is drawn a thousand times; a cloak hides the arms.
- "The drawing part of the game is the least of really making it." Putting the game together is what takes the time.
- What they wanted: a world that keeps turning out larger than you thought, full of odd moments, and a journey each player feels was his own.
- Their advice to others: do not worry about the genre or a brand new mechanic. Make a place *you* want to explore and fill it with surprises.

**Valve's secret weapon (read, Mark Brown)**
- Watch a person play, say nothing, change the game, do it again next week. They started with Portal after one week and half a room.
- Test ugly. Art made before the test is art thrown away. Portal's clean white walls exist because testers could not see what mattered in the cluttered rooms.
- Testers of Portal said "nice tutorial, when does the game start?" The answer was a character who pushes back at you. **A game needs someone who wants
  something from you.** (Ashenlum has nobody: no voice, no enemy with a name, until the first boss.)
- "Players don't learn when stressed." "Players don't look up." (Our first exit is up.)
- What people do counts, not what they say, and never the solutions they offer. The people who built the room must watch.
- Half-Life was thrown away two months before its release and built again, because it was a set of parts that did not work together. That is where we are.

**A boss fight by the clock (seen, Mantis Lords, VG3h6uVtWyY, a picture every tenth of a second)**

| Blow | She appears and holds the pose | The blow itself | Open to be hit |
| --- | --- | --- | --- |
| Lance dash (twice measured) | 0.65-0.7 s, low, at the wall, lance pointing where it will go | 0.45-0.5 s across the hall | 0.45 s and more, standing at the other wall |
| Drop from above (three times) | 0.45-0.6 s hanging in the air over you | 0.1 s | 0.6 s and more, lance stuck in the floor |
| Thrown ring | 0.85 s hanging on the wall | about 2 s, there and back | the whole time, if you can reach her |

- After each blow she is **gone** for about half a second. One round is close to two seconds: pose, blow, opening, nothing. That empty half
  second is where you breathe, and it is why a fast fight does not feel like a mess.
- She holds one still picture before the blow. It is the stillness that you read, not the movement.
- Every pose has its own place: low at the wall, above you, high on the wall. You know the blow from *where* she is, before you see what she does.
- The way in (seconds 4-17) is a drop through several ledges with no enemy. Then the hall, wide and lit, three thrones, music low. You press a key
  to challenge. Bars fall, dust, one loud sound, her name small in the corner, three seconds of nothing, first blow.
- Ours, for comparison (values in the prefabs and scripts): the first kiwi and pigeon warn for 0.4 s, the harpy 0.45, the Secretary Bird 0.4 (0.56 in
  its first phase), the Mire Mother 0.75, the Matriarch 0.75, the Mirror Knight 0.55-0.65. **Our first enemies warn for less time than a boss from
  the middle of Hollow Knight.** The easy ones should warn longest.

## 7. The first three minutes of Silksong (seen, bwHA3Y9L2Ws)

| Time | What is on screen | What is heard |
| --- | --- | --- |
| 9-13 | Black | **Complete silence, four seconds** |
| 14-38 | A poem again, line by line, a deep pulse under each new line | Pulse every 3 seconds |
| 41-71 | A white light coming down a tunnel. A staff. Veiled figures around a cage. Inside: her, tied up. Her needle, out of reach | Slow rise |
| 73-91 | The caravan crosses four landscapes, black shapes against a dim sky, each for 2-3 seconds | Music walks along |
| 92-99 | A small white thing lands on the staff. It bursts into light | Quiet, then the burst |
| 100-109 | Her face lifts. White threads cut everything | Rising |
| 110-117 | The cage falls. She falls. Black | The loudest point, then it dies |
| 118-135 | Black, silence. "Act 1". A second hit: the name of the land | Two hits, each into silence |
| 139-147 | The game itself: a green clearing, and she lies on the ground. **Nothing happens until you press** | Birds, almost nothing |
| 147-150 | Each press makes her stir, with a sound. The third gets her up | One clear sound for each press |
| 156-158 | The first thing she does is mend herself: the one thing this game has that the last one did not | The biggest sound in the scene |
| 160-168 | A black wall that turns out to be a hidden room, seconds from the start | A chime |
| 176-184 | A gate she has to cut through. Then a wide view and the name of the place | The name comes with its own music |

What it does (our own):
1. The film shows a *wrong done to you* and *what you can do* (thread), without a word. When you wake up you want something.
2. The first press is the first lesson, and it cannot be missed, because nothing else on the screen can happen.
3. The very first skill taught is the game's own idea, not jumping. For us that is the light: giving it away and burning brighter when low.
4. The first secret is within a minute, so you learn to look at walls for the rest of the game.
5. The film is about 25 shots of 2-4 seconds. Nearly all are one drawing with one thing moving in it. That can be made.

## 8. Story, films and music

**Ori and the Will of the Wisps: narrative design (read, first half, GDC, _lRPx6BFtZw)**
- One small scene of 15 seconds, no words: four figures in a row, each does *one* clear thing, in order, left to right. By the end you know who they
  are, what one of them wants, and where to go next. Every action tells something new or it is cut.
- Directions mean something for the whole game: right is forward and unknown, left is back, home, the past.
- Light follows feeling: brighter as they get happier, dark when it turns dangerous.
- One tiny gesture can carry a bond: the small owl attacks the giant without a moment's doubt, though she can do nothing.
- They sketched every scene on paper first and showed it to others, and the others' ideas were often the ones that stayed.
- The big event in the middle was too dark; players lost the will to go on. They learned that from testers, two and a half years late.

**Storytelling through music in Hollow Knight (read, 8-bit Music Theory, f2NEvQb2OeA)**
- One short tune belongs to one person. It comes back in his wife's room, slower and brighter, in his palace, long and heavy, and hidden inside
  his daughter's fight. Those who notice learn something nobody says.
- Under a region the music never does anything that pulls you out of the mood; it varies the notes and keeps the rhythm.
- For us: one tune for the light, five or six notes. Alone in the first film, whole at the first hearth, broken in the King's fight.

## 9. What a company does that one tired pair of hands forgets (our own)

Every failure so far has the same shape: the one who built it was the one who said it was good.
1. The person who builds never signs off. Someone who has not seen the plan plays it cold and writes what he understood.
2. Order, every time: one sentence of what the player should learn or feel, grey blocks, cold test, change, cold test, then pictures and sound, cold test.
3. A picture is not a test and a walking script is not a player. The cold player has only the pictures, the sounds and the keys.
4. One small piece finished to the end (the first ten minutes) before any other piece is touched.
5. A fault seen is a fault told, the same hour.

## 10. The first cold player (2026-12-24, an agent that saw only pictures and chose keys, 16 of 30 turns)

What he thought the game was: "a small feathered thing with a huge sword ... giving up some of my top bar to plants, which turns the grey into colour, but nothing told me where to go or why."
Would he go on? A little. Would he pay 12 dollars? **No.**

- **The best moment was giving**: grey turned orange and the eyes of the hero lit up. It was also an accident: he pressed E out of curiosity, did not know that "light" was his bar, and did not know what he got for it.
- He did not know whether he was falling or flying at the start, and there was nothing to do for three turns.
- A bright bud on a mound hangs over the health bar and looks like part of the display. Straight pale bands and hard square edges of the light show in the background (pictures 007, 008).
- The diamond, the small circle, the "1" and the "5" with a star: never understood. Nor pots, sprouts, crowned skull, "Teleport", "Loadout".
- He killed the first kiwi before it ever struck. It taught him nothing.
- The rest menu opens in the most beautiful second of the region, covers it, and shows no keys.
- He was in the menu for the last five turns, but that is our tool: his hands had no mouse. The two times he "held right and did not move" are the tool as well (its clock jumped after a pause). Both are corrected, and checked in the running game, in
  `Hands.cs`; neither counts against the game.
- He missed from our own list: enemies out of nowhere. He met only one. Ahmad met more, later on the road.

## 11. Films in games (2026-12-24)

**Gris, opening (seen with sound, 2g9_d713gJo).** No words. 0-13 s is *one* shot: a stone hand, the camera only creeps closer. Then a face (4 s), the mouth (7 s), feet (3 s), and wide again.
Shots get shorter until the hand breaks (1-2 s each, 38-67). Then the break, and one single shot of falling that lasts a minute, in which she gets smaller and smaller until she is a dot. White, one note, the first step.
- Wide says where, close says who. They take turns. After every close one we know again where we are.
- What she loses (her voice) is shown by hands at a throat, not by a sentence.

**Ori, prologue (skimmed, wabStOmmzMI).** Ten minutes, filmed in the game's own side view, so nobody can say where film ends and game begins. The same cave three times: warm and full, then empty, then dark.
The colour tells the time: blue night, yellow summer, brown hunger, blue again. The title comes at 9:54, after the loss.

**Hollow Knight, every film in the game (skimmed, 6M8UjgOjMlA).** All of them together: 8 minutes 28. Three of them are the same film with one thing changed. The endings share most of their shots.
Close-ups of eyes carry the feeling. Many shots are one drawing in a black frame. That is what two people could draw.

**Cutting (Every Frame a Painting 3Q3eITC01Fg; animatic timing O2Sk2vLvlDI).** The eyes tell the feeling: show the eye, then what it looks at. A feeling needs time *after* the event, twice as long as the way up to it.
Fast action 0.25-0.5 s a shot, a reaction 1-2 s, a new place 2-4 s. A drawing that stands still always feels too long to its maker; it stands for a movement, so do not cut it.

**Unity (Timeline talk by Unity, gsEe0_o_934, first part).** A video file does not grow with the screen and costs space; a film inside the engine does neither. Timeline is good for what always runs the same, because you can drag through it.
A signal at its end gives control back to the player. Small scenes between birds need no Timeline: a line of talk, a call, wait for it, next line.

**What I found out by making ours** (`film.html` in `Docs/concept`, 14 shots, 65 s, sound written against the same seconds):
- Give the one the film is about a mark nobody else has. Three tall feathers. The same three feathers are his crown later, and nobody has to be told who that is.
- The same tree in the same place on the screen, three times: green, fading, dead. The picture explains itself by comparison.
- Every picture as a function of the second. Then the film can be laid out on one sheet and judged (`Tools/watch/filmsheet.sh`), and nothing depends on luck.
- Play it to the end in the real thing before showing it. The sheet was perfect and the player was black: it asked for a picture 0.15 s before the first one.
- What the maker means is not what is seen. We had written "he is afraid"; the first viewer saw "plain greed or envy". A feeling has to have a cause on the screen: the dark has to come for him.
- Three different birds had head feathers, so the mark that should have told him apart told nothing. A mark belongs to one.
- "Who does it to whom" belongs in one wide picture. Close-ups of hands alone were read as a flame growing wings.
- The cold viewers are not fully cold: the project's own notes come with their session. They say so in their reports; count only what they tie to a second of the film.

## 12. The film nobody understood, and manga (2026-12-25)

**What happened.** Two Claude viewers retold the wordless film almost completely. Ahmad, the first real person, wrote that he understood nothing. The viewers were given a sheet of stills and told to interpret; that is a task, and they are good at it.
A player does not interpret, he waits to be told. **From now on a Claude viewer can only find faults. It can never prove that something is clear.** Only people can.
- "No words" is a style for makers who have a hundred drawings for one feeling. With fourteen we have to say it.
- Say it in this order: who lives here, what is good, who breaks it, what it costs, who are you, what do you do now.
- Our player may read English as a third language: one short sentence for each panel, words from the first year of school, no name that is not needed.

**Manga (6 rules, iOshrMPg_S0; effects, 1eH9VRHbeqE; search: clipstudio.net/how-to-draw/archives/160963, globalcomix.com/news/details/260).**
- Few panels: fewer and larger means slower and stronger. One panel on each page is the big one and holds what matters. A single picture on a page is a shout.
- One idea in a panel. The line from balloon to balloon is the way the eye goes: corner first, answer lower down. We read left to right, because the words are English.
- Stay on one side of two characters. The one who looks right goes on looking right.
- Silence is a panel too. The last panel of a page asks, the first of the next one answers.
- Lines that run to one point start thick at the edge and thin out before the thing that matters; they come in bundles and are not all equally long. Grey is made of dots. A sound is drawn, not written.

**Games.** Gravity Rush (skimmed, w4aC5F3yq_0) tells its talking scenes as comic pages: one panel fills most of the screen, its neighbours look in from the edges, a small sign in the corner waits for the button. Big moments are played in the engine.
inFamous (making of, WplrwsW0UzE): rough words, sketches, a rough voice, all on one timeline; drawings only after that works; painted in layers, moved a little in depth.

**Found out by making it.**
- One colour does more than twenty. With fire alone in colour, the theft needs no explanation: the page goes grey.
- Showing page 1 again, dead, in the same three frames says more than any sentence about the disaster.
- A black bird on black needs a white edge drawn round it. A black brow must stay on the head, or it floats as a bar.
- The reader who looked for faults found: hero and thief looked alike (now one has a flame, the other feathers); "go out" next to "got out"; "it" for two different things; names in speech balloons, as if the birds said them; a tree that was a cloud; an eye alone, and nobody knew whose.
- A finished panel stands still. Only the newest one moves, and that also halves the cost.
- Letters drawn with the same pen look the same on every machine and cost no licence.

## 13. Dark: how Souls and Resident Evil sound, and how a dark picture stays readable (2026-12-25)

Ahmad called our sounds strange and wanted everything dark. Measured from recordings, not copied.

| | What was measured | What we had |
| --- | --- | --- |
| A blow in Souls | 60-90 % of it at 30-90 Hz, 10 dB down only after 0.5-2 s | short clicks around 1-3 kHz |
| Elden Ring, death | a boom at 47-82 Hz, then a dark chord at 300-420 Hz, nothing over 1 kHz, about 7 s | a falling whistle |
| Resident Evil 7, a house | half of the air at 120-250 Hz, one sudden creak every 10-15 s | an even hiss with chirps |
| Walking around | almost no music | a tune that never stopped |

- Strange means: too high, too clean, too short, and musical where a thing should make the sound.
- Fear is the quiet before. A loop that never rests takes the weight from every boss.

**Dark pictures.**
- Turning the lights down makes mud: everything grey, nothing seen. Dark that can be read is *black with a few sharp lights*. The number of greys goes down, the contrast goes up.
- The first try hid the ways out completely. What the player looks for has to be the brightest thing after himself. Each way out now burns in the colour of the region behind it.
- Look at every region, not at the prettiest one. The same setting made one hall white and the shop black.

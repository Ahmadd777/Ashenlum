# Boss fights: what the good games do, and why ours feel alike

Ahmad, 2026-12-26: he feels a likeness between our boss fights. Go through the boss fights of Hollow Knight and
others and learn from them: how hard, how designed, and how the place of the fight itself is made.
No new boss is built before section 4 is filled in.

## 1. Our own six, side by side (read from the code, 2026-12-26)

| | Weigher | First Gardener | Lamp Eater | Waker | Matriarch | Librarian |
|---|---|---|---|---|---|---|
| Stuck, and then he may hit | bill in the wicker | shears in the sleeper | beak in the paving | beak in the floor | hook in the floor | bill, when it misses |
| Something to strike back | weights | seeds | lamps | coals | kites | - |
| One low sweep to jump | Scoop | Low | Skim | (fires of Leap) | Swoop | low quills |
| Comes down on him from above | Drop | - | Leap | Leap | (kites) | quills from above |
| Who | one big bird | one big bird | one big bird | one big bird | one big bird | one big bird |
| Room | level, closed, still camera | same | same | same | same | same |
| Course | intro 2 s, 3 parts at 68 % and 34 % | same | same | same | same | same |
| Life (raw) | 84 | 180 | 170 | 230 | 300 | 380 |

**So he is right, and it is not the drawing.** Six pictures, one fight: wait, jump the low one, let it get stuck, hit,
strike the thrown thing back. The toy of the region changes the move, never what he DOES.
Cause in the code: `RegionBoss` gives every one of them the same loop (pick a move, do it, rest), the same three parts at the
same marks, the same two seconds at the start, one body, level ground between two walls.

## 2. Hollow Knight, fight by fight

Source: the behaviour section of each boss's page on hollowknight.wiki, read 2026-12-26 (tool `boss()`/`brief()` typed into the page).
"Does" is what the PLAYER does there. Last column is what I conclude, not what the page says.

| Fight | What it is | The place | Does, in one word |
|---|---|---|---|
| Gruz Mother | asleep until he strikes her; bounces floor to ceiling; dying she bursts into 7-8 small ones | small closed room | get out of the way of a bouncing thing, then clear up |
| False Knight | armour takes the blows, the maggot inside takes the wound; three staggers are the three parts; barrels fall more each time | hall with a ceiling that drops things; floor breaks at the end | break it open, then hurry |
| Vengefly King | swoops in a U, calls small ones up to ten times | open cave | keep the crowd small |
| Massive Moss Charger | a bush that charges; he may walk away | the road itself, no doors | choose to fight at all |
| Hornet Protector | as small and quick as he; four moves; stagger only after 11 blows or 6 in a row | bare round room | duel: wait for her opening |
| Brooding Mawlek | rooted to its spot, spits to the side he stands on | one step in the middle | get close under the rain |
| Mantis Lords | sit on thrones and wait till HE asks; one, then two at once; never stuck, each blow is answered in the moment after it | cage over spikes, walls they hang from | learn a dance, then dance it doubled |
| Soul Master | teleports, homing orb; pretends to die, breaks the floor, second fight below | the floor gives way in the middle of the fight | do not believe it is over |
| Dung Defender | laughs; balls bounce about by themselves; dives under the floor | sand floor he swims in | read bouncing balls |
| Broken Vessel | his own shape, his own moves | plain | fight himself |
| Flukemarm | cannot move at all; only bears children, 6 at most; he may leave | ledges round a hanging mother | race: kill faster than she bears |
| Crystal Guardian | thin line first, then the beam | narrow room of ledges | stand where no line lies |
| Watcher Knights | six, two at a time, next wakes when one falls; one can be killed before by dropping the lamp on it | hall of sleeping armour | order: whom first |
| Collector | drops jars, each a common creature | tower top | crowd again, but he does not know which |
| Uumuu | cannot be hurt; a friend cuts it open for a moment | pool of acid, small platforms | survive until the friend comes |
| Nosk | wears his own face and leads him down; runs across the whole room | a middle ledge under which he is safe | know the safe place |
| Traitor Lord | very fast and strong; a friend may fight with him | overgrown hall | brave it |
| Hollow Knight | wounds himself in the last part, attacks grow weaker and sadder | chains break at the start | pity |
| Radiance | light over everything, floor becomes platforms, then a climb, then a last ledge | the place is taken from him piece by piece | keep standing room |
| Grimm | bows; whoever bows back is let up first; strike him while he bows and he is angry; small answers to every move | stage with curtains | dance to music |
| Warrior dreams (7) | EACH HAS ONE ATTACK ONLY: rings with gaps, a scythe that bounces, spears in a ring when hit, a shield that turns, a ball one keeps in the air, ghosts that glide, nails that fly and return | small ledge out in the open | one question asked well |
| Zote | cannot hurt him at all | arena with an audience | laugh |
| God Tamer | rider and beast, only the beast counts | arena | whom to strike |
| Oblobbles | two; when one dies the other heals and rages | arena, in the air | how to share the blows |
| Sheo | colour of the brush says the blow | painter's room | read colour |

What I take from it:

1. **They do NOT get stuck.** Of about 45 only a handful have a moment of being stuck. Openings are of at least seven kinds:
   the half second after a blow (Mantis Lords, Hornet), a stagger he EARNS by many blows (Hornet 11, or 6 in a row), a shell that breaks (False
   Knight), a helper (Uumuu), always open but guarded by a crowd (Flukemarm, Collector), open while it charges up (Radiance), open all the time and only hard to reach (No Eyes, Marmu).
2. **The warrior dreams prove that one attack is enough** if the question is good. Seven fights, seven single moves, none alike.
3. **How many**: one, one that becomes two, six in turn, two that share a life, rider and beast, a mother and her children. Ours: always one.
4. **The start is a story**: asleep till struck; on a throne till asked; bowing; a corpse that gets up; his own face walking ahead. Ours: walks in, cries, bar appears.
5. **The end is a story**: bursts into children, floor breaks, pretends to be dead, kills itself, gives a bow. Ours: dies.
6. **The place changes with difficulty, not only the numbers.** For the hard versions the makers took the floor away (Gorb, Xero, Markoth, Gruz Mother),
   put thorns round it (Marmu, No Eyes) or made it wider (Traitor Lord, Crystal Guardian). The same moves on other ground are another fight.
7. **Leaving is allowed** in some (Flukemarm, Moss Charger). Not every fight has walls that shut.

## 3. Silksong, fight by fight (same source, 45 pages, 2026-12-26)

| Fight | The place is... | What is new about it |
|---|---|---|
| Moss Mother | ceiling that drops grubs or stone when she butts it | the second time a second one joins at half life |
| Bell Beast | floor she lives under | dust shows where she comes up; never twice more from the same side |
| Lace | wide bridge, bare | she parries: hitting at the wrong moment is punished |
| Fourth Chorus | rows of small platforms over lava, a giant behind | body does no harm, only the hands; one hand's blow sinks his platforms; only the head can be hit |
| Skull Tyrant | den | lies still until his skull is struck; next time he drops from the ceiling instead |
| Sister Splinter | hanging from the ceiling | her thorn walls cut the room up; her own blows break them |
| Widow | room of bells | pulls the room down on him |
| Great Conchflies | burrows on all four sides | two, one bait and one blow |
| Last Judge | gate | her first throw kills the pilgrims standing there: the weapon is introduced by what it does to others |
| Moorwing | platforms she breaks for good | room gets poorer; a friend may help |
| Phantom | organ hall with pipes of steam | fog hides her |
| Broodmother | pit | waves first; slime that holds him fast, no damage |
| Cogwork Dancers | bare round floor | TWO, ON A BEAT; a line of light shows each path; when one dies the other dances alone, slower and sad |
| Lugoli | kitchen, he rings the gong himself | he starts it |
| Father of the Flame | shaft without walls to climb, four lanterns high up | the boss is a climb: strike four lanterns, stepping from pouch to pouch |
| Signis and Gron | two streams of lava are the walls | second brother later, other weapon |
| Groal | ledges over poison | a third of the floor is unusable. The most hated fight of the game (see difficulty) |
| Grand Mother Silk | she floats behind, high | blades only; needle walls with gaps |
| Trobbio | a stage with trapdoors, spotlights, fireworks | the show is the warning: the light follows him even under the floor |
| Voltvyrm | three holes in the ceiling | which hole? then patterns of columns |
| Unravelled | dark pit, brighter with each wave | light as reward |
| Bell Eater | HER BODY is the walls and floor of the ring | hit head or tail, whichever shows |
| Nyleth | walls full of thorns wherever she clings; thorn pits; floor breaks under him at the start | walls are hers |
| Zango | a poor sick man who heals himself all the time | keep hitting or it was for nothing |
| Lost Lace | floor is void, she swims in it | old duel on new ground |
| Seth | sits; starts only if he talks, challenges, or passes | shield that is also thrown |
| Garmond, Shakra | friendly bouts | a fight without death |
| Abersham, Blueblood | flee at 30 % and are met again at home | one enemy, two places |
| Pinstress, Watcher | come only when called or woken with music | he goes to them |

Counted from both games: about 90 fights. **One big creature on a level floor between two walls, that gets stuck so he can hit it, is a handful. All six of ours are that.**
Seven things they vary, and we never do: how many, how big (as small as he / as big as the room), what it stands on, what is hit (all of it, the head, the
lanterns, the child inside), when it is open, how it starts, how it ends.

### Seen, not only read (pictures from 45 % into every fight; tool `Tools/watch/places.js`, 2026-12-26)

Hollow Knight SE7kje3z9c8 (32 fights), Silksong 7cs48ezTz1M (36 looked at), Ori 2 DvuB8cImPIg (9, four pictures each).

- **Correction of section 1:** a level closed floor is common in Hollow Knight as well (about 20 of 32). So the level floor alone is not our fault. What is done on it is.
- Every place has ONE big shape one would know it by, and nothing else competes: window hall (Soul Master), three thrones (Mantis Lords), audience (arena), floating
  iron platforms over green (Uumuu), a step in the middle (Nosk), hanging ledges (Flukemarm); ribs standing out of the floor (Skull Tyrant), an iron bridge over fire (Lace),
  a face as big as the room (Fourth Chorus), walls of lava (Signis and Gron), a stage (Trobbio), black with one round of light (First Sinner), clouds and a skyline (Pinstress).
- One colour per fight, and the hero is the lightest thing in it until something strikes. In a strike the whole middle goes white for a moment.
- **Ori 2: three of nine "bosses" are no fight at all but an escape** (watermill, avalanche, ruins), and a fourth (Mora) breaks its fight in the middle with a chase. Kwolok goes from the bank to under the water: same enemy, other way of moving.
- Length when played without a fault (chapter marks): Hollow Knight mostly 45-110 s, longest Radiance 225 s. Silksong mostly 50-110 s, longest First Sinner 206 s.

### Two teachers

- Itay Keren, talk "Boss Up" (GDC 2018; read in the Chinese translation on gcores.com): a boss is a reward, a high point, a joint in the story and a test. The place is cut to the boss, not the other
  way round: small and open to make him attack, posts to hide behind when the boss is too quick to see, terrain that changes in the second part. Give more than one way to win. After the win no new task: it spoils it (he regrets doing that himself).
- Mike Stout, "Boss Battle Design and Structure" (gamedeveloper.com, 2010): first list the SKILLS to test, then attacks that test each, only then how they look. Decide how the boss defends himself. A boss is a test and a story with a beginning, a middle and an end.
  We did it the other way round: picture first, then moves. That is how six pictures got one test.

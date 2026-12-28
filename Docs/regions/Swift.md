# The Swift's Road and the Swift (asked for on 2026-12-27, plan of 2026-12-28)

Ahmad: streamers try many games. Give them something that stops them: a parkour that is extremely hard, a boss that is extremely hard, the thing people dare each other to do and cut clips from.
Neither is on the way to the end of the game. Whoever does not want it never has to.

A real swift stays in the air for months and hardly ever lands. **He has never touched the ground. He is the fastest thing in the game, and whoever beats him sees him land, once.**

## 1. The Road (parkour, about three minutes without a mistake, hours with them)
- **Where:** a crack in the Tied Sky that everybody passes and sees: a long needle of a tower with one red feather at the top. It can be entered from the first visit on. A sign: `NOBODY LANDS HERE.`
- **The rule of this place, and of the game: he is at one point of life from the door on.** So he is as strong and quick as he can be (Flare Dash, longest arc), and everything ends it. No fight, no luck, no waiting.
- **A fall costs seconds:** he is back at the last perch in under half a second, no black picture, no sound but one feather.
- **His own feathers stay where he fell.** After an hour the tower is full of them. That is the picture people will share, and it also shows where the hard place is.
- Four stretches, one perch between them. Each teaches one thing in its first five seconds, then doubles it:
  1. *Wall and dash:* thorns on both sides, one wall free at a time.
  2. *Off the blades:* down strikes from one moving thorn to the next, no floor.
  3. *The wind turns:* the same way, but the wind changes on a beat he can hear.
  4. *All of it, and the tower falls behind him.*
- At the top: a stone with his time and his falls, big, made to be photographed. Then the door to the Swift. Beside it a perch, so nobody has to climb twice.

## 2. The Swift (boss)
- **What nobody else does:** he never lands, and he fights in LINES. A thin line of light stands in the air for a third of a second, and then he has been there. One line, then three, then nine at once with one hole.
- **Both are at the edge.** The hero has one point of life here as well. The Swift has little life, but he is hit only at the end of a line, where he turns: go TO where the line ends, not away from it.
- **The nearer he is to death the faster he gets**, as the hero does. The same rule on both sides.
- Parts: (1) single lines and what he teaches; (2) his bar is empty, he falls, the name fades, music stops - and a hand above the ground he opens his wings: full again, twice the lines (the moment for the clip); (3) the light goes out, only the two flames and the lines are seen.
- **End:** he lands. He looks at his feet. No reward is thrown about; he gives one red feather that is worn on the hero for good, so that others see who did it.
- Start again in under two seconds from the door. No talk the second time.
- Aim: 90 s without a mistake. A good player needs 30 to 80 tries. A test player must win at least once, or nobody can say it is possible.

## 3. Fair, or it is only annoying
- Every death has to be his own fault: warnings always look the same and are never hidden behind him or outside of the picture.
- Nothing in it needs luck: lines are picked so that there is always a way out from where he stands.
- With a gamepad as well as with keys.
- Easier help: none inside. It is marked on the map as `NOT NEEDED`.

## Order of work
Boss first in an empty room (one screen, quick to judge), then stretch 1 of the road, then the rest, then the place in the sky.

## Played (28 December, test player only, no person yet)

- Stretch 1: he reaches the ledge in the middle after 4 falls, and 52.9 of 60 once. The way is possible; the top of it has not been reached yet.
- Stretch 2 (balls): balls 4.1 apart, first one at 65.3. Up in under a minute with 2 falls. At 4.3 to 4.6 apart one bounce was half a unit short.
- The Swift: 33 tries, none won. Best: 10 of 150 left. Nearly every death is the comb. Every comb and net leaves a safe place (`Safe`).
- Try a test player LIVE: a RunCommand script that sets `PlayerInput.Autoplay` needs no reload (one minute instead of 25). Hold down BEFORE striking down: in the same frame it is a blow to the side.
- 28 December, 11:00: the Swift was beaten for the first time, by the live test player who stands in the gap (`Safe`), keeps to the ground and saves the second jump for the line that comes while he is in the air. The player was swapped in the middle of that fight; a clean win on film is still wanted.
- 28 December, 11:40: clean win, one player from start to finish, second try, 54 s. What changed: he keeps low, saves the second jump, and DASHES out of the air (3.6 units). In the last part whoever hangs high after two jumps has no way out.
- Stretch 1 climbed whole: 33 s, 12 falls (6 of them at the first patch after the middle ledge). The players that won are in `Assets/Editor/SwiftPlayer.cs`; routes `fight 170`-style: `swift s`, `balls s`, `road s`.
- **Never let a picture made at run time share a material with others.** The dark, the feathers and the lines did, and Unity drew them with one picture: black warning lines, a feather over the whole screen (60 frames in one fight, none after). `Gloom` and `SwiftLine` have their own.
- 28 December, 12:20, on film: up the balls with no fall. With the camera on there are only 30 pictures a second: whoever touches the wall and jumps in the same picture never let go of the button (71 falls at one jump until that was put right). Stretches 3 and 4 are still to be built.
- Stretch 3 written (not played yet): `SwiftWind`, 88 to 124. Wind 1.35 s, quiet .5 s, then the other way, strength 9 against a run of 13.8. Six slabs 2.2 to 2.6 wide, 5.2 apart. The sound and the threads turn half a second BEFORE the wind. The arena is now at 134 (`put 12 135`), route `wind s`.
- 28 December, 13:30: stretches 1 to 3 in one take on film, 54 s, 14 falls (12 at the balls). Stretch 3 alone: 9.7 s, no fall.
- Stretch 4 written (not played yet): 124 to 172. Walls 129 and 134.5, ledge 141.5, balls 146.8 and 150.9, ledge 157.2, slabs 162.2 and 167.2 in the wind, last perch 172. `SwiftRuin`: the rubble starts 7 below when he leaves the perch, 3.6 a second and slowly quicker. The ledges between are no perches. The shaft now goes through the stone: arena at 182 (`put 12 183`), the fight begins where he comes out. Route `tower s`.
- The red feather: `RedFeather.cs`, on the hero for good once the Swift is beaten (`defeatedBosses` has "Swift"). Only a sign, no power. It follows `Pixel/Crown.txt`.
- Stretch 4 played: first try, no fall, 11.4 s. Films made the game run at 30 steps a second and the test player misjudged the same jump 97 times; now 60 steps, every second picture filmed.
- **28 December, 15:00: the whole challenge in one take on film (`all3.mp4`, 1:46): four stretches in 40.9 s with 4 falls, out through the hole, the Swift beaten in the first try after 51 s.** Test player only. Left: a bigger feather, the way in from the Tied Sky, the sign `NOBODY LANDS HERE.`, `NOT NEEDED` on the map, a real person.
- The way in (written, not played yet): the needle stands on a stone at 202 to 222, height 90, over the highest island of the Tied Sky. Wind 8 at x 199.3 carries him up. Hearth `spires_needle_checkpoint`, sign, door `Spires_4` to `Swift_1`. Out: the arch on the left at the bottom, and a rope at the right end of the arena that is only there once the Swift is beaten (`OnlyAfter`).
- 28 December, 15:50: needle built into the Sky, scenes rebuilt, map baked, build made (`Ashenlum-Test`, 14 places open without a fault, only the cave try-out has one). **Not tested yet: riding wind 8 up to the needle, its door, the arch and the rope back.** Work paused until the usage resets on Wednesday, 30 December; Ahmad plays the whole game meanwhile and says what is missing.

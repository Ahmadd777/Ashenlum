# Pixel art (2026-12-25)

Ahmad chose it: "from my side it should be pixel art, easier for drawing and animation". The painted style and its concept are rejected.
This page is how we draw from now on. It wins over `art.md` and `art_practice.md` where they speak of brush, stone texture or painted bodies; their lessons on
light, fog and readability still hold. **State: Ahmad ordered the whole game into pixel art (2026-12-25). The plan and where we stand: `PIXEL_PLAN.md`.**

Sample: `Docs/concept/pixel/room.html` (play it), `room.mp4` (watch it). Tools: `Tools/art/pixel/`.

## A. The numbers

| What | Value | Whose |
| --- | --- | --- |
| Screen | 640 x 360 dots, shown at 2, 3, 4 or 6 times. Never a scale in between | ours |
| Size | 16 dots are one unit of the game, so the view is 40 x 22.5 units (today 48 x 27) | ours |
| Hero | 46 dots tall without his flame, 13 % of the screen height | ours, inside the 12-15 % of `PLAN.md` 2 |
| Colours | six per material, from the shadow to the light. Shadows lean to blue, lights to the fire. 11 materials, all in `puppet.py` `RAMP` | ours |
| Lamp | one, from the upper left and a little in front, for everything | ours |
| Run | 8 pictures. The picture follows the **distance** (97 dots a round), not the clock | the foot never slides, at any speed |
| Blow | 70 ms until it lands: two pictures of drawing back, one of the hit, two of the arc fading | must feel at once |
| Warning of an enemy | 540 ms for the big hook, one held pose that no other move has | longest part of the move |
| Standing | 8 pictures of 130 ms | |

What others do: about 80 ms a picture in a run of eight, and few pictures between the strong poses, since too many make it sluggish
([Slynyrd](https://slynyrd.com/blog/2018/8/19/pixelblog-8-intro-to-animation)); the two steps of a run must match or he limps
([Creative Bloq](https://www.creativebloq.com/animation/best-practice-pixel-art-animation-2069799)); figures are told by their outline and stand apart from
the ground behind them ([Ragebound](https://blog.playstation.com/?p=407986)).

## B. Why a skeleton and not dots by hand

Dead Cells builds a rough body with bones, poses it and turns it into dots without soft edges
([how they tell it](https://www.gamedeveloper.com/production/art-design-deep-dive-using-a-3d-pipeline-for-2d-animation-in-i-dead-cells-i-)). We do the same with flat clay:
round bones and pieces of cloth, lit by one lamp, drawn four times finer, and then every dot belongs to one part and takes one of its six colours (`puppet.py`).

- A new move is a list of poses, not eight new drawings. The hero's second look (near death) cost one flag.
- Nothing can flicker between two pictures, because no picture is drawn on its own.
- What hangs moves by itself: `Cloth` is a row of strands that come late and stop late. `fan` spreads them into a bell, `wave` lets them flap once a round.

## C. What went wrong, and the cure

1. **He was a stick.** A thin body with a thin cloak has no outline. Cure: the cloak is wider than the body in every pose, the shoulders carry three rows of feathers.
2. **The blade broke into dots** on a slant. Cure: three dots wide at least, and a dot counts as lonely only if none of its eight neighbours is like it.
3. **The flame lost sparks.** Cure: pieces under six dots are thrown away.
4. **The enemy swung through his own chest**, because an angle of -2.3 was reached from +1.9 the short way. Cure: write the angle past pi, so that it goes behind him.
5. **The hook went into the floor.** Cure: the pole is lifted until its lowest point lies on the ground.
6. **Two dark things ran together.** Cure: every part throws a small shadow on what is behind it, and the lower part loses one shade along the seam.
7. **Front branches hid the picture.** Black things in front stay at the rims, never where one walks.

## D. The room

Six sheets: sky, far tree, hall, pillars and saints, the floor he walks on, black branches in front. They move at 0, 0.15, 0.32, 0.68, 1 and 1.55 of the camera.

- Dark in what it is about, light where he walks: pale fog hangs behind the floor and thickens downwards on every far sheet, so a dark figure always stands before something light.
- Colder and darker upwards, warmer and lighter to the ground. Fire is the only warm colour, so the eye finds hero, hearth and the lit nests.
- A smooth field is cut into 5 to 10 flat steps with a woven edge (`bands`).
- Every top one can stand on has a pale lip of ash, three dots high. Nothing else has it.
- Stone gets darker with the distance from the air, until it is black.

## E. Into Unity

**Tried on 2026-12-25** in a scene of its own, `Assets/Scenes/PixelRoom.unity` (not in the build, no door leads there): the real hero, the real enemy code, new pictures.
The way: `pack.py` and `room.py` draw, `unity.py` brings the sheets over, the menu Ashenlum > Pixel room imports, builds the enemy and the scene. `PixelTest.Film(s)` and `PixelTest.Moves()` play it alone and film it.
A scene is in dots if a `PixelWorld` stands in it. Then `PixelHero` takes the place of `HeroBody`, `HeroFire` and `WeaponView`, `PixelSpark` that of the hit star, and the ash over the picture (`Ash.shader`) is off.

What it taught:
1. **The painted rooms are filmed with a lens of 100 degrees.** Even dots and Cinemachine's limiter need a flat camera (`orthographic`, size 11.25).
2. **A cleared tilemap keeps its old walls.** Switch its colliders off or build them again.
3. **The blow lands when the key is pressed**, so his picture begins at the arc. The wind-up is for the film only.
4. **The state `Dead` is written over in the next frame.** His death goes by his health.
5. **Light is added, not laid over** (`PixelLight.shader`, strength 0.6). Laid over, it was a red dome.
6. **The enemy's root is at its feet**, so a hit light at its position lies on the floor. It stands where the blade met the box.

Still from the painted style: the bar and the words, the cracks at the rim near death, the feathers of the dash.

### When he says yes


Pictures at 16 dots per unit, no filter, no compression, no mipmaps; the Pixel Perfect Camera of URP at 640 x 360; positions rounded when drawn, never in the physics.
Hit boxes come from the picture, frame by frame (the boss's box today is a tall box even when he flies flat). The hero's look when hurt is already the
core of the game: the nearer to death, the more fire. Order: hero, first enemy, one room of Emberfall, then judge again in play.

## F. Not known yet

Whether a stranger finds hero and way out in the first second. Whether it holds beside text and map. How it sounds: the sample is silent.

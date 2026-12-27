# Asset log

One line per generated or third-party asset. This is the proof of licence and the source
for the Steam AI disclosure.

| File | Tool | Plan / licence | Date | Prompt or source |
| --- | --- | --- | --- | --- |
| Assets/Sound/Footsteps/*.ogg | unknown | replaced | before 2026-12 | origin not recorded; no longer used by the game or shipped (2026-12-23), replaced by Effects/ made with Tools/audio/effects.py |
| Assets/Sound/Dirt Jump.ogg, Dirt Land.ogg | unknown | replaced | before 2026-12 | origin not recorded; no longer used by the game or shipped (2026-12-23), replaced by Effects/ made with Tools/audio/effects.py |
| Assets/Sprites/Mire/*.png | drawn as code by Claude (`Tools/art/*.js`), rendered with Chrome | ours, no third-party source | 2026-12-22 | AI-made: disclose on Steam. Redraw: run the script, then `Tools/art/render.ps1` |
| Assets/Sprites/Icons/Items.png | drawn as code by Claude (`Tools/art/items.js`), rendered with Chrome | ours, no third-party source | 2026-12-22 | AI-made: disclose on Steam |
| Assets/Sprites/Player/Weapons.png | drawn as code by Claude (`Tools/art/weapons.js`), rendered with Chrome | ours, no third-party source | 2026-12-22 | AI-made: disclose on Steam |
| Assets/Sprites/World/Skin/*.png | drawn as code by Claude (`Tools/art/ground.js`, ash edges by `works.js`), rendered with Chrome | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam |
| Assets/Sprites/Cinder/*.png | drawn as code by Claude (`Tools/art/cinder.js`, `works.js`, `warden.js`, `door.js`), rendered with Chrome | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam |
| Assets/Resources/Door/*.png | drawn as code by Claude (`Tools/art/door.js`), rendered with Chrome | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam |
| Assets/Sprites/World/Life/Life.png, Assets/Resources/Player/Arms.png | drawn as code by Claude (`Tools/art/life.js`, `Tools/art/hand.js`), rendered with Chrome | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam |
| Assets/Sound/Effects/*.wav | made as code by Claude (`Tools/audio/effects.py`, numpy), no samples | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam. Again: `py -3 Tools/audio/effects.py [Name]`, then Ashenlum > Build the sound bank |
| Assets/Resources/Music/*.mp3 | composed and played as code by Claude (`Tools/audio/music.py`, numpy), no samples | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam. Again: `music.py [Track]`, then `encode.ps1` |
| Assets/Sound/Attack.wav, Hit.wav, book_open.wav, TakeMoney.mp3, Click/*.mp3 | unknown | replaced | before 2026-12 | origin not recorded; no longer used by the game or shipped (2026-12-23), replaced by Effects/ made with Tools/audio/effects.py |
| Assets/Sprites/Spires/*.png | drawn as code by Claude (`Tools/art`), rendered with Chrome | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam |
| Assets/Sprites/DimArchive/*.png | drawn as code by Claude (`Tools/art`), rendered with Chrome | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam |
| Assets/Sprites/MirrorLake/*.png | drawn as code by Claude (`Tools/art`), rendered with Chrome | ours, no third-party source | 2026-12-23 | AI-made: disclose on Steam |

- 2026-12-24 `Assets/Sprites/Emberfall/*.png`: scenery and far tree of Emberfall, drawn as code by Claude (`Tools/art/ember.js`).
- 2026-12-25 `Assets/Sprites/Player/**`, `Assets/Resources/Player/Fire/*.png`, `Assets/Resources/Player/Arms.png`: the hero again, dark, drawn as code by Claude (`Tools/art/dark/player.py`). AI-made: disclose on Steam.
- 2026-12-25 `Assets/Sprites/World/Ink/Hatch.png`: the strokes of the ink, made as code by Claude (`Tools/art/dark/hatch.py`). AI-made: disclose on Steam.
- 2026-12-25 `Assets/Sprites/Background/Temp-MenuBG.png` and `Docs/concept/last_spark/*.webp`: menu and story pictures, drawn as code by Claude (`Tools/art/dark/`). They replace the older menu picture. AI-made: disclose on Steam.
- 2026-12-25 `Assets/Sound/Effects/*.wav`, `Assets/Resources/Music/*.mp3`: all written again, low and heavy, by Claude (`Tools/audio/kit.py`, `effects.py`, `music.py`), no samples. AI-made: disclose on Steam.

- `Assets/Sprites/Enemies/Scavenger/*` (2026-12-25): the carrion bird. Drawn by code written by Claude (`Tools/art/practice/scavenger.py`, `move.py`), from measurements of real birds. No outside picture is in it.
- `Assets/Resources/Player/Body1..3/*`, `Assets/Resources/Player/Fire/*` (2026-12-25): the hero as a raven of coal in three states, and his flame. Drawn by code written by Claude (`Tools/art/practice/hero.py`, `hero_move.py`). They replace the pictures of `Tools/art/dark/player.py`. No outside picture is in it. AI-made: disclose on Steam.
- `Assets/Sprites/Emberfall/EmberfallScenery.png`, the tree and its fire in `EmberfallFar.png`, `Assets/Sprites/World/Life/Life.png`, `Assets/Sprites/World/Skin/Depth.png` (2026-12-25): props, far shapes, crystals, statues, plants. Drawn by code written by Claude (`Tools/art/practice/props.py`). They replace the drawings of `Tools/art/ember.js`, `life.js`, `ground.js`. No outside picture is in it. AI-made: disclose on Steam.
- `Assets/Sprites/World/Skin/Rock.png`, `Edges*.png` (2026-12-25): the stone of all rooms and its edges. Made by code written by Claude (`Tools/art/practice/ground.py`). They replace the drawings of `ground.js` and `edges.js`. No outside picture is in it. AI-made: disclose on Steam.
- `Assets/Sprites/World/checkpoint/Checkpoint0000-0009.png` (2026-12-25): the hearth, cold to lit. Made by code written by Claude (`Tools/art/practice/hearth.py`). They replace the drawn stone with the star. No outside picture is in it. AI-made: disclose on Steam.
- `Docs/concept/pixel/room.html`, `room.mp4` (2026-12-25): sample of the new look in pixel art, one hero, one enemy, one room. Drawn by code written by Claude (`Tools/art/pixel/`). Not in the game yet. No outside picture is in it. AI-made: disclose on Steam if used.
- `Assets/Resources/Pixel/*`, `Assets/Sprites/Pixel/*` (2026-12-25): the same sample inside Unity, for the scene `PixelRoom` only: hero, the Mourner, room, fire, light, hit light. Drawn by code written by Claude (`Tools/art/pixel/`). No outside picture is in it. AI-made: disclose on Steam if used.

- `Assets/Sprites/Pixel/Places/{Town,Glass,Street,Engine,Sky,Throats}/*`, `Assets/Sprites/Pixel/Foes/*`, `Assets/Resources/Pixel/*` (2026-12-26): the hanging town, the glass house, the drowned street, the engine, the tied-down sky, the passages between them, their creatures and bosses. Drawn by code written by Claude (`Tools/art/pixel/town.py`, `glass.py`, `street.py`, `engine.py`, `throat.py`, `*_foes.py`, `weigher.py`, `first_gardener.py`, `lamp_eater.py`). No outside picture is in them. AI-made: disclose on Steam.
- `Assets/Fonts/Dots{Small,Tall,Great}.ttf` (2026-12-26): the letters of the game. Drawn by code (`Tools/art/pixel/fonts.py`); Tall and Great follow the shapes of Cinzel (SIL Open Font License 1.1), so the licence of Cinzel has to be shipped with them.
- `Assets/Sound/Effects/{BellToll,LampEater*,Water*,Splash,Beat*,HammerFalls,WakerCry*}*.wav` (2026-12-26): made as code by Claude (`Tools/audio/effects.py`), no samples. AI-made: disclose on Steam.
- `Assets/Sprites/Pixel/Foes/StepKite.png`, `Assets/Sprites/Pixel/Places/Sky/rise_*.png`, `Assets/Sprites/Pixel/Places/Street/drain_*.png`, the great librarian and the growing garden (2026-12-27): drawn by code (`Tools/art/pixel/step_kite.py`, `sky.py`, `street.py`, `great_librarian.py`, `garden.py`). AI-made: disclose on Steam.

- 2026-12-27: `Assets/Sprites/Pixel/Places/Bones/*` (the bird of bones: night, ribs, spine, bones, marrow, fire). Drawn by code written by Claude (`Tools/art/pixel/bones.py`, `bone_look.py`). No outside pictures.
- 2026-12-27: `Assets/Sprites/Pixel/Foes/{Maggot,BoneFlame,OldGuard,Coal}.png` (`bone_foes.py`) and `Places/Throats/Glass_Bones.png` (`boneways.py`). Drawn by code written by Claude. No outside pictures.

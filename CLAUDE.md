# Ashenlum — instructions for Claude

Ashenlum is a 2D metroidvania in the spirit of Hollow Knight, headed for a commercial Steam
release. Ahmad develops it alone with Claude; Hamza built most of the first version (2026).
**`Docs/GAME.md` is the complete idea of the game (2026-12-24) and wins over every other design document; `Docs/REDESIGN.md` holds the rules for rooms and enemies.**
`Docs/STUDY.md` is what we learned and from where. Nothing is made without the steps in the skill `ashenlum-studio`.
Read `Docs/START_HERE.md` first (the brief and what to do now), then `Docs/PLAN.md` (schedule and
the task list), `Docs/REGIONS.md` (the world), then `Docs/GDD.md` for what
the game is and `Docs/ART_PIPELINE.md` for how art and audio are made (AI-generated,
disclosed on Steam). When asked to "continue", take the next open task in `Docs/PLAN.md`.
Weapons, abilities, items, economy and the map are specified in `Docs/DESIGN_COMBAT_ECONOMY.md`.

Project skills in `.claude/skills/`: `ashenlum-new-weapon`, `ashenlum-new-ability`,
`ashenlum-new-item`, `ashenlum-design-review` (use it before any big feature), and `arena`
(a tournament of many sub-agents for one very hard problem — expensive, use `--quick`
and only when Ahmad asks).

The hook every feature should serve: **the closer you are to death, the stronger you get**
(the stability system). If a new idea does not touch that risk/power trade, question it.

**These rules win over any installed skill.** Old Input Manager only, whatever a skill says. `game-feel-pass`
is third-party: use its method and numbers, but do not copy its `FeelKit.cs` into `Assets`. It sets
`Time.timeScale` itself and would fight `TimeManager`. `grilling` asks for sub-agents: look facts up directly instead.

## Engine and packages

- Unity 6, URP 2D renderer with Light2D, Cinemachine, TextMesh Pro.
- Old Input Manager (`activeInputHandler: 0`). There is no Input System package.
- Scenes: `MainMenu`, `Emberfall` (a new game starts here), `Town`, `Glass`, `Street`, `Engine`, `Sky`, `Book`, `MirrorLake`, `Bones` (new, made by `PlaceBuilder` from `Tools/art/pixel/<place>.py`), then the old `Shop`, `Finish`. `DimArchive` and `Ascent` are replaced by `Book` and `Bones`; `Cave` and `Bird` are try-outs nothing leads to. `Start`, `Right`, `Mire`, `CinderWorks` and `Spires` are out of the game (`GameRunProfile.Heir` leads old saves on).
- Level building: a jump really rises 7 units and reaches 15 (drag eats the 10.5 in the physics
  asset), so steps are 6 at most. After painting tiles from code call
  `TilemapDresser.RebuildCollision`, or the player falls through. `TerrainDresser` (editor) turns the tiles
  into rock with `TerrainSkin` and fills the air behind each room; use it for every new region.
- Before building a room, enemy or boss read `Docs/DESIGN_RULES.md`. Art drawn as code lives in `Tools/art`;
  `ArtSheetImporter` slices it, `SpriteClips` plays it, `MireAssets`/`MireBuilder` show the whole path,
  `CinderAssets` the shortest one for enemies. The dark look and sound (ink over the whole picture, hero, heavy low sound): skill `ashenlum-dark`; `InkBuilder`, `HeroBuilder`, `Playtest.Tour`. An enemy with armour or a weak moment implements `IArmoured`.
- Any save slot can be Ahmad's own game: `bash Tools/watch/saves.sh keep` before play mode, `back` after it. `Hands.cs` lets a test player who knows nothing play by pictures; `Watcher.cs` with `Tools/watch/sheet.py` records our game with its sound; `Tools/watch/watch.js` does the same for a video in the browser.
- Playtest from the editor with `Assets/Editor/Playtest.cs` (walk a route, take pictures, measure weapons, dive; `Playtest.Story()` plays a new game from the first boss to the credits in slot 3).
- Shop goods, talismans and weapons are made by `Assets/Editor/ItemsBuilder.cs`; after rebuilding a scene run
  Ashenlum > Bake the map.
- Saves: `%USERPROFILE%\AppData\LocalLow\TheCompany\Ashenlum` (`save_slot.json`, `save_run_00..02.json`).

## How the code is put together

- `Bootstrapper` runs before any scene and instantiates `Resources/Managers.prefab`
  (GameManager, PauseManager, EventSystem with StandaloneInputModule, …).
  Self-spawning helpers use `[RuntimeInitializeOnLoadMethod]` instead of scene edits
  (see `Input/GamepadSupport.cs`).
- `GameManager` owns the active run (`GameRunProfile activeRun`), scene changes,
  checkpoints and saving (dirty flag, written at most once a second, atomic `.tmp` write).
- `GameRunProfile` is the model; `RunSave` (Save/SaveData.cs) is the JSON DTO.
  **Any new saved field goes in both, plus `ToSave` and `ApplySave`.** Old saves must
  still load: new fields need a default that is correct when the field is missing.
- **All gameplay input goes through `PlayerInput`**, which reads keys through
  `Input/GameInput.cs` (keyboard, mouse and Xbox-layout gamepad). Menus close with
  `GameInput.CancelPressed`, never a raw `KeyCode.Escape`.
- `UIState.Busy` is the single gate for "something else has the screen". A new panel adds
  its `IsOpen` to `UIState.PanelOpen` and freezes time with `TimeManager.Freeze(this)` /
  `Release(this)` (reference counted).
- Damage: everything hittable implements `IDamageable`. Things you press interact on derive
  from `Interactable`. Shop items derive from `ShopGood`. Active abilities from `ActiveAbility`.
  King attacks from `KingAttack`; `KingBrain` picks them with a weighted shuffle bag.
- Tuning values are `[SerializeField] private` fields or ScriptableObjects, not constants in code.
- The dash raises `PlayerMovement.DashStarted` / `DashEnded`. `EmberForm` (added to the player at
  runtime if the prefab lacks it) listens and turns the dash into a Flare Dash below 33% health.
- The run timer (`GameRunProfile.runTime`) stops while `GameManager.IsLoading` or paused.
  Any new loading path must go through `LoadSceneRoutine` so the timer stays fair.

## Style

- Comments explain *why*, in short sentences, the way the existing files do. No comment per line.
- Match the surrounding code: 4 spaces, braces on the same line, `private` fields camelCase.
- Small, focused changes. Do not reformat files you are not changing.

## Working rules

- Work on a feature branch; never commit straight to `main`.
- Claude cannot run Unity. Every change ends with a short **"how to test in Unity"** list
  for Ahmad, and he confirms before merging.
- New `.cs` files need a `.meta` next to them (`fileFormatVersion: 2` + a new random `guid`),
  like the rest of the project, so both machines agree on the GUID.
- Do not edit `.unity` scenes or `.prefab` files by hand unless asked; describe the
  Inspector steps instead.
- Bug reports: steps to reproduce + a save file if possible. Fix the one behaviour, then retest.

## Steam requirements to keep in mind

- Full gamepad support (Steam Deck). Button prompts should follow `GameInput.UsingGamepad`.
- Generated art, audio and text are disclosed on the store page; keep `Docs/ASSET_LOG.md` current.
- The first two hours decide refunds: polish the opening before anything else.

# Ashenlum — instructions for Claude

Ashenlum is a 2D metroidvania in the spirit of Hollow Knight, headed for a commercial Steam
release. Ahmad develops it alone with Claude; Hamza built most of the first version (2026).
In a new session read `Docs/START_HERE.md` once, then `Docs/PLAN.md` for the next task.
Read the other docs **only when the task needs them**: `Docs/REGIONS.md` (the world),
`Docs/DESIGN_COMBAT_ECONOMY.md` (weapons, abilities, items, economy, map), `Docs/GDD.md`
(pitch, story, Ember Forms), `Docs/ART_PIPELINE.md` (art and audio).
When asked to "continue", take the next open task in `Docs/PLAN.md`.

Project skills in `.claude/skills/`: `ashenlum-new-weapon`, `ashenlum-new-ability`,
`ashenlum-new-item`, `ashenlum-design-review` (use it before any big feature), and `arena`
(a tournament of many sub-agents for one very hard problem — expensive, use `--quick`
and only when Ahmad asks).

The hook every feature should serve: **the closer you are to death, the stronger you get**
(the stability system). If a new idea does not touch that risk/power trade, question it.

## Saving tokens (Ahmad's usage is limited)

- One task per session. When a task is done and committed, tick it in `Docs/PLAN.md` and
  tell Ahmad to run `/clear`; the plan file remembers where we are.
- Find code through the `code-map` skill (`grep` `Docs/CODEMAP.md`), then open only the files
  the task touches.
- Never read `.unity`, `.prefab`, `.asset` or `.meta` files whole; grep them for what you need.
- From the Unity console take errors and warnings only, not the full log.
- Short replies: what changed, how to test. No long recaps.
- Do not start the `arena` skill unless Ahmad asks.

## Which model does what (Ahmad asked for this)

- **Sonnet** does the work. `opusplan` (set in `.claude/settings.json`) plans with **Opus** in
  plan mode, so use plan mode for a new feature or region.
- **`opus-advisor`** sub-agent: review the diff after a finished feature, or when stuck after two
  fixes. One call, not for small changes.
- **`haiku-helper`** sub-agent: only bulk mechanical work. Do a small job yourself; starting a
  sub-agent costs more than doing it.

# Compact instructions

When compacting, keep: the current task from `Docs/PLAN.md`, files changed and why,
open errors, and the test steps still owed to Ahmad. Drop file contents already committed.

## Engine and packages

- Unity 6, URP 2D renderer with Light2D, Cinemachine, TextMesh Pro.
- Old Input Manager (`activeInputHandler: 0`). There is no Input System package.
- Scenes: `MainMenu`, `Start`, `Right`, `Shop`, `Finish`.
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

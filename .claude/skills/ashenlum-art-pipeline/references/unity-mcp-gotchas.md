# Unity MCP traps in this project

Every entry here cost real time to find. Read it before the first command.

## Unity_RunCommand constraints

The snippet is rewritten before it compiles, which breaks things that look fine:

- The class must be named `CommandScript` and declared `internal`. Any other name
  fails at execution; `public` fails with an accessibility error.
- The code is wrapped in a namespace beginning with `Unity.`, so `using Unity.Something`
  resolves relative to that and fails. Write
  `global::Unity.CodeEditor.CodeEditor.CurrentEditor.SyncAll()` instead.
- `System.Reflection` is blocked outright. Anything needing private members has to go
  through `SerializedObject` instead.
- `System.Collections.Generic.HashSet<>` fails on a missing assembly reference. Use
  `List<T>` with `Contains`.
- A `result.LogWarning` is reported back as a failed command even when the work
  completed. Read the logs before assuming a rollback is needed.
- Anything that opens a confirmation dialog fails with "User interactions are not
  supported". `AssetDatabase.DeleteAsset` on a folder is the common one — delete
  through the shell instead, then `Assets/Refresh`.

## The editor does not run in the background

Frames only advance while Unity has focus. This produces two confusing symptoms:

- Captures come back **byte-identical** after a change. The render is stale, not wrong.
- Coroutines sit parked at a `yield`. A `WaitForSeconds(0.05f)` can hang for minutes
  of wall-clock time, so a break-and-payout sequence looks broken when it is only
  waiting.

Read state back as values instead, and hand the visual confirmation to whoever has the
window in front of them.

## Entering Play mode drops the connection

The domain reload kills the bridge for a few seconds. The next one or two calls return
`Unity not detected (no fresh discovery files found)`. Retry — it comes back.
`~/.unity/mcp/connections/` holds a heartbeat file whose timestamp tells you whether
the editor is alive or genuinely gone.

`Unity_ManageEditor` with `Stop` can also report "Already stopped" from a stale read
while `IsPlaying` is still true. Check `GetState` after stopping.

## Cell coordinates are not world coordinates

`Grid` sits at `(171.80, -8.30)` in `Right.unity`, so
`map.GetTile(new Vector3Int(157, -51, 0))` reads a completely different cell than world
position `(157, -51)`. Always go through `map.WorldToCell(worldPos)`, and use
`map.GetCellCenterWorld(cell)` coming back.

Getting this wrong produces a believable but entirely wrong picture of the level — a
walkable corridor reads as solid rock.

## Tilemap tint multiplies every tile

`Tilemap.color` was set to **black**, so every tile was multiplied to nothing. No art
could ever have shown on the terrain, whatever was painted. If the ground looks like a
flat void, check this before blaming the texture or the lighting.

A mid tint around `(0.40, 0.37, 0.50)` keeps rock dark without hiding it; pure white
makes the repeat read as fabric.

## Post-processing was disabled on the camera

`UniversalAdditionalCameraData.renderPostProcessing` was `false`, so every volume
override in the project — including a vignette that had been there for months — did
nothing at all. Turn it on before spending any time tuning a volume profile.

## maxTextureSize rescales PPU

Capping a 1024px source at 256 makes Unity divide the authored PPU by the downscale
factor so the sprite keeps its physical size. Asking for PPU 256 gives an effective 64,
and the tile lands four times too large.

Compensate: **authored PPU = desired effective PPU × (source size ÷ maxTextureSize)**.
For a 1024px source capped at 256 that wants an effective 256, author **1024**.

Always read `sprite.rect.width / sprite.pixelsPerUnit` back and confirm the world size
before trusting it.

## Light2D built from script emits nothing until serialized properly

Setting `intensity`, `pointLightOuterRadius` and `color` through C# properties leaves
the light dark. Write through `SerializedObject` using the serialized names —
`m_Intensity`, `m_Color`, `m_FalloffIntensity`, `m_PointLightInnerRadius`,
`m_PointLightOuterRadius`, `m_PointLightInnerAngle`, `m_PointLightOuterAngle` — then
toggle `enabled` off and on to force the mesh to rebuild.

When a script-made light misbehaves, diff it field by field against one made in the
Inspector. That comparison finds the answer faster than changing numbers.

## Private [SerializeField] needs SerializedObject

A C# property assignment often leaves the serialized data untouched, so the value is
correct in code and empty in the Inspector. Use `FindProperty` +
`ApplyModifiedPropertiesWithoutUndo`, then load the asset fresh and read it back to
confirm it actually stuck.

## Sorting-order ties are undefined

`Tilemap` and `Player` both sat at order `1`. Unity does not define which wins, and it
can resolve differently on different machines — which is exactly how "it works on his
computer" happens. Break every tie deliberately rather than relying on the outcome.

## Scene saves are the risky part

Asset writes (`AssetDatabase.CreateAsset`, importer changes) hit disk immediately.
Scene edits do not until the scene is saved, so leaving a scene unsaved is a genuine
undo.

`Assets/Scenes/*.unity` is tracked by git; generated `.sln`, `.csproj` and `.vs` are
ignored and safe to delete when Visual Studio misbehaves. If Visual Studio reports
"projects were not loaded correctly", the `.sln` is usually stale — delete it and call
`global::Unity.CodeEditor.CodeEditor.CurrentEditor.SyncAll()`.

## Project conventions worth not breaking

- Enemy contact damage sits at 15–20, deliberate attacks at 20–35, against a 100 HP
  player with 0.7s of i-frames. A new enemy at damage 1 is a rounding error.
- Enemies use `EnemyState` + `EnemyHealth` + `EnemyHitbox` + `LumenDropper` +
  `PersistentObject`. `PersistentObject.id` must be unique **per placed instance** —
  leaving it blank on the prefab is right, filling it in on the instance is required,
  or they all share one grave in the save data.
- `IRespawnReset` exists so a rest can put an enemy back cleanly. Anything that
  disables a collider or holds a coroutine needs to implement it.

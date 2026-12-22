# Playtesting a level by script

Runs through the Unity MCP tool `Unity_RunCommand`. `PlayerInput.Autoplay` (editor only) feeds the same
code path a real key does, so what passes here is what a player can do.

## The ready-made tool: `Assets/Editor/Playtest.cs`

Use this first; the hand-written walker below is only for something it cannot do. Every call returns at once
and logs its result, so wait for the tag.

| Call | What it does | Log |
| --- | --- | --- |
| `Begin()`, then `Enter("Mire", "Mire_1")` until it says `ready` | plays, loads slot 3, goes to the scene | |
| `Walk("x,floor,mode[,extra]; ...")` | walks a route; modes are listed at the top of the file | `[WALK] stuck=0` |
| `Shoot("name,x,floor; ...")` | pictures into `Temp/shots` | |
| `Spar("ember-blade lumen-spear", x, floor)` | damage per weapon at 2, 4, 6 and 9 units, steady and ember | `[SPAR] done` |
| `Lunge("lumen-spear", x, floor)` | one blow standing, one after a dash; after `Spar` | `[LUNGE]` |
| `Dive("x,feet; ...")` | Light Dive from each spot, with pictures | `[DIVE] done` |
| `Photo("name x y, ...")` | pictures of rooms without playing; light size and parallax are not real here | |
| `Arms("ember-blade ...", x, floor)` | close pictures of each weapon carried, struck and near death | `[ARMS] done` |
| `Draw(...)` | the katana's patient cut beside its normal one | `[DRAW] done` |
| `Arena(x, floor)`, then `Duel(foes, mode, seconds, times...)` | one new enemy against a scripted player: who was hurt, when, how much | `[FIGHT]` |
| `Cost()` | frame time with each layer of the map hidden in turn | `[FPS]` |
| `Forget("id", ...)` | makes events and broken walls new again; load the scene after it | |

One timed test at a time: two at once feed the same input and both results are rubbish. Clear spawned
pickups after counting them: 800 on the ground slow the editor to a crawl.

What `Spar` caught: burn ticks gave enemies their safe moment, so half the swings near death did nothing. Small
damage that rides along with a blow goes through `IDamageable.TakeBurn`, never `TakeDamage`.

## Steps

1. Open `Assets/Scenes/MainMenu.unity`, then `Unity_ManageEditor` Play. Wait 4 s.
2. `Application.runInBackground = true; GameManager.Instance.LoadProfile(2);` Slot 3 is the test slot. Never
   load or change slots 1 and 2, they are mike's. Wait 4 s.
3. `GameManager.Instance.GoToScene("Mire", "Mire_1");` Wait 4 s.
4. Run the walker below. Wait, then read the console with `FilterText` set to its tag.
5. Stop. Then put back what play mode dirties:
   `git checkout -- "Assets/Fonts/Cinzel-VariableFont_wght SDF.asset" ProjectSettings/ProjectSettings.asset`

## The walker

```csharp
using UnityEngine;
using UnityEditor;

internal class CommandScript : IRunCommand
{
    public void Execute(ExecutionResult result)
    {
        var run = GameManager.Instance.activeRun;
        run.isDashUnlocked = true; run.isDoubleJumpUnlocked = false; run.isWallJumpUnlocked = false;
        foreach (var e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) e.gameObject.SetActive(false);

        var p = GameObject.FindGameObjectWithTag("Player");
        var rb = p.GetComponent<Rigidbody2D>(); var mv = p.GetComponent<PlayerMovement>(); var hp = p.GetComponent<PlayerHealth>();

        // x, floor height, mode, extra
        //   -1   start here (teleport)
        //   999  just walk
        //   0    jump at once when the goal is higher
        //   5    stand at x = extra, rise, then steer over: for a ledge overhead
        //   n    jump when passing x = n; extra = dash delay after the jump (0 = no dash)
        float[][] goals = { new[]{57f,0,-1,0}, new[]{63f,-5,999,0}, new[]{75f,-10,65.4f,0} };

        int g = 0, hits = 0, stucks = 0, last = hp.CurrentHP;
        float t0 = Time.time, ju = 0, da = -1; bool done = false, used = false; string log = "";
        PlayerInput.Autoplay = () => {
            var s = new PlayerInput.Scripted(); if (done || p == null) return s;
            if (hp.CurrentHP < last) { hits++; log += "HIT to " + g + "; "; used = false; }
            if (hp.CurrentHP < 60) hp.Heal(100);
            last = hp.CurrentHP;

            float gx = goals[g][0], gy = goals[g][1], m = goals[g][2], extra = goals[g][3];
            if (m == -1) { rb.position = new Vector2(gx, gy + 1.3f); rb.linearVelocity = Vector2.zero; g++; t0 = Time.time; ju = Time.time; used = false; return s; }

            float x = rb.position.x, feet = rb.position.y - 1.19f; bool ground = mv.LastOnGroundTime > 0.1f;
            bool there = ground && Mathf.Abs(x - gx) < 1.4f && Mathf.Abs(feet - gy) < 0.6f;
            bool late = Time.time - t0 > 8f;
            if (late) { stucks++; log += "STUCK " + g + " (" + gx + "," + gy + ") at " + rb.position + "; "; rb.position = new Vector2(gx, gy + 1.3f); }
            if (there || late) {
                g++; t0 = Time.time; ju = 0; da = -1; used = false;
                if (g >= goals.Length) { done = true; Debug.Log("[WALK] hits=" + hits + " stucks=" + stucks + " " + log); }
                return s;
            }

            bool risen = feet > gy - 0.2f; float tx = m == 5 && !risen ? extra : gx, dir = Mathf.Sign(tx - x);
            s.move = new Vector2(Mathf.Abs(tx - x) < 0.2f ? 0 : dir, 0);
            bool want = m == 0 ? gy > feet + 0.5f
                      : m == 5 ? !risen && Mathf.Abs(x - tx) < 0.5f
                      : m != 999 && !used && (dir > 0 ? x >= m && x < m + 1.5f : x <= m && x > m - 1.5f);
            if (ground && want && Time.time > ju + 0.1f) { ju = Time.time + 0.7f; used = true; if (m != 0 && m != 5 && extra > 0) da = Time.time + extra; }
            s.jump = Time.time < ju;
            s.dash = da > 0 && Time.time > da && Time.time < da + 0.2f;
            return s;
        };
    }
}
```

`stucks` counts goals it had to be carried to. Zero is the only pass.

## Traps

- `HashSet` and `ISet` do not compile inside `Unity_RunCommand`. Use a `List` or an array.
- Physics queries used right after `RebuildCollision` need `Physics2D.SyncTransforms()`.
- In-game pictures: `ScreenCapture.CaptureScreenshot("Temp/shots/name.png")`; make the folder first. Trigger
  it on the sprite name of the moment you want, not on a number of seconds.
- `PlayerInput.Autoplay = null;` gives the controls back.
- The prize card freezes time. Close it with `AbilityGetUI.Instance.SendMessage("Close")`.

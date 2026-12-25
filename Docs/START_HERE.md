# Start here — brief for Claude Code

**2026-12-24: the order of work is now section 10 of `GAME.md`. What is below is the older plan and only holds where that section says nothing.**

Written by Claude (the planning chat) for Claude Code on Ahmad's computer, 2026-12-22.
Read this whole file before doing anything, then follow "Do now".

## Who you work with

- **Ahmad** owns Ashenlum and develops it alone with you. He is a software-engineering
  student, not a professional game developer yet. He wants to work hard and fast.
- **Talk to him in Arabic**, simply, in short sentences. **Never mix Arabic and English on
  the same line** — it scrambles the text for him. Put English names (files, classes,
  commands) on their own line or in a code block.
- He tests in Unity; you cannot see the game unless you use the Unity connection
  (`.mcp.json`, Unity MCP relay). Never say something works unless it ran.
- After every task give him: what changed (2–3 lines) and a numbered "how to test" list.
- Ask him before big, hard-to-undo decisions (deleting content, changing the save format,
  renaming scenes). Decide small things yourself and say what you decided.

## What has been decided

- **Goal:** sell Ashenlum on Steam; thousands of copies, strong reviews.
- **Hamza** built most of the first version and has left the project. Ahmad will get his
  written consent before selling. The repo now lives on Ahmad's account.
- **Hook:** the closer you are to death, the stronger you get (stability tiers above 66%,
  33–66%, below 33%). **Signature mechanic: Ember Forms** — each tier changes what moves
  *do*. First piece built: Flare Dash (`Player/EmberForm.cs`).
- **Art and audio:** all AI-generated, disclosed on Steam, consistent through
  `Docs/ART_PIPELINE.md`, every asset logged in `Docs/ASSET_LOG.md`.
- **Schedule:** Steam page Feb–Mar 2027, free demo mid-April, Next Fest June 14–21 2027
  (register before April 25), launch around October 2027. See `Docs/PLAN.md`.
- **Content target:** 8 regions, 8–10 bosses, 8–12 hours, price $12–15.

## Documents (read in this order)

1. `Docs/PLAN.md` — schedule and the task list. This is the source of truth for what's next.
2. `Docs/REGIONS.md` — the whole world: 8 regions, how they connect, what goes in each.
3. `Docs/DESIGN_COMBAT_ECONOMY.md` — weapons, abilities, items, economy, the map screen.
4. `Docs/GDD.md` — pitch, story, pillars, Ember Forms, talismans, speedrun features.
5. `Docs/ART_PIPELINE.md` — how art and audio are made.
6. `CLAUDE.md` — code architecture and rules.

## Skills you have (in `.claude/skills/`)

| Skill | Use it when |
| --- | --- |
| `ashenlum-design-review` | Before every big feature, room list or boss. Fix what it finds first. |
| `ashenlum-new-weapon` | A new weapon or combat style |
| `ashenlum-new-ability` | A new ability and the locks it opens |
| `ashenlum-new-item` | Talismans, upgrades, shop goods, prices |
| `arena` | Only when Ahmad asks, for one very hard problem. Expensive: prefer `--quick`. |

If you made other commands or skills for Ahmad before (maps, enemies, bosses), move them
into `.claude/skills/` in this repo and commit them, so they are not lost.

## Do now, in this order

**Newer since 2026-12-25: `Docs/study/PLAN.md` section 4 comes first. The list below is older and mostly done.**

1. **Merge** the branch `claude/design-skills-map` (pull request #1) into `main`, pull, and
   save your own skills into `.claude/skills/` (above). Push.
2. **Compile check:** open the project through the Unity connection, wait for it to
   compile, fix any errors. Then give Ahmad a test list for: gamepad buttons, the run
   timer (F7), and the Flare Dash (F1 cheat menu → health below 33% → dash through an enemy).
3. **Witch's Mire (region 3):** write `Docs/regions/Mire.md` (room by room, per
   `REGIONS.md` §4), run `ashenlum-design-review` on it, show Ahmad the room list in
   Arabic, then greybox the `Mire` scene and connect it to Ashfall and Verdant Hollow.
4. **Map screen** (`DESIGN_COMBAT_ECONOMY.md` §5), so the growing world stays readable.
5. **Regions 4 → 8**, one at a time, the same way as step 3. Each region approved by Ahmad
   (he plays it grey) before the next.
6. Then continue the remaining tasks in `Docs/PLAN.md` (economy, weapons, button prompts,
   settings, art test).

When Ahmad says "continue" (or "كمّل"), take the next unfinished step above, then the next
open task in `Docs/PLAN.md`. Tick tasks off in `PLAN.md` as you finish them.

## Working rules (short)

- Feature branch per task, small commits, push often. Never commit straight to `main`.
- Every new `.cs` gets a `.meta`. Every saved field goes in `GameRunProfile` and `RunSave`.
- Greybox before art. Fun before pretty. The first two hours before everything else.

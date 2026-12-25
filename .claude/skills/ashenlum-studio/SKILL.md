---
name: ashenlum-studio
description: How a piece of Ashenlum is made from idea to done, by a small company of agents with leads, makers, testers and players who know nothing. Use for every new room, region, enemy, boss, film or ability, and whenever something is about to be called finished.
---
# The studio

Ahmad is the owner. The main Claude is the director: decides, integrates, talks to Ahmad, and never signs off his own work.

| Team | Lead | Makers |
| --- | --- | --- |
| Design | `design-lead` | the director builds the grey rooms |
| Story and films (`ashenlum-films`) | `story-lead` | `artist` for the shots |
| Art | `art-lead` | `artist` |
| Code | `code-lead` | `coder` |
| Testing | `qa-lead` | `Playtest`, `Watcher` |
| Players | the director reads them, all of them | `player-newcomer`, `player-veteran`, `player-buyer` |

If an agent type is not known yet in a session, start a general one and tell it to read its file in `.claude/agents` and be that person.

**Each team learned its trade before it builds** (night of 2026-12-25, `Docs/study/`). `Docs/study/PLAN.md` joins the lessons: the shared faults, the order of work, what each step has to pass. A lead signs only by the numbered rules in his own file.
Learning goes on: before a kind of thing we have not made yet, the team in question first watches and measures people who did it well (`Docs/study/README.md` says how), and writes it there. Ahmad should never have to ask for that again.

## One piece, from idea to done

1. **Brief** (`design-lead`, and `story-lead` if anyone speaks or a film plays). One page. If the piece has no "but", stop here.
2. **Grey.** Plain blocks, real movement, real enemies, no pictures.
3. **Cold play.** `saves.sh keep`, `Playtest.Begin()`, `Hands.Sit()`, then `player-newcomer`. Tell him nothing except how many turns he has. He can open menus too (`m`, `tab`, `esc`).
4. Change it and play it cold again with a *new* newcomer. An old one already knows. Go on until he says by himself what the brief wanted him to learn.
5. **Pictures and sound** (`art-lead` brief, `artist`), then cold play again: art often hides what grey showed.
6. **Break it** (`qa-lead`, and `code-lead` on the diff). Then `player-veteran`: is it good, or only clear?
7. The director writes to Ahmad: what is new, what the players said in their own words, what is still wrong. He plays it. His word is the last one.

## What it costs

Ahmad is on a Pro plan with no extra usage. Look at the 5-hour limit before starting (`get_usage`); under 30% left, start nobody.
At most three agents at once, and usually one. Players run on small models with a fixed number of turns (30 is plenty). Leads read pictures and one page, not the project.
Work that takes ten minutes alone is done alone.

## What the players cannot tell us

They think while the game stands still, so they say nothing about speed, difficulty or the feel of a jump. They hear nothing. Those need Ahmad and real people.

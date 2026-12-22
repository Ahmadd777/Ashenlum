# Ashenlum — world map ✅

Built from `GDD.md` §6. Boxes are regions, arrows are the ways in, and the label on an
arrow is what you need to pass. Approved by Ahmad on 2026-12-21, who left the open
questions to Claude; the answers are at the end.

```mermaid
flowchart TD
    A["1 Ashfall<br/>(today's Start)"]
    V["2 Verdant Hollow<br/>(today's Right)<br/>Boss: Secretary Bird → Dash"]
    W["3 Witch's Mire<br/>Boss: The Witch → Light Bolt<br/>Side room: Light Dive"]
    C["4 Cinder Works<br/>Boss: Forge Warden → Wall Cling"]
    D["5 The Dim Archive<br/>Boss: Hollow Librarian → Lantern"]
    S["6 Shattered Spires<br/>Boss: Harpy Matriarch → Double Jump"]
    M["7 Mirror Lake<br/>Boss: Mirror Knight → Ember Seal 5"]
    T["8 Throne of Light<br/>(today's Finish)<br/>Boss: King of Light"]
    SH["Shop<br/>(today's Shop)"]

    A -->|open| V
    V -->|open| SH
    V -->|Dash: gap too wide to jump| W
    W -->|Light Bolt: burn the vine gate from afar| C
    C -->|Wall Cling: climb the shaft| D
    D -->|Lantern: hidden platforms| S
    S -->|Double Jump: across the lake| M
    M -->|five Ember Seals: the throne floor opens| T

    V -.->|shortcut, Dash| A
    C -.->|shortcut, Wall Cling| V
    S -.->|shortcut, Double Jump| W
    A -.->|shortcut, five seals + Light Dive: floor of Ashfall| T
```

## Ability order = lock order

| # | Earned in | Ability | Opens the way to | Also opens (backtracking reward) |
| --- | --- | --- | --- | --- |
| 1 | Verdant Hollow | Dash | Witch's Mire | Shortcut back to Ashfall |
| 2 | Witch's Mire | Light Bolt | Cinder Works | Switches out of reach in Verdant Hollow |
| 3 | Cinder Works | Wall Cling | The Dim Archive | Shortcut from Cinder Works to Verdant Hollow; the wall-jump secret room that already exists |
| 4 | The Dim Archive | Lantern | Shattered Spires | Hidden platforms in every earlier region |
| 5 | Shattered Spires | Double Jump | Mirror Lake | Shortcut back to Witch's Mire |
| side | Witch's Mire (since 2026-12-22, was Mirror Lake) | Light Dive | Nothing on the main path | Two floors in the Mire, later Ashfall and Cinder Works; with five seals, a direct drop from Ashfall to the throne |

## Why this shape

- **A line with loops.** The first hour is a straight path (Ashfall → Verdant Hollow →
  Witch's Mire), which keeps new players from getting lost before the refund window ends.
  From Cinder Works on, each new ability opens a shortcut back, so the world folds in on itself.
- **The hook as a place.** The Dim Archive (darkness drains your light) sits in the middle,
  when the player has enough tools to play at low light on purpose.
- **The ending is under the start.** With the five seals placed, Light Dive breaks the floor of Ashfall
  straight into the throne, so the end takes you back to where the game began.

## Built so far

| Region | Scene | State |
| --- | --- | --- |
| 1 Ashfall | `Start` | Built. The Dash is earned here today, from its boss |
| 2 Verdant Hollow | `Right` | Built. Opening to the Mire beside the money box, far right |
| 3 Witch's Mire | `Mire` | Built, second version 2026-12-22: ten rooms, two new enemies, the Mire Mother, Light Bolt. See `MIRE.md` |
| 8 Throne of Light | `Finish` | Built |

## Sequence breaks to allow (for speedrunners)

- A pogo chain off Witch's Mire enemies can skip Wall Cling into The Dim Archive.
- Dash plus a pogo off a lake enemy can cross the Mirror Lake gap without Double Jump.

## Decisions (2026-12-21)

1. **The Shop stays in Verdant Hollow** for the first hour. A second shop in Cinder Works
   (reachable from three regions by then) can come with Phase 4.
2. **Order stays as drawn.** Double Jump late is fine now that movement grows all game
   (`GDD.md` §7b): the early hours get faster through Growth and Flow instead.
3. **Wall Cling is today's Wall Jump** (`isWallJumpUnlocked`). No new code.

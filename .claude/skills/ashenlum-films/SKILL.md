---
name: ashenlum-films
description: How a film or story scene for Ashenlum is made, from the one sentence to the moment the player gets control back. Use for the opening, boss entrances, saving a bird, the turn, the endings, the trailer, or whenever a scene without play is planned, drawn, timed, given sound or put into Unity.
---
# Films in Ashenlum

What we learned and from where: `Docs/STUDY.md` 1, 7, 8, 11. The story: `Docs/GAME.md` 3-5. The worked example: `Docs/concept/last_spark/index.html`. How it has to look and sound: skill `ashenlum-dark`.

## First: does it have to be a film?

If the player can do it himself, he does it. A film is only for what he cannot do: be small, be too late, remember. In the whole game no more than about eight minutes, and shots are used again.

| Kind | Length | Where it runs |
| --- | --- | --- |
| Story pages (opening, turn, endings) | 6-8 pages, about a minute, turned by the player | Manga, ends in the picture the game begins with |
| Entrance (boss, new region) | 3-6 s | In the room, the camera moves, he stands. Second time: under 1 s |
| Small scene (a bird wakes) | 2-8 s | In the room, he can still move |

## How Ashenlum tells its story (Ahmad, 2026-12-24)

- **Since 2026-12-25: dark.** One whole black picture for each sentence, light scratched out of it, its own low sound (`Docs/concept/last_spark`). The rules about words below still hold; those about white paper do not.
- **Manga pages in plain English**, turned by the player. The first version is `Docs/concept/manga.html`; `FILM=manga bash Tools/watch/filmsheet.sh "3:3,8:2"` lays out panel 3 after 3 s and panel 8 after 2 s.
- Only fire has a colour.
- Every panel: one idea, one sentence of at most nine easy words. The story must be complete when only the words are read, *and* when only the pictures are seen.
- Say who the player is and what he has to do, in those words, with a picture of the whole way.
- At most three panels on a page, one of them big. No text over a face, over the thing the panel is about, or under the sign for the next page.
- A Claude viewer finds faults; it never proves that something is clear. That takes Ahmad or another person.

## Making one

1. **One sentence**: what does he know or feel afterwards that he did not before? One sentence for each shot as well. A shot that tells nothing new goes.
2. **Shot list**: seconds, one drawing, the *one* thing that moves, the sound. Wide and close take turns. An eye, then what it sees.
3. **Time**: long at first (5 s and more), shorter toward the blow, silence, then long again, twice as long down as up. Reaction 1-2 s, new place 2-4 s, fast blow 0.3-0.5 s.
4. **Moving sketch with sound** as a page like `film.html`: `draw(t)` depends on the second only. `bash Tools/watch/filmsheet.sh "1,3,5"` lays it out. Then play it to the end, once, for real.
5. **Cold viewer** (`player-buyer`), silent, sees only the sheet: "tell me what happened, who is he, what do you want now". What he cannot tell is not in the film, whatever we meant.
6. Change, show it to a *new* one. Then `story-lead` and `art-lead`. Then Ahmad. Only then the final drawings.

## Rules

- The King is a magpie with three tall feathers, later with a crown. No other bird has them. The player is the smallest bird, all black, with fire in its cracks. The others are round and white.
- The great tree always stands in the same place on the screen.
- Warm is alive, grey is cold. Colour in a film means what it means in the game.
- The light has one tune, five notes. In a film it is broken off. It is finished by the player.
- Short words, said plainly. The film without words was understood by nobody who counts.
- Nothing flashes more than three times in a second.

## Into Unity

- Inside the engine, not a video file. Sprites in layers, one parent for each shot, one Timeline (`com.unity.timeline` is installed), built by an editor script like the regions are.
- The last shot *is* the first room: same camera, same place, same light. No cut, no loading screen. Load the room behind the film, through `GameManager.LoadSceneRoutine`, so that the run timer stays fair.
- While it runs: `UIState.CutsceneActive = true`. Take control back only at the end, with a signal. The player must never be able to be hit in a scene.
- Skipping: a tap only shows the hint, holding for one second skips, on keyboard and gamepad (`GameInput`). Pausing works. Skipping lands on exactly the same state as watching.
- Seen once is stored in the save; a second time it is short or gone.
- Then `Watcher` records it from the running game, with sound, and the sheet is compared with the sketch.

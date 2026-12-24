---
name: ashenlum-films
description: How a film or story scene for Ashenlum is made, from the one sentence to the moment the player gets control back. Use for the opening, boss entrances, saving a bird, the turn, the endings, the trailer, or whenever a scene without play is planned, drawn, timed, given sound or put into Unity.
---
# Films in Ashenlum

What we learned and from where: `Docs/STUDY.md` 1, 7, 8, 11. The story: `Docs/GAME.md` 3-5. The worked example: `Docs/concept/film.html`.

## First: does it have to be a film?

If the player can do it himself, he does it. A film is only for what he cannot do: be small, be too late, remember. In the whole game no more than about eight minutes, and shots are used again.

| Kind | Length | Where it runs |
| --- | --- | --- |
| Film (opening, turn, endings) | 40-70 s | Its own drawings, ends in the picture the game begins with |
| Entrance (boss, new region) | 3-6 s | In the room, the camera moves, he stands. Second time: under 1 s |
| Small scene (a bird wakes) | 2-8 s | In the room, he can still move |

## Making one

1. **One sentence**: what does he know or feel afterwards that he did not before? One sentence for each shot as well. A shot that tells nothing new goes.
2. **Shot list**: seconds, one drawing, the *one* thing that moves, the sound. Wide and close take turns. An eye, then what it sees.
3. **Time**: long at first (5 s and more), shorter toward the blow, silence, then long again, twice as long down as up. Reaction 1-2 s, new place 2-4 s, fast blow 0.3-0.5 s.
4. **Moving sketch with sound** as a page like `film.html`: `draw(t)` depends on the second only. `bash Tools/watch/filmsheet.sh "1,3,5"` lays it out. Then play it to the end, once, for real.
5. **Cold viewer** (`player-buyer`), silent, sees only the sheet: "tell me what happened, who is he, what do you want now". What he cannot tell is not in the film, whatever we meant.
6. Change, show it to a *new* one. Then `story-lead` and `art-lead`. Then Ahmad. Only then the final drawings.

## Rules

- The Keeper always has three tall feathers, later golden: the crown. No other bird has them.
- The great tree always stands in the same place on the screen.
- Warm is alive, grey is cold. Colour in a film means what it means in the game.
- The light has one tune, five notes. In a film it is broken off. It is finished by the player.
- No words, or eight at most. Nobody explains.
- Nothing flashes more than three times in a second.

## Into Unity

- Inside the engine, not a video file. Sprites in layers, one parent for each shot, one Timeline (`com.unity.timeline` is installed), built by an editor script like the regions are.
- The last shot *is* the first room: same camera, same place, same light. No cut, no loading screen. Load the room behind the film, through `GameManager.LoadSceneRoutine`, so that the run timer stays fair.
- While it runs: `UIState.CutsceneActive = true`. Take control back only at the end, with a signal. The player must never be able to be hit in a scene.
- Skipping: a tap only shows the hint, holding for one second skips, on keyboard and gamepad (`GameInput`). Pausing works. Skipping lands on exactly the same state as watching.
- Seen once is stored in the save; a second time it is short or gone.
- Then `Watcher` records it from the running game, with sound, and the sheet is compared with the sketch.

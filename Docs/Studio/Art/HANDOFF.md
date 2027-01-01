# Art handed over, 2027-01-01 (نور; drawn by ديما and سامر)

Seen only in mock-ups built from the real screens, NOT in Unity. Nothing in Assets was changed.

## ديما: Scavenger and Pegion (`dima/`)
- Replace `Assets/Sprites/Pixel/Foes/<Name>.png` and `Tools/art/pixel/sheets/foes/<Name>.json`. Frame names and order are the old ones.
- Cells and foot points changed: Scavenger 76x56 at 26,41 (foot point as before); Pegion 54x48 at 29,28. Third round: walking Scavenger 28-31 dots high, the hero is 31.
- Put the entries of `Clips_walk.json` into `sheets/foes/Clips.json` (Walk 100, Chase 58), or the feet slide.
- Bodies are fuller: run `flesh.py` again and check the hit boxes, walking and standing ones too. Bite reach stays 50 / 12 / 2.
- `small_foes.py` / `foes.py` would draw the old ones again: do not run them for these two.

## سامر: Emberfall (`samer/Emberfall/`)
- 6 back sheets and `LedgesEmberfall.png`: same names and sizes, replace.
- `back_open_1` has to follow 0.8 (was 0.9), in `world_Emberfall.json` and in the scene. The landmarks are placed for that.
- `supports.json` + `support_*.png`: what holds the 10 platforms. Units, lower left corner; tiled pieces repeat upward. Behind ground and ledges, before the back sheets. Pictures only, no colliders.
- `world.py Emberfall back`, `ledges.py` would bring the old ones back.

## سامر: Town (`samer/Town/`)
- 14 files for `Assets/Sprites/Pixel/Places/Town/`, same names and sizes, replace. `town.py` would bring the old ones back.

## Look at it in the game
Hero in front of the torn house and the lit house; the Scavenger in the dark arcade; the first screen after the fall. Send نور real screens of these.
Still weak: bridges, nets and the great branch of the town keep the old colours; the Scavenger's hanging arm is small and blurs in the bite.

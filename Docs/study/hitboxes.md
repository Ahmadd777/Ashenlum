# Hit boxes measured against the pictures (2026-12-27, after "the hit boxes feel strange")

Tools: `Tools/watch/boxes.py`, `hero_boxes.py`, `box_sheets.py` draw the real boxes (dumped from Unity to `Temp/boxes.json`) over every picture. Green = can be hit, red = hurts.

## Found
1. **Hero, side blow:** the arc reaches from y -0.8 to 2.1, the box only from -0.67 to 0.66. The upper half of the arc hit nothing. Box 2.76 long, arc 2.4.
2. **Hero, blow up:** arc x -1.0..1.9, box only 1.34 wide. **Down:** arc ends at y -1.4, box at -2.37: hits a whole unit below the blade.
3. **Hero, time:** right as it was. `PixelHero` starts a blow on the picture with the arc (`HitFrame`), and the box is live from that moment. The only gap: the arc is seen for 140 ms, the box lived 100. (First written here as "the hit comes before the arc": wrong, read from the sheet's times alone.)
4. **Weapons:** the box follows reach (spear 1.6, fists 0.6), the picture is always the same sword.
5. **Every creature:** one fixed box on the chest. Bent down, lunging, stuck or lying, the head is outside of it, and the box stands in the air: Gardener snip/stuck, Ice Crane stab/stuck, Weigher stuck, First Gardener snip/stuck, Two Eyes flop, Old Guard heap, Slider dive, Ink Heron cross, Lamp Eater rise. (Waker, Matriarch and the fallen Stilt Priest already moved their box by their own code; coarse, but not wrong. The fixed boxes in the pictures of `box_sheets.py` are therefore not the whole truth for these three.)
6. Boxes that hurt and are bigger than the picture: Anchor Man (1.1 under the floor), Waker beak (1 too high).

## Rule from now on
- What can be hit is what is drawn: `Flesh` changes its shape with every picture (thin things such as feathers, chains and handles left out). The old box stays only for walking and standing.
- What hurts him is a little smaller than the picture, what he hits is a little bigger. Never the other way round.
- A blow counts from the picture on which the arc is drawn, not earlier.

## Measured afterwards (test player only, no person yet)
- Weigher 43.5 s and 42.2 s (before: one run, 90.9 s): his head hangs in front of the old box. Life 84 -> 125, not played again yet. First Gardener 93 s, he has 63 left. Waker: he lost with the Waker at 6 life.
- Not tried: street and sky creatures.
- Every weapon has its own picture of the blow since then (`armed` in `small_hero.py`): same reach and width as in `Assets/Data/Weapons`. Change a weapon there and the picture has to be made again. Still the sword: standing, running and jumping with the spear or the fists.
- A new creature: `py -3 flesh.py look` in `Tools/art/pixel`, look at `Temp/flesh_<n>.png`.
- Down strike, 15 s each on one spitter in the glass house, by script: new shape 7 and 10 hops, old box 6; longest chain 3 every time. The shorter reach costs nothing there. Low and moving creatures not tried.
- Weigher with 125 life: 63.6 s, he has 84 left (one run). Matriarch (145 life): won in 112 s, he has 23 left.
- Lamp Eater won in 70 s, 40 life left (before 95 s, 24). Other Self won in 65 s, 1 life left (before 97 s, 33): shorter and harder, all blows that hit him were drawn blades. Librarian 88 s, 52 left (before 117 s, 16). One run each: luck is in all of these.

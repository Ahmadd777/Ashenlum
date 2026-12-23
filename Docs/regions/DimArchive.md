# Dim Archive: what was built (2026-12-23)

**The dark eats light.** Away from a lamp the player loses health; oil lamps must be struck to burn. Dying is close here, and so is power.
Scene `DimArchive`, built by `ArchiveBuilder`, creatures by `RegionFoes.Archive`.

| # | Room | Area (x, y) | Job |
| --- | --- | --- | --- |
| 1 | Reading Hall | -24..12, 0..14 | Way in from the Spires, lit |
| 2 | The Stacks | 13..60, 0..24 | First dark between two lamps |
| 3 | Keeper's Rest | 61..78, 0..12 | Rest |
| 4 | The Well | 79..97, -36..14 | Down from lamp to lamp |
| 5 | Forgotten Shelf | 58..78, -19..-10 | Secret: strength |
| 6 | Drowned Aisle | 98..152, -40..-20 | Spikes and Ink Wraiths |
| 7 | The Catalogue | 153..173, -36..6 | Back up |
| 8 | Before the Desk | 174..193, -4..7 | Rest |
| 9 | The Last Desk | 200..241, -4..13 | Hollow Librarian, 250 health. Gives **Lantern** and strength |
| 10 | Lake Door | 248..275, -4..11 | Way out to the Mirror Lake |

Ink Wraith: a flat one must not touch the player (`solid.excludeLayers`), or it shoves him into the spikes and never rises.

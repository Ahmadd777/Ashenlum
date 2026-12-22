---
name: ashenlum-new-item
description: Design and add a talisman, shop good, upgrade, collectible or other item to Ashenlum, and price it in lumens. Use when Ahmad asks for new items, talismans, things to buy, or says money is not worth collecting.
---

# New item for Ashenlum

Read `Docs/DESIGN_COMBAT_ECONOMY.md` §4 (sinks and the pricing rule) and the talisman list
in `Docs/GDD.md` first.

## 1. Pick the kind

| Kind | Code pattern |
| --- | --- |
| Talisman (equipped at rest points) | `Talisman : ShopGood`, `TalismanType` enum, effect applied where similar effects are |
| Permanent upgrade (strength, notches, heal) | `ShopGood` subclass like `StrengthUpgrade` (levels, rising cost) |
| Insurance / consumable | like `LumenBundle` |
| Map / marker | see `DESIGN_COMBAT_ECONOMY.md` §5 |
| World pickup | an `Interactable` or trigger that grants through the same path as the shop |

## 2. Design rules

- It must create a **choice**. "+10% damage, no downside" is not a choice. Prefer effects
  that bend the stability rules or trade safety for power.
- One sentence the player understands without numbers, then the numbers.
- Price: a region's shop costs about 1.5× the lumens a thorough player finds there. Early
  cheap items (area map, first notch) so the first lumens feel useful.
- Talismans cost notches; strong ones cost more.

## 3. Build

- Asset under `Assets/Data/...`, registered in `GameAssetDatabase`.
- Saved state in `GameRunProfile` + `RunSave` + `ToSave`/`ApplySave`; old saves load fine.
- Shop description and the real effect read the **same field** (see the comment in
  `PlayerCombat` about strength drifting apart).
- Icon through `Docs/ART_PIPELINE.md` prompt template, logged in `Docs/ASSET_LOG.md`.

## 4. Finish

"How to test in Unity" (F1 cheat menu for lumens), add it to the GDD list, commit on a
feature branch.

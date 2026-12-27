# GREY TRY-OUT of the last phoenix, joint one: the neck (Docs/regions/Bones.md, "The boss"). Nothing in the game leads here yet.
#   py -3 bird.py -> Assets/Sprites/Pixel/Places/Bird, place_Bird.json
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic
from street_foes import ROOT
from bone_look import bone, NEAR, MID, FAR
D, WIDE, HIGH, C = 16, 44, 108, 22; OUT = f'{ROOT}/Assets/Sprites/Pixel/Places/Bird'; os.makedirs(OUT, exist_ok=True); art = {}
book = dict(box=[0, 0, WIDE, HIGH], start=[6., 6.9], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[dict(name='The Neck', at=[0, 0, WIDE, HIGH], view=[0, 0, WIDE, HIGH])], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def piece(name, W, H, fn):
    w.size(int(W), int(H)); p = Pic(); fn(p); a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def put(name, x, y, order): book['pieces'].append(dict(file=name, at=[float(x), float(y)], order=order, follow=0.))
def stand(name, pts, through=False): book['solids'].append(dict(name=name, line=[float(v) for q in pts for v in q], through=through, closed=False))
piece('night', WIDE * D, HIGH * D, lambda p: p.put(w.xx >= 0, '3a1030')); put('night', 0, 0, -30)
piece('neck', 8 * D, 56 * D, lambda p: [bone(p, [(44, y), (64, y + 3), (84, y)], [15, 19, 15], MID, y, crack=False) for y in range(20, 56 * D, 38)]); put('neck', C - 4, 0, -10)
piece('ground', WIDE * D, 6 * D, lambda p: (p.put(w.yy >= 0, NEAR[2]), p.put(w.yy < 5, NEAR[5]))); put('ground', 0, 0, 1); stand('ground', [(0, 6), (WIDE, 6)])
stand('left', [(1, 6), (1, HIGH)]); stand('right', [(WIDE - 1, 6), (WIDE - 1, HIGH)])
piece('vertebra', 88, 40, lambda p: (bone(p, [(12, 14), (44, 17), (76, 14)], [10, 12, 10], NEAR, 4, crack=False), p.put((w.yy < 6) & (w.yy > 1) & (w.xx > 8) & (w.xx < 80), NEAR[5]), bone(p, [(44, 20), (43, 36)], [7, 2], NEAR, 5, crack=False)))
def knot(p, k, dead=False):
    r = np.hypot(w.xx - 16, w.yy - 16) - k; p.put(r < 14 - k, NEAR[1]); [p.put(r < a, c) for a, c in zip((11, 9, 6, 4), ('43203e', '30112c', '30112c', '43203e') if dead else ('8a2a1c', 'd8541e', 'f8922e', 'ffe08a'))]
for i, k in enumerate((0, .7, 1.4, .7)): piece(f'knot_{i}', 32, 32, lambda p: knot(p, k))
piece('knot_dead', 32, 32, lambda p: knot(p, 0, True))
piece('lid', 42 * D, D, lambda p: (p.put(w.yy >= 0, NEAR[2]), p.put(w.yy < 4, NEAR[5])))
piece('feather', 48, 16, lambda p: (p.put((w.yy > 1) & (w.yy < 14), 'b8a0a8'), p.put((w.yy > 6) & (w.yy < 9), NEAR[5])))
piece('blaze', 42 * D, 14 * D, lambda p: [p.put(((w.xx // 3 + w.yy // 5) % 2 == 0) & (w.yy > 14 * D - h), c) for h, c in ((224, 'a02418'), (150, 'e8641e'), (70, 'ffd070'))])
piece('embers', 42 * D, 2 * D, lambda p: [p.put(w.yy > 32 - h - 5 * np.abs(np.sin(w.xx * f)), c) for h, f, c in ((24, .21, 'a02418'), (15, .33, 'e8641e'), (6, .27, 'ffd070'))])
piece('jaw_open', 5 * D, 5 * D, lambda p: p.put((w.xx > 34) & (w.xx < 46) & (w.yy > 40), MID[3]))
piece('jaw_closed', 5 * D, 5 * D, lambda p: (p.put(np.hypot(w.xx - 40, w.yy - 80) < 56, NEAR[2]) if False else None, p.put((np.hypot((w.xx - 40) / 40, (w.yy - 80) / 58) < 1), NEAR[4]), p.put((np.hypot((w.xx - 40) / 40, (w.yy - 80) / 58) < .8), '1a0818')))
# how high, where in its round it begins (0..1), seconds for one round, whether it carries a knot of fire, which way it turns.
# One beat for all: the next one of the same way keeps its distance, one that turns against it is in reach for less than a second in every round.
# A jump from one to the next takes a second, so each comes a second (.16 of a round) after the one below: the neck is a song he climbs to.
book['rings'] = dict(middle=float(C), wide=15.5, bones=[v for i, (joint, way) in enumerate(((0, 1), (1, 1), (0, -1), (0, -1), (1, 1), (0, 1), (0, -1), (1, -1))) for v in (11 + 5.5 * i, round((1 - .16 * i) % 1, 2), 6., float(joint), float(way))])
json.dump(book, open(f'{ROOT}/Tools/art/pixel/place_Bird.json', 'w'), indent=0); print(len(art), 'pictures')

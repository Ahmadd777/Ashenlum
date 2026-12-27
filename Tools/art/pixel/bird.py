# The last phoenix (Docs/regions/Bones.md, "The boss"): from below neck, wing, throat, crest. It stands on the brow in the scene Bones: bones.py takes in what is written here.
#   py -3 bird.py -> Assets/Sprites/Pixel/Places/Bones/bird_*, place_Bird.json (then run bones.py)
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic
from street_foes import ROOT
from bone_look import bone, vertebra, flames, spline, NEAR, MID, FAR
D, WIDE, HIGH, C = 16, 44, 120, 22; DX, DY = 60, 108                         # it stands on the brow of the region: its own zero lies there
OUT = f'{ROOT}/Assets/Sprites/Pixel/Places/Bones'; os.makedirs(OUT, exist_ok=True); art = {}
book = dict(box=[0, 0, WIDE, HIGH], start=[6., 6.9], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[dict(name='The Neck', at=[0, 0, WIDE, HIGH], view=[0, 0, WIDE, HIGH])], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def piece(name, W, H, fn):
    w.size(int(W), int(H)); p = Pic(); fn(p); a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/bird_{name}.png'); art[name] = im
def put(name, x, y, order): book['pieces'].append(dict(file='bird_' + name, at=[float(x) + DX, float(y) + DY], order=order, follow=0.))
def stand(name, pts, through=False): book['solids'].append(dict(name=name, line=[float(v) for q in pts for v in (q[0] + DX, q[1] + DY)], through=through, closed=False))
noise = w.noise
# ==== BEHIND: the higher he comes, the further he leaves the fire below and the more stars there are ====
def night(p):                                                                    # goes on where the sky over the cage ends
    n = noise(120, 3, 3); g = 1 - w.yy / w.H; p.put(w.xx >= 0, '1e0a26'); p.put(n > .5, '2a0e30'); p.put(n > .62, '381440')
    r = np.random.default_rng(5)
    for _ in range(300): x, y = int(r.integers(0, w.W)), int(w.H * r.random() ** 1.4); p.put((w.xx == x) & (w.yy == y), 'c98a9a' if r.random() < .7 else 'ffe0c0')
piece('night', WIDE * D, HIGH * D, night); put('night', 0, 0, -30)
def neck(p):                                                                     # it bends a little, as something does that is just getting up
    H = w.H
    for k, y in enumerate(range(H + 10, -30, -37)): vertebra(p, 88 + 16 * np.sin(y / 190.), y, 1.45, MID, 40 + k % 16, lit=k % 5 == 2)
piece('neck', 11 * D, 52 * D, neck); put('neck', C - 5.5, 4, -10)
def cords(p):                                                                    # sinews that hang beside the neck, and the plucked quills that stand off it
    for i, x in enumerate((60, 150, 250, 450, 560, 650)):
        q = [(x, -20), (x + 24 * np.sin(i), 260), (x - 18, 560), (x + 10, w.H + 20)]; bone(p, q, [4, 3, 3.4, 4], FAR, 70 + i, crack=False); s = spline(q, 120)
        for k in range(8, 116, 6): a = (-1) ** (k // 6); bone(p, [tuple(s[k]), (s[k][0] + a * 20, s[k][1] + 16), (s[k][0] + a * 36, s[k][1] + 40)], [2.4, 1.6, .5], FAR, k, crack=False)
piece('cords', WIDE * D, 52 * D, cords); put('cords', 0, 4, -20)
def shoulder(p):                                                                 # the arm of the wing goes over the whole room behind him
    bone(p, [(352, 300), (350, 200), (340, 120), (330, 40)], [44, 26, 24, 40], MID, 50); bone(p, [(330, 44), (200, 30), (90, 70), (-30, 60)], [36, 17, 15, 22], MID, 51); bone(p, [(352, 44), (480, 26), (600, 66), (740, 58)], [36, 17, 15, 22], MID, 52)
    for i in range(7):
        for f in (-1, 1): x = 352 + f * (96 + i * 42); y = 60 + 6 * np.sin(i); bone(p, [(x, y), (x + f * 10, y + 70), (x + f * 4, y + 150), (x - f * 14, y + 205 - i * 4)], [6, 5, 3.4, .8], FAR, 53 + i, crack=False)
piece('shoulder', WIDE * D, 16 * D, shoulder); put('shoulder', 0, 56, -20)
def gullet(p):                                                                   # the inside of the throat: ring over ring, and light from below
    n = noise(60, 2, 8); g = w.yy / w.H + (n - .5) * .2; p.put(w.xx >= 0, '1e0a26'); [p.put(g > a, c) for a, c in ((.3, '2a0e2c'), (.62, '461334'), (.84, '6a1f36'))]
    for k in range(-3, 7): y = -14 + k * 38; bone(p, [(-20, y + 120), (110, y + 46), (352, y), (594, y + 46), (724, y + 120)], [9, 7, 6, 7, 9], FAR, 90 + k, crack=False)
piece('gullet', WIDE * D, 16 * D, gullet); put('gullet', 0, 72, -20)
def head_(p):                                                                    # the crest: he stands on its brow, and it looks at him with the one eye that is left
    X, Y = w.xx, w.yy
    for k in range(6): bone(p, [(170 - 8 * k, 300 - 22 * k), (104 - 12 * k, 220 - 20 * k), (78 - 9 * k, 140 - 14 * k), (120 + 6 * k, 74 - 11 * k)], [9, 8, 5, 1.2], FAR, 7 + k, crack=False)
    bone(p, [(190, 300), (300, 230), (420, 260)], [92, 118, 84], MID, 4, crack=False); bone(p, [(420, 250), (560, 300), (690, 430)], [74, 46, 10], MID, 5, crack=False); bone(p, [(400, 350), (520, 376), (620, 440)], [22, 16, 4], MID, 6, crack=False)
    e = np.hypot((X - 356) / 1.18, Y - 246); p.put(e < 50, MID[0]); p.put(e < 44, '14061c'); p.put(e < 17, '7a2418'); p.put(e < 13, 'd8541e'); p.put(e < 8, 'ffb648'); p.put((np.abs(X - 356) < 2) & (np.abs(Y - 246) < 9), '2a0e2c')
    m = np.hypot((X - 520) / 2.6, Y - 300) < 7; p.put(m, '14061c')                # the nostril
    for k in range(5): p.line([(250 + k * 13, 130 + k * 3), (236 + k * 20, 172 + (k % 2) * 16), (256 + k * 15, 205)], MID[1])
piece('head', WIDE * D, 28 * D, head_); put('head', 0, 88, -20)

# ==== WHAT HE STANDS ON: always the lightest thing in the picture ====
def beam(p):
    W = w.W; bone(p, [(18, 17), (W * .33, 16), (W * .66, 16), (W - 18, 17)], [13, 14, 14, 13], NEAR, 81); [bone(p, [(x, 14), (x + f * 4, 26), (x + f * 2, 36)], [11, 13, 9], NEAR, 83, crack=False) for x, f in ((14, 1), (W - 14, -1))]; p.put((w.yy >= 2) & (w.yy < 6) & (w.xx > 6) & (w.xx < W - 6), NEAR[5])
# The right wall is open at the top: that is the way on, over the ledge that is there once it lies down.
stand('bird left', [(1, 6), (1, HIGH)]); stand('bird right', [(WIDE - 1, 6), (WIDE - 1, 104)]); stand('bird right above', [(WIDE - 1, 111), (WIDE - 1, HIGH)])
piece('lid', 42 * D, 3 * D, beam)
def ride(p):                                                                     # a vertebra from the front, flat enough above to stand on
    vertebra(p, 48, 22, .92, NEAR, 4); bone(p, [(48, 32), (47, 42), (48, 50)], [7, 4, 1], NEAR, 5, crack=False); bone(p, [(9, 9), (48, 8), (87, 9)], [6, 6.5, 6], NEAR, 6, crack=False); p.put((w.yy > 1) & (w.yy < 5) & (w.xx > 7) & (w.xx < 89), NEAR[5])
piece('vertebra', 96, 54, ride)
def knot(p, k, dead=False):
    r = np.hypot(w.xx - 16, w.yy - 16) + 3 * noise(6, 1, 2) - k; p.put(r < 15.5 - k, NEAR[1]); cols = ('43203e', '30112c', '30112c', '43203e') if dead else ('8a2a1c', 'd8541e', 'f8922e', 'ffe08a'); [p.put(r < a, c) for a, c in zip((12.5, 10, 7, 4.4), cols)]
for i, k in enumerate((0, .7, 1.4, .7)): piece(f'knot_{i}', 32, 32, lambda p: knot(p, k))
piece('knot_dead', 32, 32, lambda p: knot(p, 0, True))

# ==== WHAT HURTS ====
def feather(p, s):                                                               # burned to the quill, and its edge still glows. Its head goes first, the rest trails behind
    r = np.random.default_rng(s); W = w.W; mid = 10; X, Y = w.xx, w.yy; u = np.clip((X - 20) / (W - 24.), 0, 1); wide = 8.6 * np.minimum(1, u * 5) ** .6 * np.clip((1 - u) * 1.7, 0, 1) ** .6
    barb = (X - np.abs(Y - mid) * 1.3).astype(int); torn = np.array([r.random() < .22 for _ in range(W + 40)])[(barb // 4 + 20) % (W + 40)]
    m = (np.abs(Y - mid) < wide) & (X > 20) & ~torn; p.put(m, '945a66'); p.put(m & (barb % 4 == 0), '5e2f4c'); p.put(m & (Y < mid) & (barb % 4 == 2), 'c49088')
    e = m & (np.abs(Y - mid) > wide - 1.6) & (X > 52); p.put(e, 'c8451e'); p.put(e & (barb % 4 < 2), 'ffb03a')
    bone(p, [(7, mid), (30, mid), (W - 8, mid + 1)], [5, 2, .5], NEAR, s, crack=False)
for s in range(4): piece(f'feather_{s}', 112, 20, lambda p: feather(p, s))
def blaze(p, f):
    H = w.H
    for y0, c, b in ((70, '7a1e24', 3.2), (110, 'a8301e', 2.6), (150, 'e8641e', 2.1), (186, 'ffb03a', 1.5), (216, 'ffe89a', 1.)): flames(p, y0, 10 * f + int(y0), c, b)
for f in range(4): piece(f'blaze_{f}', 42 * D, 14 * D, lambda p: blaze(p, f))
for f in range(4): piece(f'embers_{f}', 42 * D, 3 * D, lambda p: [flames(p, y0, 7 * f + y0, c, b) for y0, c, b in ((26, 'a8301e', .75), (33, 'e8641e', .6), (40, 'ffb03a', .45), (45, 'ffe89a', .3))])
def jaw(p, shut):                                                                # two halves of a beak in the ground. Shut they are a roof
    for f in (-1, 1):
        q = [(40 + f * 36, 82), (40 + f * 37, 50), (40 + f * 25, 20), (40 + f * 1, 8)] if shut else [(40 + f * 30, 84), (40 + f * 38, 66), (40 + f * 39, 50), (40 + f * 36, 38)]
        if shut and f < 0: s = np.array(spline([(76, 82), (77, 50), (65, 20), (40, 8), (15, 20), (3, 50), (4, 82)], 80)); inside = np.zeros_like(p.m); [inside.__ior__((np.abs(w.xx - 40) < 36 * np.sqrt(max(0, 1 - ((82 - y) / 74.) ** 2))) & (w.yy == y)) for y in range(8, 82)]; p.put(inside, '14061c')
        bone(p, q, [8, 7.5, 6.5, 6] if shut else [8, 7, 5, 1.5], NEAR, 95 + f, crack=False)
        for k in range(4): t = .2 + k * .2; s = spline(q, 60)[int(t * 59)]; bone(p, [(s[0] - f * 4, s[1]), (s[0] - f * 9, s[1] + 2), (s[0] - f * 13, s[1] + 5)], [2.6, 1.8, .6], NEAR, k, crack=False)
piece('jaw_open', 5 * D, 5 * D, lambda p: jaw(p, False)); piece('jaw_closed', 5 * D, 5 * D, lambda p: jaw(p, True))
# how high, where in its round it begins (0..1), seconds for one round, whether it carries a knot of fire, which way it turns.
# One beat for all: the next one of the same way keeps its distance, one that turns against it is in reach for less than a second in every round.
# A jump from one to the next takes a second, so each comes a second (.16 of a round) after the one below: the neck is a song he climbs to.
# ==== THE END: the eye goes to sleep and the first new feather grows ====
def asleep(p, k):
    X, Y = w.xx - 56, w.yy - 52; e = np.hypot(X / 1.18, Y); low = (-14, 12, 60)[k] + 7 * np.cos(X / 34.); m = (e < 46) & (Y < low); p.put(m, MID[3]); p.put(m & (Y < -26 + 5 * np.cos(X / 20.)), MID[4]); p.put(m & (Y > 20 + 6 * np.cos(X / 24.)), MID[2]); [p.put(m & (np.abs(Y - v - 9 * np.cos(X / 30.)) < 1), MID[2]) for v in (-28, -16, -4)]; p.put(m & (Y > low - 3), MID[0]); p.put(m & (Y > low - 6) & (Y <= low - 3), MID[5])
    if k == 2: p.put((e < 46) & (np.abs(Y - 14 - 9 * np.cos(X / 30.)) < 2), MID[0])
for k in range(3): piece(f'asleep_{k}', 112, 104, lambda p: asleep(p, k))
def young(p):
    q = [(22, 92), (22, 62), (27, 30), (38, 5)]; s = spline(q, 160)
    for i in range(36, 158, 2):
        L = 17 * np.sin(np.pi * min(1., (i - 26) / 134.)) ** .7
        for f in (-1, 1): p.line([tuple(s[i]), (s[i][0] + f * L * .8, s[i][1] - L * .5)], ('d8541e', 'f8922e', 'ffb648')[(i // 2 + f) % 3], 2)
    for a, b in zip(s[:-1], s[1:]): p.line([tuple(a), tuple(b)], 'fff0c0', 2)
piece('young', 60, 96, young)
def ledge(p): bone(p, [(12, 14), (60, 13), (150, 13)], [11, 12, 12], NEAR, 88); p.put((w.yy >= 1) & (w.yy < 5) & (w.xx > 6), NEAR[5])
piece('ledge', 8 * D, 32, ledge)

book['rings'] = dict(middle=float(C + DX), wide=15.5, bones=[v for i, (joint, way) in enumerate(((0, 1), (1, 1), (0, -1), (0, -1), (1, 1), (0, 1), (0, -1), (1, -1))) for v in (DY + 11 + 5.5 * i, round((1 - .16 * i) % 1, 2), 6., float(joint), float(way))])
json.dump(book, open(f'{ROOT}/Tools/art/pixel/place_Bird.json', 'w'), indent=0); print(len(art), 'pictures')

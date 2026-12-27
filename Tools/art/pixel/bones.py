# THE BIRD OF BONES (Docs/regions/Bones.md): drawn and described in one step. He comes in at the tail, climbs the rib cage away from the fire and leaves through the skull.
#   py -3 bones.py      (in this folder)  -> Places/Bones, place_Bones.json, Temp/places/Bones.png, Temp/route/bones.txt      then in Unity: PlaceBuilder.Bones()
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import worlds as w
from worlds import Pic, noise
from bone_look import bone, vertebra, NEAR, MID, FAR
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Bones'); os.makedirs(OUT, exist_ok=True)
D = 16; C = 60; WIDE, HIGH, SKY = 104, 228, 140; art = {}                                   # C: where the cage begins. It is 44 wide
book = dict(box=[0, 0, WIDE, HIGH], start=[8., 8.9], back=[], drift=[dict(colour='f8922e', count=26, x=.1, y=.9, size=1)], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def piece(name, W, H, fn):
    w.size(int(W), int(H)); p = Pic(); fn(p); a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def put(name, x, y, order): book['pieces'].append(dict(file=name, at=[float(x), float(y)], order=order, follow=0.))
def stand(name, pts, through=False, closed=False): book['solids'].append(dict(name=name, line=[float(v) for q in pts for v in q], through=through, closed=closed))
tops = []

# ==== BEHIND: the night, his neck and skull far away, the spine and the ribs ====
def night(p):
    n = noise(150, 3, 3); g = 1 - w.yy / w.H
    p.put(w.xx >= 0, '94303a'); [p.put(g + (n - .5) * .16 > a, c) for a, c in ((.02, '742238'), (.09, '5a1936'), (.2, '461334'), (.36, '360f30'), (.56, '2a0e2c'), (.78, '1e0a26'))]
    for x, y in np.random.default_rng(5).integers(0, (w.W, 1500), (170, 2)): p.put((w.xx == x) & (w.yy == y), 'c98a9a')
# One sky, cut in two only because it is too wide for one picture: the left part hangs over the passage.
piece('night', (WIDE + 52) * D, SKY * D, night); whole = art['night']
for name, l, r in (('night_left', 0, 52 * D), ('night', 52 * D, whole.width)): art[name] = whole.crop((l, 0, r, whole.height)); art[name].save(f'{OUT}/{name}.png'); put(name, l / D - 52, 0, -30)
def skull(p):
    from bone_look import spline
    for i, (x, y) in enumerate(spline([(10, 470), (30, 330), (96, 190), (190, 120), (290, 84), (392, 66)], 38)): s = .95 - i * .011; bone(p, [(x - 13 * s, y + 9 * s), (x, y), (x + 9 * s, y - 14 * s)], [5 * s, 11 * s, 4 * s], FAR, i, crack=False)
    bone(p, [(392, 60), (424, 54), (452, 62)], [22, 27, 17], FAR, 4, crack=False); bone(p, [(446, 62), (492, 74), (520, 98)], [15, 9, 1.5], FAR, 5, crack=False); bone(p, [(436, 80), (470, 90), (494, 106)], [6, 4, 1], FAR, 6, crack=False)
    e = np.hypot((w.xx - 436) / 1.15, w.yy - 56); p.put(e < 8, '240c28'); p.put(e < 3.2, 'f07a30'); [bone(p, [(396 - 6 * k, 42 - 3 * k), (376 - 13 * k, 24 - 7 * k), (350 - 20 * k, 20 - 8 * k)], [4, 3, .8], FAR, 7 + k, crack=False) for k in range(3)]
# The skull far away is kept for the brow: the first time he sees it, he stands in it.
SEG = 592
def cage(p):                                                                     # one stretch of the cage; it goes on into itself above and below
    for k in range(-3, 9):
        y = k * 74 + 10
        for f in (-1, 1): bone(p, [(352 + f * 20, y), (352 + f * 130, y - 20), (352 + f * 236, y + 22), (352 + f * 292, y + 96), (352 + f * 290, y + 156)], [8, 8, 7.5, 6, 3], MID, 20 + k % 8, crack=False)
    for k in range(-1, 17): vertebra(p, 352, 8 + k * 37, 1., MID, 40 + k % 16, lit=k % 16 in (3, 8, 13))
piece('cage', 44 * D, SEG, cage); [put('cage', C, y, -20) for y in np.arange(0, 111, SEG / D)]
def front(p):                                                                    # the nearest rib on each side stands before him and before the fire
    k = w.W / 2 + 5 * np.sin(w.yy * 2 * np.pi / SEG) ; X = (w.xx - k) / 17.; n = noise(14, 2, 7); m = np.abs(X) < 1; v = np.round(np.clip(2.4 - X * 1.9 + (n - .5) * .8, 0, 4)).astype(int); [p.put(m & (v == c), NEAR[c]) for c in range(5)]
piece('front', 44, SEG, front)
def plumes(p):                                                                   # his tail: a fan of long feathers, bare to the quill
    from bone_look import spline
    for i, (ex, ey, tone) in enumerate(((60, 40, FAR), (20, 250, FAR), (250, 500, FAR), (150, 130, MID), (110, 400, MID))):
        q = [(1000, 60 + i * 8), (760, 30 + ey * .12), (430, ey * .42 + 10), (ex, ey)]; bone(p, q, [13, 9, 5.5, 1.2], tone, 30 + i, crack=False); s = spline(q, 240)
        for k in range(50, 232, 7):                                              # barbs, longest in the middle, on both sides of the quill
            x, y = s[k]; L = 58 * np.sin(np.pi * (k - 30) / 215.); dx, dy = s[k + 4] - s[k]; h = np.hypot(dx, dy); dx, dy = dx / h, dy / h
            for f in (-1, 1): e = (x + dx * L * .8 - f * dy * L * .55, y + dy * L * .8 + f * dx * L * .55); bone(p, [(x, y), ((x + e[0]) / 2 - f * dy * 4, (y + e[1]) / 2 + f * dx * 4), e], [2.6, 2, .5], tone, k, crack=False)
piece('plumes', 60 * D, 34 * D, plumes); put('plumes', 0, 2, -26)
def arm(p):                                                                      # the wing over him: upper arm, elbow, and the long fingers spread
    bone(p, [(960, 330), (820, 200), (700, 120), (610, 70)], [24, 18, 17, 24], MID, 50); bone(p, [(610, 70), (440, 60), (250, 90), (120, 150)], [22, 13, 12, 18], MID, 51)
    for i in range(8): x = 150 + i * 62; y = 128 - i * 9; bone(p, [(x, y), (x - 26 - i, y + 120), (x - 74, y + 230 + 6 * i), (x - 120, y + 300 + 8 * i)], [7, 6, 4, 1], MID if i % 2 else FAR, 52 + i, crack=False)
piece('arm', 60 * D, 30 * D, arm); put('arm', 0, 61, -26)

# ==== WHAT HE STANDS ON: always the lightest thing in the picture ====
def flat(p, a, b, y, r, seed, tones=NEAR): bone(p, [(a, y + r + 1), (a + (b - a) * .33, y + r), (a + (b - a) * .66, y + r), (b, y + r + 1)], [r * .8, r, r, r * .8], tones, seed)
def grown(p, flip):                                                              # a rib out of the wall, thinner towards the end
    q = [(-14, 13), (60, 11), (120, 9), (168, 12)]; q = [(176 - x, y) for x, y in q] if flip else q; bone(p, q, [12, 10.5, 8, 5.5], NEAR, 60 + flip)
piece('rib_l', 11 * D, 34, lambda p: grown(p, False)); piece('rib_r', 11 * D, 34, lambda p: grown(p, True))
def lay(l, r, y, seed=0):                                                        # a loose bone, held from behind by a thinner one that goes to the wall or the spine
    W = int((r - l) * D); n = f'bone_{W}'
    if n not in art: piece(n, W, 34, lambda p: ([bone(p, [(x, 8), (x + .1, 10), (x, 12)], [8, 8, 8], NEAR, 5, crack=False) for x in (9, W - 9)], flat(p, 8, W - 8, 1, 7, 71)))
    put(n, l, y - 32 / D, 1); stand(f'bone {l:.0f} {y:.0f}', [(l, y), (r, y)], True); tops.append((l, r, y))
    c, mid = (l + r) / 2, C + 22
    if abs(c - mid) > 6 and C < c:
        to = C + 1 if c < mid else C + 43; L = abs(to - c); k = f'arm_{int(L * D)}_{int(to > c)}'; WW = int(L * D) + 24
        if k not in art: piece(k, WW, 70, lambda p: bone(p, [(12, 12), (WW * .4, 22), (WW, 62)] if to > c else [(WW - 12, 12), (WW * .6, 22), (0, 62)], [5, 6.5, 8], MID, 9, crack=False))
        put(k, c - .75 if to > c else to, y - 4.6, -3)
def grow(right, y, x0=C): put('rib_r' if right else 'rib_l', x0 + 32 if right else x0 + 1, y - 32 / D, 1); l = x0 + (32 if right else 1); stand(f'rib {y:.0f}', [(l, y), (l + 11, y)], True); tops.append((l, l + 11, y))
def broad(l, r, y, name):                                                        # a whole bone from side to side: hip, collarbone
    W = int((r - l) * D)
    if name not in art: piece(name, W, 60, lambda p: (flat(p, 26, W - 26, 1, 14, 81), [bone(p, [(x, 14), (x + f * 5, 26), (x + f * 2, 38)], [13, 15, 11], NEAR, 83, crack=False) for x, f in ((16, 1), (W - 16, -1))], p.put((w.yy >= 2) & (w.yy < 7) & (w.xx > 6) & (w.xx < W - 6), NEAR[5])))
    put(name, l, y - 58 / D, 1); stand(f'{name} {y:.0f}', [(l, y), (r, y)], C < l); tops.append((l, r, y))
def pillar(l, y):
    if 'pillar' not in art: piece('pillar', 2 * D + 8, 13 * D, lambda p: ([bone(p, [(x, yy_), (x, yy_ + 1), (x, yy_ + 2)], [9, 9, 9], NEAR, 3, crack=False) for x in (12, 28) for yy_ in (9, 197)], bone(p, [(20, 8), (19, 70), (21, 140), (20, 200)], [15, 13, 13, 15], NEAR, 91)))
    put('pillar', l - .25, y, 1); stand(f'pillar {y:.0f}', [(l, y), (l, y + 13), (l + 2, y + 13), (l + 2, y)], False, True); tops.append((l, l + 2, y + 13))

# ==== THE MARROW ====
def knot(p, k, dead=False):
    r = np.hypot(w.xx - 16, w.yy - 16) + 3 * noise(6, 1, 2) - k; p.put(r < 15.5 - k, NEAR[1]); cols = ('43203e', '30112c', '30112c', '43203e') if dead else ('8a2a1c', 'd8541e', 'f8922e', 'ffe08a'); [p.put(r < a, c) for a, c in zip((12.5, 10, 7, 4.4), cols)]
for i, k in enumerate((0, .7, 1.4, .7)): piece(f'knot_{i}', 32, 32, lambda p: knot(p, k))
piece('knot_dead', 32, 32, lambda p: knot(p, 0, True))
def fire(p, f):
    g = np.random.default_rng(1); x = w.xx[0]
    for y0, big, col in ((34, 1.5, 'a8301e'), (42, 1.1, 'e8641e'), (50, .8, 'ffb03a'), (58, .5, 'ffe89a')):
        top = np.full(w.W, float(y0))
        for _ in range(int(w.W / 12 / big)):
            c = g.uniform(-10, w.W + 10); a = g.uniform(8, 17) * big; hh = g.uniform(8, 32) * big * (.78 + .3 * np.sin(g.uniform(0, 6.28) + f * np.pi / 3)); u = (x - c - 2 * np.sin(c + f * np.pi / 3)) / a; top = np.minimum(top, y0 - hh * np.clip(1 - np.abs(u), 0, 1) ** 1.7)
        p.put(w.yy > np.maximum(top, 1)[None], col)
    for a, c in ((66, 'ffb03a'), (78, 'e8641e'), (100, 'a8301e'), (136, '742238'), (190, '461334')): p.put(w.yy > a + 7 * np.sin(x / 21. + a)[None], c)
for f in range(6): piece(f'fire_{f}', 44 * D, 26 * D, lambda p: fire(p, f))

# ==== THE ROOMS ====
ribs, knots, way = [], [], []
def knot_at(x, y, stop=0., rib_=-1): knots.extend([float(x), y + 1.2, float(stop), float(rib_)])
def folded(y, right): ribs.extend([float(C + 43 if right else C + 1), float(y), 1. if right else 0.]); tops.append((C + 32 if right else C + 1, C + 43 if right else C + 12, y)); return len(ribs) // 3 - 1
def hit(x, right): way.extend([f'run {x - 1.4 if right else x + 1.4}', 'strike 1'])
def go(*xs): way.extend(f'leap {C + x}' for x in xs)
# the tail: long joints that lie in the night. Quiet, nothing hurts, and the first small knot shows what marrow does
broad(0, 26, 8, 'tail_a'); broad(34, 61, 8, 'tail_b'); stand('evening', [(-58, 8), (1, 8)]); stand('evening end', [(-58, 6), (-58, 30)]); stand('tail edge', [(26, 8), (26, 0)]); stand('tail edge 2', [(34, 0), (34, 8)])
# race one
broad(C, C + 44, 8, 'hip'); knot_at(C + 22, 8, 54)
grow(False, 13); lay(C + 17, C + 24, 18); knot_at(C + 23.4, 18, 0, folded(23, True)); pillar(C + 34, 28); lay(C + 14, C + 21, 44); knot_at(C + 14.8, 44, 0, folded(49, False)); lay(C + 40, C + 43, 28.5); lay(C + 40, C + 43, 34.5); lay(C + 27, C + 31, 39.5); lay(C + 26, C + 30, 45.5); lay(C + 30, C + 34, 50.5); lay(C + 17, C + 27, 54); broad(C + 1, C + 39, 60, 'collar')
way += ['run 20', 'leap 40']; hit(C + 22, True); go(8, 20); hit(C + 23.4, True); go(38); way += ['climb 42']; go(35, 18.5); hit(C + 14.8, False); go(8, 20, 24); way += ['look 3']
# race two. Only the knot opens the way on
knot_at(C + 17, 60, 101, folded(65, False)); lay(C + 17, C + 24, 70); lay(C + 34, C + 38, 73); lay(C + 24, C + 28, 77); lay(C + 11, C + 15, 80); lay(C + 1, C + 5, 84); pillar(C + 8, 89); lay(C + 14, C + 18, 86); lay(C + 13, C + 17, 92); lay(C + 13, C + 17, 98)
lay(C + 8, C + 13, 102); lay(C + 18, C + 25, 104); knot_at(C + 24.4, 104, 0, folded(109, True)); broad(C + 5, C + 44, 114, 'brow')
hit(C + 17, False); go(9, 19, 36, 26, 13, 3); way += ['climb 103']; go(9, 21); hit(C + 24.4, True); go(36, 30)
# the left wing: opened out over the night, the only wide place
broad(0, 9, 60, 'wing_a'); broad(15, 61, 60, 'wing_b'); lay(12, 19, 65); lay(24, 31, 69); lay(38, 44, 74); stand('wing end', [(0, 60), (0, 92)])
def feather(p, L, seed): bone(p, [(8, 4), (12, L * .4), (30, L * .75), (62, L - 6)], [6, 5, 3.4, .8], MID, seed, crack=False)
for i in range(9): L = 150 + 18 * (i % 4); piece(f'feather_{i % 4}', 70, L, lambda p: feather(p, L, i)); put(f'feather_{i % 4}', 2 + i * 6.4, 58 - L / D, -2)
for y in np.arange(0, 111, SEG / D):
    for x in (C, C + 44): put('front', x - 44 / D / 2, y, 45)
def wall(x, spans): [stand(f'side {x} {a:.0f}', [(x, a), (x, b)]) for a, b in spans]
wall(C + 1, [(15, 60), (67, 116)]); wall(C + 43, [(0, 116)])
book['bones'] = dict(knots=knots, ribs=ribs, fire=[float(C), 3.], width=44.)
# No deep under the wing: it reaches 40 down, right into the air over the tail.
wall(0, [(23.5, 140)])
book['deeps'] = [dict(name='', at=[25, -8, 35, 1], view=[0, 0, 0, 0])]; book['deep'] = [-4, -40, WIDE + 4, -30]; book['edge'] = [-48, 0, WIDE, HIGH]
book['doors'] = [dict(name='The brow', id='Ascent_2', to='Finish', target='Finish_1', at=[C + 39., 212.9], offset=[4.6, 1.5], size=[.8, 6.])]
book['throats'] = [dict(picture='Glass_Bones', at=[-22., 12.], above=11.5, way=[-1, 0], id='Ascent_1', to='Glass', target='Right_2', enter=[8., 8.1], reach=0.)]
book['rooms'] = [dict(name='The evening', at=[-52, 0, 0, 54], view=[-48, .5, C, 23.5]), dict(name='The Tail', at=[0, 0, C, 54], view=[-48, .5, C, 54]), dict(name='The Rib Cage', at=[C, 0, C + 44, HIGH], view=[C, 0, C + 44, HIGH]), dict(name='The Left Wing', at=[0, 54, C, 92], view=[0, 54, C, 92])]
# The last phoenix stands on the brow (bird.py)
bird = json.load(open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Bird.json'))); book['pieces'] += bird['pieces']; book['solids'] += bird['solids']; book['rings'] = bird['rings']
for q in bird['pieces']: art[q['file']] = Image.open(f"{OUT}/{q['file']}.png")
import props; props.add(piece)
book['things'] = [dict(kind='rest', id='bones_tail', what='', x=48., y=8.), dict(kind='rest', id='bones_brow', what='', x=C + 14., y=114.), dict(kind='money', id='bones_money_0', what='', x=4., y=60.), dict(kind='money', id='bones_money_1', what='', x=41., y=74.)]
# In the wing, never in the race: the fire is enough there
for i, (what, x, y) in enumerate((('Maggot', 40., 60.), ('Old Guard', 22., 60.))): book['things'].append(dict(kind='foe', id=f'bones_foe_{i}', what='Enemies/Bones/' + what, x=x, y=y))

if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Bones.json'), 'w'), indent=0)
    for l, r, y in tops:                                                         # from everywhere in the cage there must be a bone at most 6 above him
        if C <= l and y < 109 and not any(1 < v - y <= 6.01 and b > l - 12 and a < r + 12 for a, b, v in tops): print('NOTHING ABOVE', l - C, y)
    im = Image.new('RGBA', (WIDE * D, HIGH * D))
    def lay_(n, x, y): q = art[n]; x0, y0 = int(x * D), int((HIGH - y) * D) - q.height; im.alpha_composite(q.crop((max(0, -x0), max(0, -y0), q.width, q.height)), (max(0, x0), max(0, y0)))
    for q in sorted(book['pieces'], key=lambda q: q['order']): lay_(q['file'], *q['at'])
    [lay_('knot_0', knots[i] - 1, knots[i + 1] - 1) for i in range(0, len(knots), 4)]; im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Bones.png'))
    open(os.path.join(ROOT, 'Temp', 'route', 'bones.txt'), 'w').write('\n'.join(['look 1', 'card', 'scene Bones Ascent_1', 'wait 2', 'full', 'film Temp/film/great/c1.mp4', 'wait 1'] + way + ['wait 3', 'look 1', 'cut', 'wait .4']) + '\n')
    print(len(art), 'pictures', len(knots) // 4, 'knots', len(ribs) // 3, 'folding ribs')

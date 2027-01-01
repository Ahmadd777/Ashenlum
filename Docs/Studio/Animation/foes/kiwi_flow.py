# Dima's new Kiwi with more pictures. Her kiwi.py draws; this only gives it more poses and a head that can look back.
#   python3 kiwi_flow.py            -> foes/Kiwi/Kiwi.png, .json, foes/Clips_kiwi.json, and the checks
#   python3 kiwi_flow.py look a b   -> /tmp/t/kl.png, all names that begin with a or b, big
import sys, os, json; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); DIMA = os.path.abspath(os.path.join(HERE, '../../Art/dima')); sys.path.insert(0, DIMA)
import numpy as np; from PIL import Image; from scipy import ndimage as nd
src = open(f'{DIMA}/kiwi.py').read()
def R(a, b, n=1): global src; assert src.count(a) == n, (a, src.count(a)); src = src.replace(a, b)
R('smear=(), neck=1.2):', "smear=(), neck=1.2, d=1, eye=True, grain=True):"); R('t = at(h, ha); u = at(h, ha - gape * 24)', 't = at(h, ha * d, 1, d); u = at(h, (ha - gape * 24) * d, 1, d)')
R("p.dot(ex, ey, EYE); p.dot(ex - 1, ey, INK); p.dot(ex, ey - 1, INK)", "p.dot(ex, ey, EYE if eye else INK); p.dot(ex - d, ey, INK); p.dot(ex, ey - 1, INK)"); R("p.dot(gx, gy, GR1); p.dot(gx + 1, gy, GR2)", "grain and (p.dot(gx, gy, GR1), p.dot(gx + 1, gy, GR2))")
K = dict(__name__='kiwi_more', __file__=f'{DIMA}/kiwi.py'); exec(src[:src.index("if __name__ == '__main__' and")], K); kiwi = K['kiwi']; image = K['image']; OX, OY = K['OX'], K['OY']
# ---- the old names that are drawn better: the foot that comes through goes high and wide behind the standing leg, so the two never lie on each other
ST = [(6, 0, 0), (2, 0, 0), (-2, 0, 0), (-6, 0, 0), (-10.6, 3.4, -48), (3, 4.5, -15)]
def walk(i): n, f = ST[i], ST[(i + 3) % 6]; j = i % 3; return kiwi(n[:2], (f[0] - (2 if f[0] > -9 else 0), f[1]), (.6, .2, .3)[j], (-2, 0, 1)[j], (14.4 - j * 1.4, (15, 15.6, 16)[j]), (-20, -23, -26)[j], toes=(n[2], f[2]), neck=-1.2, grains=((5, 9),) if i == 1 else ((3, 5),) if i == 2 else ((0, 1),) if i == 3 else ())
# the skid: her own two cells of the last delivery (heels down, claws up). Between them only the body moves: her legs are laid under it, dot for dot, so the two legs never change
FIX = Image.open(f'{HERE}/src/Kiwi_dima_fix7.png').convert('RGBA'); hers = lambda i: np.array(FIX.crop((i % 6 * 58, i // 6 * 38, i % 6 * 58 + 58, i // 6 * 38 + 38))); CUT = 42      # past this column: flying dirt
def braced(legs=17, dust=0, **k):                         # the body alone, then her legs; over the body where they are leg, under it elsewhere
    keep = K['leg']; K['leg'] = lambda p, hip, foot, near, toe=0: near and p.tube([(hip[0], hip[1] - 1.6), (3, 9.2), (7.4, 8.2)], 4.2, 1.9, K['Q2']); im = image(kiwi(near=(14, 0), far=(3, 0), **k)); K['leg'] = keep; x0, y0 = OX - 22 + 3, OY - 8 - 26; a = np.array(im.crop((x0, y0, x0 + 58, y0 + 38))); h = hers(legs)
    if not dust: h[:, CUT] = 0; h[34, 29:34] = 0
    m = np.zeros((38, 58), bool); m[26:, 15:CUT + 1] = h[26:, 15:CUT + 1, 3] > 0; m[:29, 33:] = False; m[24:26, 24:28] = (h[24:26, 24:28, :3] == (0xa8, 0x8f, 0x6c)).all(2)
    skin = (h[..., 0] > 0x50) & m; put = m & (skin | (a[..., 3] == 0)); a[put] = h[put]; a[30:35, CUT + 1:] = np.where(h[30:35, CUT + 1:, 3:] > 0, h[30:35, CUT + 1:], a[30:35, CUT + 1:]) if dust else a[30:35, CUT + 1:]; return a
BETTER = {'walk_1': lambda: walk(1), 'walk_4': lambda: walk(4),
 'skid_0': lambda: hers(16), 'skid_1': lambda: hers(17)}
# ---- new
RUN = [((4.6, 0), 2), ((-9.4, 2.6), -42), ((-13.4, 7), -112), ((12.6, 3.2), 12)]         # between her four: 6.4 dots a picture, 25 ms each = 256 dots a second
def run(i): n, f = RUN[i], RUN[(i + 2) % 4]; return kiwi(n[0], f[0], (.1, 1.1)[i % 2], -6, ((12.4, 15), (12.4, 14.6))[i % 2], (-5, -5)[i % 2], long=1.03, toes=(n[1], f[1]), neck=.2, grains=((-3, 8), (-11, 8), (-18, 5)) if i % 2 == 0 else ((-1, 10), (-7, 7), (-16, 9)))
W = dict(near=(3, 0), far=(-9, 0)); w0 = dict(near=(6, 0), far=(-8, 0), bob=.6, tilt=-2, head=(14.4, 15), ha=-20, neck=-1.2)
NEW = {**{f'run_{i + 4}': (lambda i=i: run(i)) for i in range(4)},
 'warn_3': lambda: kiwi(**W, bob=0, tilt=18, head=(7.2, 20.8), ha=41, gape=.8, raise_=1.35, neck=-1.8, glint=True, grains=((4, 5), (6, 1))),
 'warn_4': lambda: kiwi(**W, bob=1, tilt=15, head=(7.6, 20.6), ha=37, gape=1, raise_=1.2, neck=-1.6, glint=True, grains=((5, 4),)),
 'warn_5': lambda: kiwi((3, 0), (-10, 0), 3, 4, (8.4, 17.6), 12, gape=.5, raise_=.8, neck=1.6, glint=True),                                     # down it comes, the spark still on the beak
 'skid_2': lambda: kiwi((6, 3), (-6, 1.6), 1.6, 8, (10.4, 17.4), 2, gape=.4, raise_=.4, toes=(24, -20), neck=-.4, grains=((-6, 6), (-13, 8))),      # from the run: the near leg shoots ahead
 'skid_3': lambda: braced(16, 1, bob=3., tilt=15, head=(13, 17.4), ha=-4, gape=.9, raise_=.5, neck=0, grains=((29, 8), (34, 5))),
 'skid_4': lambda: braced(17, 1, bob=3.2, tilt=9, head=(14.4, 15.6), ha=-28, gape=.5, raise_=.15, neck=2, grains=((34, 3),)),
 'skid_5': lambda: braced(17, 0, bob=2.4, tilt=6, head=(15, 16), ha=-27, raise_=.1, neck=1.4),                     # the dirt has fallen, the body comes up
 'skid_6': lambda: kiwi((14, 0), (-3, 3), 1.8, 0, (12.8, 13.8), -28, toes=(0, -24), neck=1.),                                       # one leg, then the other, back under itself
 'skid_7': lambda: kiwi((7, 2.6), (-7, 0), 1., -5, (13.4, 12.8), -36, toes=(-18, 0), neck=1.),
 'turn_0': lambda: kiwi((4, 0), (-5, 0), 1.2, 4, (-1.6, 19.6), -12, long=.86, neck=1.6, d=-1, raise_=.3),                                    # drawn in the NEW direction: the head still looks where it came from
 'turn_1': lambda: kiwi((2, 3.4), (-4, 0), .8, 8, (4, 21), -22, long=.74, toes=(-18, 0), neck=.4, raise_=.5),
 'turn_2': lambda: kiwi((6, 0), (-5, 3.), .6, 2, (11, 18.4), -14, long=.9, toes=(0, -20), neck=-.6, raise_=.3, grains=((-4, 6),)),
 'notice_0': lambda: kiwi((3, 0), (-7, 0), .2, 2, (12, 17.4), -30, neck=-.6, raise_=.2, grains=((16, 5), (27, 0), (23, 0))),
 'notice_1': lambda: kiwi((3, 0), (-7, 0), -.6, 9, (9.6, 22), 12, neck=-1.4, raise_=.9, gape=.5, grains=((13, 3), (27, 0), (23, 0))),
 'notice_2': lambda: kiwi((3, 0), (-7, 0), -.2, 7, (10.4, 21), 2, neck=-1.2, raise_=.5, grains=((27, 0), (23, 0))),
 'notice_3': lambda: kiwi((3, 0), (-7, 0), .2, 5, (11.2, 20), -8, neck=-1.2, raise_=.4, grains=((27, 0), (23, 0))),
 'hurt_0': lambda: kiwi((7, 0), (-7, 0), 1.6, 16, (5.4, 18.6), 30, gape=1, raise_=.7, neck=-2, grains=((9, 8), (14, 12), (17, 7), (11, 4))),
 'hurt_1': lambda: kiwi((7, 0), (-10, 0), 2.6, 11, (7.6, 16.6), 8, gape=.7, raise_=.5, neck=-1, grains=((12, 4), (18, 6), (21, 2))),
 'hurt_2': lambda: kiwi((6, 0), (-9, 0), 2, -4, (13, 12.6), -36, gape=.3, raise_=.2, neck=1.4, grains=((14, 1), (21, 0))),
 'hurt_3': lambda: kiwi((6, 0), (-8, 0), 1, -4, (14, 14), -26, neck=-.4, grains=((14, 0),)),
 'dead_0': lambda: kiwi((8, 0), (-8, 0), 1.4, 20, (4, 19.4), 44, gape=1, raise_=1., neck=-2, grains=((8, 9), (12, 13), (16, 9), (13, 5), (19, 12))),
 'dead_1': lambda: kiwi((8, 0), (-11, 0), 4, 14, (5.4, 17.4), 20, gape=1, raise_=.7, neck=-1.4, grains=((7, 5), (11, 3), (15, 6), (20, 7), (18, 2)), eye=True),
 'dead_2': lambda: kiwi((10, 0), (-12, 0), 7, 5, (11, 13), -14, gape=.8, raise_=.4, neck=1.6, toes=(10, 0), grains=((14, 2), (19, 1), (22, 4)), eye=True),
 'dead_3': lambda: kiwi((11, 0), (-13, 0), 9.2, -3, (15.6, 7.4), -12, gape=.5, raise_=.2, neck=2.6, toes=(0, 0), grains=((20, 3), (24, 0), (18, 0)), grain=False, eye=True),
 'dead_4': lambda: kiwi((11, 0), (-13, 0), 9.8, -6, (16, 4.4), 2, gape=.35, raise_=.5, neck=2.4, toes=(0, 0), grains=((15, 7), (21, 6), (28, 0)), grain=False, eye=False),
 'dead_5': lambda: kiwi((11, 0), (-13, 0), 9.4, -4, (16, 4.8), -4, gape=.2, raise_=.1, neck=2.4, toes=(0, 0), grains=((22, 0), (29, 0)), grain=False, eye=False),
 'dead_6': lambda: kiwi((11, 0), (-13, 0), 9.8, -5, (16, 2.6), 2, gape=.1, raise_=0., neck=2.2, toes=(0, 0), grains=((23, 0), (29, 0)), grain=False, eye=False)}
def N(s): return s.split()
def clip(name, loop, *L): at, t = [], 0; [(at.append(t), t := t + d) for _, d in L]; return dict(sheet='Kiwi', clip='Kiwi/' + name, loop=loop, end=t, frames=[n for n, _ in L], at=at)
def even(ns, d): return [(n, d) for n in ns]
CLIPS = [clip('Walk/Walk', True, *zip(N('walk_0 walk_1 walk_2 walk_3 walk_4 walk_5'), (17, 16, 17, 17, 17, 16))), clip('Walk/Chase', True, *even(N('walk_0 walk_1 walk_2 walk_3 walk_4 walk_5'), 10)),
 clip('PrepareAttack/Prepare', False, ('warn_0', 11), ('warn_1', 10), ('warn_2', 10), ('warn_3', 6), ('warn_2', 6), ('warn_3', 6), ('warn_4', 5), ('warn_3', 5), ('warn_4', 4), ('warn_3', 5), ('warn_5', 7)),
 clip('Attack/attack', True, *zip(N('run_0 run_4 run_1 run_5 run_2 run_6 run_3 run_7'), (2, 3, 2, 3, 2, 3, 2, 3))),
 clip('Skid', False, ('skid_2', 3), ('skid_0', 9), ('skid_3', 5), ('skid_4', 5), ('skid_1', 13), ('skid_4', 9), ('skid_5', 14), ('skid_6', 7), ('skid_7', 7), ('peck_0', 12), ('peck_1', 15)),
 clip('Peck', True, ('peck_0', 18), ('peck_1', 16), ('peck_0', 14), ('peck_1', 62), ('peck_0', 22), ('peck_1', 90)),
 clip('Turn', False, ('turn_0', 6), ('turn_1', 7), ('turn_2', 8), ('walk_0', 3)), clip('Notice', False, ('peck_1', 4), ('notice_0', 4), ('notice_1', 9), ('notice_2', 6), ('notice_3', 27)),
 clip('Hurt', False, ('hurt_0', 6), ('hurt_1', 6), ('hurt_2', 6), ('hurt_3', 6), ('walk_0', 2)), clip('Dead', False, ('dead_0', 7), ('dead_1', 8), ('dead_2', 7), ('dead_3', 7), ('dead_4', 6), ('dead_5', 7), ('dead_6', 40))]
def old(): j = json.load(open(f'{DIMA}/Kiwi.json')); im = Image.open(f'{DIMA}/Kiwi.png').convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; return j, {n: np.asarray(im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h))) for i, n in enumerate(j['names'])}
def put_out():
    j, G = old(); O = dict(G); x0, y0 = OX - j['px'], OY - 8 - j['py']; cut = {}; w, h = j['cw'], j['ch']
    for n, f in {**BETTER, **NEW}.items():
        im = f()
        if isinstance(im, np.ndarray): G[n] = im; continue
        im = image(im); b = im.getbbox()
        if b[0] < x0 or b[1] < y0 or b[2] > x0 + w or b[3] > y0 + h: cut[n] = (b[0] - x0, b[1] - y0, x0 + w - b[2], y0 + h - b[3])
        G[n] = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    names = list(G); c = j['cols'] * 2; o = np.zeros((-(-len(names) // c) * h, c * w, 4), np.uint8)
    for i, n in enumerate(names): o[i // c * h:i // c * h + h, i % c * w:i % c * w + w] = G[n]
    o[o[..., 3] == 0] = 0; Image.fromarray(o).save(f'{HERE}/Kiwi/Kiwi.png', optimize=True); json.dump({**j, 'cols': c, 'names': names}, open(f'{HERE}/Kiwi/Kiwi.json', 'w')); json.dump(dict(items=CLIPS), open(f'{HERE}/Clips_kiwi.json', 'w'), indent=1)
    pal = lambda D: {tuple(q) for a in D.values() for q in a.reshape(-1, 4) if q[3]}; print(len(names), 'pictures, old order kept:', names[:len(O)] == list(O), '| old ones changed:', [n for n in O if (O[n] != G[n]).any()], '| new colours:', pal(G) - pal(O), '| leaves the cell (left, top, right, bottom):', cut)
    sole = lambda a: sorted(set(np.nonzero(a[j['py'] + 7:j['py'] + 9, :, 3].any(0))[0] - j['px'])); loose = {}
    for n, a in G.items():
        lab, k = nd.label(a[..., 3] > 0, np.ones((3, 3))); z = np.bincount(lab.ravel())[1:]
        for i in np.nonzero(z < 6)[0]: col = {'%02x%02x%02x' % tuple(q[:3]) for q in a[lab == i + 1]}; col <= {'f0c050', 'a8742e', 'a88f6c', 'fff6d8'} or loose.setdefault(n, []).append((int(z[i]), col))
    print('loose dots that are neither grain nor splinter:', loose, '| lowest row:', {n: int(np.nonzero(a[..., 3].any(1))[0].max() - j['py']) for n, a in G.items() if np.nonzero(a[..., 3].any(1))[0].max() - j['py'] != 9})
    for q in CLIPS: print(' ', q['clip'].ljust(28), q['end'], 'hundredths', len(q['frames']), 'steps')
    return G, j
if __name__ == '__main__':
    G, j = put_out()
    if sys.argv[1:2] == ['look']:
        L = [n for p in sys.argv[2:] for n in G if n.startswith(p)]; k = 5; c = 6; w, h = j['cw'], j['ch']; o = Image.new('RGB', (w * c, h * -(-len(L) // c)), (200, 150, 110)); [o.paste(Image.fromarray(G[n]), (i % c * w, i // c * h), Image.fromarray(G[n])) for i, n in enumerate(L)]; o.resize((o.width * k, o.height * k), 0).save('/tmp/t/kl.png'); print(L)

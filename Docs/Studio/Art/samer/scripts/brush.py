# DRY BRUSH before the last foe: what his fire does when he burns.   python3 brush.py -> brush/brush_cold.png, brush_tufts.png (3 rows a b c, 13 pictures each), brush.json, look.png, brush.gif
import sys, json; sys.dont_write_bytecode = True
from dots import *; from view import ART, ROOT, load, js
OUT = f'{ART}/brush'; CW, CH, STEP, MX = 26, 32, 21, 2; BASE = CH - 2
C = '17161a 35332f 5f584c 9a8d74 c4b592 ead9b0 8e969c 3c3f48 100a0c 2e1b1a 5a3526 b5301c f07a1c ffc94a fff4c4 6b665f'.split(); INK, ROOTC, DIM, MID, PALE, LIT, FEA, FEAD, COAL, CHAR, BRN, RED, ORA, YEL, WHI, ASH = range(16)
NAMES = ['cold'] + [f'catch_{i}' for i in range(3)] + [f'burn_{i}' for i in range(4)] + [f'die_{i}' for i in range(3)] + [f'burnt_{i}' for i in range(2)] + ['burnt_2']
ST = (  # a stalk: foot, kink, top, where the broken head hangs (none: it stands), tone. Dark ones first, pale ones over them
    ((5, 3, 7, 1, 10, None, 0), (11, 12, 6, 14, 11, (17, 9), 0), (20, 19, 6, 16, 10, None, 0), (4, 3, 4, 0, 6, (-1, 3), 1), (8, 9, 7, 8, 12, (5, 10), 3), (13, 14, 5, 18, 8, (21, 5), 2), (16, 15, 6, 15, 11, None, 3), (21, 22, 4, 24, 7, None, 2)),
    ((7, 8, 6, 6, 11, None, 0), (14, 13, 6, 10, 9, None, 0), (19, 20, 7, 20, 11, (23, 9), 0), (4, 2, 5, 1, 8, None, 2), (9, 10, 6, 14, 10, (17, 7), 3), (16, 17, 7, 16, 12, None, 3), (18, 20, 3, 24, 5, (25, 2), 1), (12, 10, 4, 5, 6, (3, 3), 2)),
    ((4, 5, 6, 3, 10, None, 0), (12, 11, 7, 12, 11, None, 0), (18, 19, 5, 22, 9, None, 0), (6, 8, 7, 11, 11, (14, 10), 3), (10, 8, 4, 3, 6, (1, 3), 2), (15, 15, 6, 17, 12, (20, 11), 3), (20, 21, 5, 21, 9, None, 2), (17, 15, 4, 10, 5, None, 1)))
FEATH = (((7, -4), (1, -8), 0), ((17, -2), (22, -5), 1)), (((19, -3), (23, -8), 0),), (((6, -2), (1, -4), 1), ((14, -5), (19, -10), 0))
ARCS = ((12, 5, -1), (20, 4, 1)), ((5, 5, 1), (13, 4, -1)), ((10, 4, 1), (21, 5, -1))
def tuft(t, pal=(ROOTC, DIM, MID, PALE, LIT), keep=1., feathers=True):
    s = Dots(CW, CH, C, None, False); x, y = s.xx, s.yy; root, dim, mid, pale, lit = pal
    for x0, w, k in ((4, 18, 0),): m = s.O(13, BASE + 1, 11, 2.6) & (y <= BASE); s.put(m & (y > BASE - 2) & ((x * 3 + y * 5) % 7 < 4), root)
    u = lambda h: BASE - min(h, 11) * keep; L = lambda p, q, c: s.put(s.S([p, q], 1), c)
    for a, kx, kh, tx, th, hd, tone in ST[t]:
        c_ = (dim, mid, pale, lit)[tone]; L((a, BASE), (kx, u(kh)), c_); L((kx, u(kh)), (tx, u(th)), c_); s.put((x == a) & (y > BASE - 2) & (y <= BASE), root)
        if keep < .6: continue
        s.put((x == kx) & (y == round(u(kh))), (root, dim, mid, pale)[tone])
        if hd: L((tx, u(th)), (hd[0], u(hd[1])), c_); s.put((x == hd[0]) & (np.abs(y - u(hd[1]) - .5) < 1.1), (mid, pale, lit, lit)[tone])
        else: s.put((np.abs(x - tx) < 1) & (np.abs(y - u(th) - 1) < 1.2), (mid, pale, lit, lit)[tone])          # a dry ear
    for cx, r_, k in ARCS[t]:                            # last year's thorns: dry hooks, bent home to the ground
        m = s.line(sp([(cx, BASE), (cx + k * r_ * .2, BASE - r_ * keep), (cx + k * r_, BASE - r_ * keep * .9), (cx + k * r_ * 1.5, BASE - r_ * keep * .2)], 6), dim if keep < .7 else mid); s.put((np.abs(x - cx - k * r_ * .3) < .6) & (np.abs(y - BASE + r_ * keep + 1) < .6), pale)
    if feathers:
        for a, b, dark in FEATH[t]: a, b = (a[0], BASE + a[1]), (b[0], BASE + b[1]); m = s.S([a, b], [1, 2.6, 1.2]); s.put(m, FEAD if dark else FEA); s.line([a, b], FEA if dark else LIT)
    return s
def tongues(s, L, k):                                    # licks that grow out of one bed: each bends one way at the waist and the other at the tip. All red first, then all orange, so they are one fire
    for f, c, g in ((1., RED, 1.), (.74, ORA, .84), (.46, YEL, .58), (.22, WHI, .3)):
        for i, (x, h, w, lean) in enumerate(L):
            H = h * g
            if H < 3: continue
            b = (1, -1)[(i + k) % 2] * min(2.4, h * .11); p = [(x, BASE - 1), (x + b * .5, BASE - H * .25), (x + b, BASE - H * .5), (x + lean * .6 - b * .2, BASE - H * .76), (x + lean * 1.1, BASE - H + .5)]; s.put(s.S(sp(p, 7), [w * f * .78, w * f * .92, w * f * .68, w * f * .36, 1.]) & (s.yy <= BASE - (c == WHI) - (c == YEL) * (i % 2)), c)
CATCH = (((9, 6, 4, 1), (17, 4, 3, -1)), ((8, 10, 6, -2), (16, 8, 5, 2)), ((6, 12, 6, -1), (13, 17, 8, 2), (20, 11, 6, 1)))
BURN = (((6, 15, 7, -2), (20, 17, 7, 2), (12, 23, 10, -2)), ((7, 19, 7, 1), (19, 13, 8, 3), (13, 25, 10, 3)), ((5, 12, 6, -2), (18, 21, 8, -1), (11, 24, 10, 1)), ((7, 17, 8, -3), (20, 15, 6, 1), (14, 24, 9, -3)))
DIE = (((6, 10, 5, 1), (13, 16, 8, -2), (19, 9, 5, 2)), ((7, 6, 4, -1), (15, 10, 6, 2)), ((9, 5, 3, 1), (17, 3, 3, 0)))
SPARK = dict(burn_0=((15, 27),), burn_1=((6, 24), (21, 22)), burn_2=((20, 27),), burn_3=((8, 25),), die_0=((17, 21),), die_1=((11, 15),), catch_2=((18, 18),))
def picture(t, n):
    if n == 'cold': return tuft(t)
    k = int(n[-1]); kind = n[:-2]; sh = (0, 2, -2)[t]; mir = t == 1
    hot = (CHAR, CHAR, BRN, BRN, ORA)
    if kind == 'burnt':                                  # stubs, a bed of ash, and an ember that goes out
        s = tuft(t, (COAL, COAL, CHAR, CHAR, CHAR), .34, False); m = s.O(13, BASE + 1, 11, 1.8) & (s.yy <= BASE); s.put(m & (s.a < 0), ASH); s.put(m & ((s.xx * 5 + s.yy * 3 + t) % 9 < 2), DIM)
        for x, y, c in (((7 + t * 2, 1, ORA), (8 + t * 2, 1, YEL), (18 - t, 2, RED)), ((7 + t * 2, 1, RED), (8 + t * 2, 1, ORA)), ())[k]: s.a[BASE - y, x] = c
        return s
    P_ = {'catch': CATCH, 'burn': BURN, 'die': DIE}[kind][(k + t) % 4 if kind == 'burn' else k]; s = Dots(CW, CH, C, None, False); back = tuft(t, hot if kind != 'catch' else ((ROOTC, CHAR, BRN, MID, PALE) if k else (ROOTC, DIM, MID, PALE, LIT)), {'catch': 1, 'burn': .95 - .1 * k, 'die': .62 - .12 * k}[kind], kind == 'catch' and k < 2)
    s.a = back.a.copy()
    tongues(s, [((26 - x if mir else x) + sh * .5, h, w, -l if mir else l) for x, h, w, l in P_], k + t)
    f = s.a.copy(); dark = (back.a >= 0) & ((s.xx * 3 + s.yy) % 5 < (2 if kind == 'burn' else 3)) & (s.yy > BASE - 9); s.a[dark & np.isin(f, (RED, ORA))] = CHAR if kind != 'catch' else BRN; bed = (s.yy > BASE - 1 - (s.xx * 7 + t * 3) % 5 // 3) & (back.a >= 0) & ((s.xx * 5 + t * 2) % 7 < 4); s.put(bed, COAL)          # the black feet of the stalks stand in it
    for x, h in SPARK.get(n, ()): x = 26 - x if mir else x; s.a[BASE - h, x] = ORA; h > 22 and s.a.__setitem__((BASE - h + 1, x), RED)
    return s
TUFT = [{n: picture(t, n).image() for n in NAMES} for t in range(3)]; MS = dict(catch=90, burn=90, die=90, burnt=220)
def strip(ns): o = Image.new('RGBA', (STEP * 3 + 5, CH)); [o.alpha_composite(TUFT[i][n], (i * STEP, 0)) for i, n in enumerate(ns)]; return o.crop((1, 0, 65 + 1, CH)) if 0 else o
SEQ = [(n, MS[n.split('_')[0]]) for n in NAMES[1:]]
def at_time(ms):
    if ms < 0: return 'cold'
    for n, d in SEQ:
        if ms < d: return n
        ms -= d
    return 'burnt_2'
# ---- on the real screen c_kiwi: x 160.5 is dot 202, the floor is row 242
R = np.asarray(Image.open('/root/real3/Docs/Studio/Test/real_screens_3/c_kiwi.png').convert('RGB').resize((640, 360), 0)); FX = lambda x: round(202 + (x - 160.5) * 16); FLOOR = 241
def cutout(x0, y0, x1, y1, pad):                         # what stands there, lifted off the flat haze; and the haze closed behind it
    a = R[y0:y1, x0:x1].astype(int); ref = R[y0:y1, pad:pad + x1 - x0].astype(int); m = np.abs(a - ref).sum(2) > 46; m = nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(m, np.ones((3, 3)))), np.ones((2, 2))); l, n = nd.label(m, np.ones((3, 3))); m = l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1))); return np.dstack([a, m * 255]).astype('u1'), ref
HERO, REFH = cutout(357, 196, 384, 242, 262); FOE, REFF = cutout(296, 190, 351, 242, 236); STAGE = R.copy(); STAGE[196:242, 357:384] = REFH; STAGE[190:242, 296:351] = REFF; HERO, FOE = Image.fromarray(HERO), Image.fromarray(FOE); STAGE = Image.fromarray(STAGE).convert('RGBA')
def strike(k): it = next(i for i in js('Tools/art/pixel/Hero.json')['items'] if i['name'] == f'strike_{k}'); return load(f'{ROOT}/Assets/Resources/Pixel/Hero.png').crop((it['x'], it['y'], it['x'] + it['w'], it['y'] + it['h'])), it
def scene(ns, hero=160.9, foe=169.5, st=None):
    v = STAGE.copy(); v.alpha_composite(strip(ns), (FX(162) - MX, FLOOR - BASE)); v.alpha_composite(FOE.transpose(0), (FX(foe) - 27, 190))
    if st is None: v.alpha_composite(HERO, (FX(hero) - 12, 196))
    else: im, it = strike(st); q = strike(0)[0].getbbox()[3]; v.alpha_composite(im, (FX(hero) - round(it['px'] * it['w']), FLOOR + 1 - q))
    return v.convert('RGB')
if __name__ == '__main__':
    strip(['cold'] * 3).save(f'{OUT}/brush_cold.png', optimize=True); S = Image.new('RGBA', (CW * len(NAMES), CH * 3)); [S.paste(TUFT[t][n], (i * CW, t * CH)) for t in range(3) for i, n in enumerate(NAMES)]; S.save(f'{OUT}/brush_tufts.png', optimize=True)
    low = -6 - (CH - 1 - BASE) / 16; json.dump(dict(units='16 dots = 1 unit', at='lower left corner', order='behind hero and foes, in front of the ground; no collider that stops or hurts', cold=dict(file='brush_cold.png', at=[162 - MX / 16, low], size=[STEP * 3 + 5, CH]), tufts=dict(file='brush_tufts.png', cell=[CW, CH], rows=['a', 'b', 'c'], columns=NAMES, at=[[round(162 + (i * STEP - MX) / 16, 4), low] for i in range(3)]), how='on his burning blow: hide brush_cold, show the three tufts (column cold). The struck side catches first, the next 150 ms later, the last 300 ms', delay_ms=150, ms=MS, last='burnt_2 stays', total_ms=300 + sum(d for _, d in SEQ)), open(f'{OUT}/brush.json', 'w'), indent=1)
    T = lambda ms: [at_time(ms - 150 * i) for i in range(3)]; L = [scene(['cold'] * 3), scene(T(430), 161.2), scene(['burnt_2'] * 3, 164.3)]; o = Image.new('RGB', (1290, 1370), (20, 20, 24)); [(o.paste(q, ((i % 2) * 650, (i // 2) * 370))) for i, q in enumerate(L)]; [o.paste(q.crop((180, 190, 340, 250)).resize((640, 240), 0), (650 if i == 0 else (i - 1) * 650, 370 if i == 0 else 740)) for i, q in enumerate(L)]; z = Image.new('RGBA', S.size, (140, 138, 118, 255)); z.alpha_composite(S); o.paste(z.convert('RGB').resize((338 * 3 + 0, 96 * 3), 0), (10, 1000)); o.save(f'{OUT}/look.png', optimize=True)
    F = [(scene(['cold'] * 3), 700)] + [(scene(['cold'] * 3, st=k), 50) for k in range(3)] + [(scene(T(ms), st=min(6, 3 + ms // 60) if ms < 240 else None), 30) for ms in range(0, 2000, 30)] + [(scene(['burnt_2'] * 3), 900)]; G = [(f.crop((170, 120, 410, 255)).resize((960, 540), 0), d) for f, d in F]; H = [list(G[0])]
    for f, d in G[1:]:
        if f.tobytes() == H[-1][0].tobytes(): H[-1][1] += d
        else: H.append([f, d])
    H[0][0].save(f'{OUT}/brush.gif', save_all=True, append_images=[f for f, _ in H[1:]], duration=[d for _, d in H], loop=0)

# The Weigher turned away (she looks back over her shoulder) and her head going to a pan. Same cell, foot point and colours as her sheet; a sheet of its own, nothing old is touched.
#   python3 weigher_more.py      -> foes/WeigherMore/WeigherMore.png, .json
import os, sys, json; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..')); sys.path.insert(0, f'{ROOT}/Tools/art/pixel')
real = os.makedirs; os.makedirs = lambda *a, **k: None       # her modules make folders when they wake up
import weigher as G; os.makedirs = real
import numpy as np; from PIL import Image; w = G.w; CW, CH, PX, PY = G.CW, G.CH, G.PX, G.PY
def bill(p, x, y, a, k):                                  # k: how much of its length is seen; under 1 it comes towards us
    at = lambda q: [(x + u * k * np.cos(a) - v * np.sin(a) * abs(k) ** .3, y + u * k * np.sin(a) * (1 if k > 0 else -1) + v * np.cos(a)) for u, v in q]
    low = p.poly(at([(-2, 2), (6, 5), (18, 7), (27, 4), (29, 2), (10, 0), (-2, 0)]), G.HD); p.put(G.edge(low, -1), G.HK); up = p.poly(at([(-3, -8), (4, -9), (12, -6), (20, -6), (28, -5), (33, 0), (33, 6), (30, 7), (28, 3), (14, 3), (4, 4), (-3, 3)]), G.HM); p.put(G.edge(up, 1), G.HL); p.put(up & ~np.roll(up, -2, 0), G.HD)
    for u, v, r in ((9, -1, 1.7), (17, -3, 1.2), (23, 0, 1.0)): q = at([(u, v)])[0]; p.put(up & (np.hypot((w.xx - q[0]) / 1.5, w.yy - q[1]) < r), G.HD)
    t = at([(32, 4)])[0]; p.put(up & (np.hypot(w.xx - t[0], w.yy - t[1]) < 4.4), G.HK)
def her(head, tip, k, eye, away, up=0., lean=0., feet=(-8., 9.)):      # the body is hers, drawn by her own code; only the head is set on anew
    keep = G.bill; G.bill = lambda *a, **q: np.zeros((CH, CW), bool)
    a = body(up, lean, feet); G.bill = keep; w.size(CW, CH); p = G.Pic(); hip = (PX - 1., PY - 32. - up); n = (hip[0] + 13 + lean, hip[1] - 32 + abs(lean) * .35)
    if away: b = np.zeros_like(a); b[:, :2 * PX + 1] = a[:, :2 * PX + 1][:, ::-1]; a = b; n = (2 * PX - n[0], n[1])
    p.a[:] = a[..., :3]; p.m[:] = a[..., 3] > 0; hx, hy = n[0] + head[0], n[1] + head[1]; s = 1 if k > 0 else -1
    p.line([(n[0], n[1] + 4), (hx - 2 * s, hy + 2)], G.M, 13)
    for dx, dy in ((-13, -7), (-14, -3), (-11, -10)): p.line([(hx - 5 * s * max(.4, abs(k)), hy - 3), (hx + dx * s * max(.4, abs(k)), hy + dy)], G.D, 2)
    h = np.hypot((w.xx - hx) / 1.08, w.yy - hy) < 9.2; p.put(h, G.M); p.put(h & (w.yy > hy + 3), G.D); p.put(G.edge(h, 1), G.L); bill(p, hx + 7 * k, hy + 2, tip, k); ex, ey = hx + (3 * s if abs(k) > .6 else 5 * s), hy - 2
    p.put(np.hypot(w.xx - ex, w.yy - ey) < 3.6, G.K); p.put(np.hypot(w.xx - ex, w.yy - ey) < 2.4, 'ffe9a0' if eye == 'open' else 'ff9a3c'); p.put(np.hypot(w.xx - ex - .6 * s, w.yy - ey) < .9, G.K); p.line([(ex - 4 * s, ey - 4), (ex + 4 * s, ey - 2)], G.K, 2)
    return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
def body(up, lean, feet):                                # her picture without a head: everything over the collar on the head's side goes
    src = open(G.__file__, encoding='utf-8').read(); i = src.index('def weigher('); j = src.index('    # The neck is short and drawn in'); ns = dict(vars(G)); exec(src[i:j] + "    return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])\n", ns); return ns['weigher'](up=up, lean=lean, feet=feet)
POSES = dict(back_0=lambda: her((-3, -8), .9, .5, 'open', True), back_1=lambda: her((2, -9), .24, 1., 'open', True, up=1.),      # the head comes round; then she has him over her shoulder
    aim_0=lambda: her((5, -7), 1.0, .5, 'warn', False, up=-3., lean=1.), aim_1=lambda: her((-3, -9), .2, -1., 'warn', False, up=-6., lean=2.),           # the pan behind her
    aim_ahead=lambda: her((13, -7), .04, 1., 'warn', False, up=-5., lean=7.))                                                                         # the pan before her: the neck goes long
if __name__ == '__main__':
    o = os.path.join(HERE, 'WeigherMore'); N = list(POSES); A = [POSES[n]() for n in N]; pal = {tuple(c) for c in np.asarray(Image.open(f'{ROOT}/Assets/Sprites/Pixel/Foes/Weigher.png').convert('RGBA')).reshape(-1, 4)}
    s = np.concatenate(A, 1); s[s[..., 3] == 0] = 0; print(N, 'colours not in her sheet:', {tuple(c) for c in s.reshape(-1, 4)} - pal, 'rim touched:', [n for n, a in zip(N, A) if a[[0, -1], :, 3].any() or a[:, [0, -1], 3].any()]); Image.fromarray(s).save(f'{o}/WeigherMore.png', optimize=True)
    json.dump(dict(cw=CW, ch=CH, cols=len(N), px=PX, py=PY, names=N), open(f'{o}/WeigherMore.json', 'w'))

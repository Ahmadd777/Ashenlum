# The creatures at their new size, drawn on the tables of small.py. Body, beak and foot are stamps; legs are led from hip to foot.     py -3 small_foes.py Kiwi
# -> Temp/small_foes/<Name>.png and .json in the form PixelFoes.cs reads (cells, names, the foot point), and a sheet to look at.
import sys, os, json; sys.path.insert(0, 'Tools/art/pixel')
import numpy as np
from PIL import Image, ImageDraw
import small as sm
from small import grid, put, rgba, PAL, KIWI
OUT = 'Temp/small_foes'
def blank(w, h): return np.full((h, w), '.', '<U1')
def line(g, a, b, c, w=1):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) or 1
    for i in range(n + 1): x, y = round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n); g[max(0, y), x:x + w] = c
def leg(g, hip, foot, c, up=0):                          # a bird stands on its toes: the joint one sees points backwards
    k = ((hip[0] + foot[0]) / 2 - 1.6 - up * .4, hip[1] + (foot[1] - hip[1]) * .5); line(g, hip, k, c, 2); line(g, k, (foot[0], foot[1] - 1), c, 2 if c == 'h' else 1); t = put(g, grid(c * 3 + ('b' if c == 'h' else c)), int(foot[0]) - 1, int(foot[1]))
KB = KIWI.copy(); KB[14:] = '.'; KB[14, 3:5] = 'dk'; KB[14, 6] = 'd'; KB[14, 9:14] = 'k'; KB[14, 15:18] = 'd'; BEAK = KIWI[:, 25:].copy(); KB[:, 25:] = '.'
def beak(kind):                                          # hangs in front of him, thrown up before the stab, straight and long in it
    if kind == 'rest': g = blank(14, 12); g[:] = '.'; q = BEAK[7:12]; g[4:4 + len(q), :q.shape[1]] = q; return g
    g = blank(26, 12)
    if kind == 'up':
        for i in range(11): y = 5 - i * 5 // 10; g[y, i] = 'w'; g[y + 1, i] = 'b' if i < 9 else '.'
        g[7, 0:3] = 's'
    if kind == 'far':
        g[4, 0:6] = 'w'; g[5, 0:14] = 'w'; g[6, 1:11] = 'b'; g[6, 11:14] = 'w'; g[7, 0:5] = 's'; g[5, 14:16] = 'W'
    return g
def kiwi(near, far, bob=0, lean=0, head='rest', nu=0, fu=0, glint=False, squash=0):
    W, H, X, F = 84, 44, 26, 38; g = blank(W, H)         # F: the row his feet stand on
    top = F - 19 + bob; leg(g, (X + 10 + lean, top + 12), (X + 10 + far, F - fu), 'H', fu); leg(g, (X + 17 + lean, top + 12), (X + 18 + near, F - nu), 'h', nu); b = KB
    if squash: b = np.delete(b, [4, 9][:squash], 0)
    y = top + (squash if squash else 0); hd = b[:, 19:25]; put(g, b, X + lean, y); b2 = beak(head); put(g, b2, X + lean + 25, y + (3 if not squash else 1))
    if glint: e = np.argwhere(g == 'R'); [g.__setitem__((yy, xx), 'W' if 'W' in PAL['Kiwi'] else 'w') for yy, xx in e[:1]]; yy, xx = e[0]; g[yy - 1, xx] = 'R'; g[yy, xx + 1] = 'R'; g[yy, xx - 1] = 'R'; g[yy + 1, xx] = 'R'
    return g
def smear(g, x0, x1, y):                                 # what the beak leaves in the air
    g[y - 1, x0 + 5:x1 - 4] = 'b'; return g
KIWI_MOVES = dict(
    walk=[kiwi(5, -5), kiwi(2, -2, 1, fu=0, nu=0), kiwi(-1, 2, 0, fu=3), kiwi(-5, 5, 0), kiwi(-2, 2, 1), kiwi(2, -1, 0, nu=3)],
    warn=[kiwi(1, -2, 2, -1, 'rest'), kiwi(0, -3, 1, -5, 'up'), kiwi(0, -3, 0, -7, 'up', glint=True)],
    stab=[kiwi(9, -7, 3, 7, 'far', squash=1), kiwi(9, -7, 3, 6, 'far', squash=1), kiwi(4, -3, 2, 2, 'rest')])
smear(KIWI_MOVES['stab'][0], 55, 75, 32)

# THE SCAVENGER: a hunched heap of dirty feathers and a neck that does not belong to it. Low while it looks for the dead, straight up before it strikes.
PAL['Scavenger'] = dict(sm.BASE, k='0d0b11', d='26222b', m='46404a', l='9a9390', **{'1': '5a2b2c', '2': 'a2584c', '3': 'd49a7e'}, h='a2584c', H='4a2527', b='c9a985')
SB = grid('''
..........ll...l..........
.......llmmmllmmll........
.....lmmmmmmmmmmmmml......
...lmmmmmddmmmmmmddmm.....
..lmmmmddmmmmmddmmmmdd....
.lmmmddmmmmmddmmmmmdddd...
lmmmddmmmmddmmmmmdddddd...
lmmddmmmmddmmmmddddddkk...
mmdd.mmmddmmmddddddddkk...
md..mmdddmdddddddddkkk....
d...md.dddddddkkkkkkk.....
....d..ddddkkkkkkkkk......
.......d.dkkkkkkk.........
.........d..kk............
''')
RUFF = grid('''
.ll..
lllbl
.lblb
lbllb
.lbb.
..b..
''')
HEAD = grid('''
..l.l...
.l333l..
.333332.
333kR222
333kk222
.2222221
..1111..
''')
def curve(p0, p1, p2, p3, n=40): t = np.linspace(0, 1, n)[:, None]; p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3)); return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
def bill(g, x, y, a, gape=0.):                           # thick at the root, hooked at the tip; the lower half is only a shadow until it opens
    c, s = np.cos(a), np.sin(a)
    if gape: q = a + gape; [(g.__setitem__((int(round(y + 3 + np.sin(q) * i)), int(round(x + np.cos(q) * i))), 'b'), g.__setitem__((int(round(y + 4 + np.sin(q) * i)), int(round(x + np.cos(q) * i))), 's') if i < 6 else 0) for i in range(9)]
    for i in range(13):
        X, Y = int(round(x + c * i)), int(round(y + s * i)); g[Y, X] = 'w'
        if i < 11: g[Y + 1, X] = 'w' if i < 7 else 'b'
        if i < 7: g[Y + 2, X] = 'b'
        if i < 4 and not gape: g[Y + 3, X] = 's'
    g[Y + 1, X] = 'w'; g[Y + 2, X] = 'b'
def scav(near, far, bob=0, lean=0, head=(38, 14), bend=(28, -3, 33, 6), a=.45, gape=0., nu=0, fu=0, glint=False, flat=0):
    W, H, X, F = 96, 62, 12, 54; g = blank(W, H); top = F - 21 + bob; hip = top + 9
    if not flat: leg(g, (X + 11 + lean, hip), (X + 10 + far, F - fu), 'H', fu); leg(g, (X + 15 + lean, hip), (X + 15 + near, F - nu), 'h', nu)
    ox, oy = X + lean, top; c = curve((21, 5), bend[:2], bend[2:], head) + np.array([ox, oy]); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1)      # n: up, away from the ground
    for k, ch in ((-1.5, '1'), (-.6, '2'), (.3, '2'), (1.2, '3')):
        for i, (p, q) in enumerate(zip(c, n)): z = 1.15 - .35 * i / len(c); x, y = p + q * k * z; g[int(round(y)), int(round(x))] = ch
    for i in range(9, 36, 6): x, y = c[i] - n[i] * .5; g[int(round(y)), int(round(x))] = '1'                      # folds of bare skin
    put(g, SB, ox, oy); put(g, RUFF, ox + 18, oy + 2); hx, hy = c[-1]; bill(g, int(hx) + 6, int(hy) - 1, a, gape); put(g, HEAD, int(hx) - 1, int(hy) - 4)
    if glint: yy, xx = np.argwhere(g == 'R')[0]; g[yy, xx] = 'w'; [g.__setitem__((yy + b, xx + e), 'R') for b, e in ((-1, 0), (1, 0), (0, 1), (0, -1))]
    return g
low, wl = (39, 11), (27, -3, 34, 2)
st = [(6, -5, 0, 0, 0), (3, -3, 1, 0, 0), (0, -1, 1, 0, 2), (-3, 3, 0, 0, 3), (-5, 6, 0, 0, 0), (-3, 3, 1, 0, 0), (-1, 0, 1, 2, 0), (3, -3, 0, 3, 0)]
SCAV_MOVES = dict(
    walk=[scav(n, f, b, 0, (39 + (i % 4 in (1, 2)), 11 + (i % 4 in (2, 3))), wl, .45, 0, nu, fu) for i, (n, f, b, nu, fu) in enumerate(st)],
    idle=[scav(3, -3, 0, 0, (39, 11), wl), scav(3, -3, 1, 0, (39, 11), wl), scav(3, -3, 1, 0, (38, 12), wl, .6), scav(3, -3, 0, 0, (38, 11), wl, .55)],
    warn=[scav(3, -3, 1, -1, (36, 3), (28, -2, 33, -3), .30), scav(3, -4, 0, -2, (31, -9), (29, 2, 28, -7), .05), scav(3, -5, 0, -4, (25, -18), (29, 0, 22, -9), -.10, .5), scav(3, -5, 0, -5, (24, -19), (29, 0, 20, -9), -.15, .8, glint=True)],
    bite=[scav(8, -6, 3, 6, (41, 9), (30, -3, 36, 2), .25, .6), scav(8, -6, 4, 7, (43, 11), (30, 1, 37, 5), .36), scav(6, -5, 3, 4, (41, 12), (29, 0, 35, 5), .45)],
    hurt=[scav(5, -1, 0, -4, (27, -11), (29, 4, 32, -5), -.75, .9)], dead=[scav(0, 0, 9, 0, (43, 8), (28, 3, 35, 9), .05, .25, flat=1)])
# foot: where it stands in its cell. k: how big it is beside its painted self, the prefab's root takes the same number. low: how far below the root its box ends, in units of the prefab.
# reach: how far its blow goes from the middle, in dots, for the box that hits. clips: how long each clip lasts in 1/100 s, so that no foot slides at its speed.
BOOK = dict(Kiwi=(KIWI_MOVES, (40, 38), dict(k=.6, low=.88, reach=28, below=7, above=6), {'Kiwi/Walk/Walk': 83, 'Kiwi/Walk/Chase': 50}), Scavenger=(SCAV_MOVES, (26, 54), dict(k=.6, low=1.2, reach=50, below=12, above=2), {'Scavenger/Walk': 92, 'Scavenger/Chase': 53}))
def pace(name, clips):
    f = 'Tools/art/pixel/sheets/foes/Clips.json'; b = json.load(open(f))
    for c in b['items']:
        if c['sheet'] == name and c['clip'] in clips: c['end'] = clips[c['clip']]; c['at'] = [round(i * c['end'] / len(c['frames'])) for i in range(len(c['frames']))]
    json.dump(b, open(f, 'w'))
def save(name):
    os.makedirs(OUT, exist_ok=True); mv, (fx, fy), z, clips = BOOK[name]; fr = [(f'{n}_{i}', rgba(g, name)) for n, v in mv.items() for i, g in enumerate(v)]; w, h = fr[0][1].size; cols = 6; im = Image.new('RGBA', (w * cols, h * ((len(fr) + cols - 1) // cols)))
    for i, (_, q) in enumerate(fr): im.paste(q, (i % cols * w, i // cols * h))
    im.save(f'{OUT}/{name}.png'); im.save(f'Assets/Sprites/Pixel/Foes/{name}.png', optimize=True); json.dump(dict(cw=w, ch=h, cols=cols, px=fx, py=round(fy - 1 - z['low'] * z['k'] * 16), names=[n for n, _ in fr], k=z['k'], reach=z['reach'], below=z['below'], above=z['above']), open(f'Tools/art/pixel/sheets/foes/{name}.json', 'w')); pace(name, clips); k = 4; o = Image.new('RGB', (w * k * 3, (h * k) * ((len(fr) + 2) // 3)), (82, 77, 98)); d = ImageDraw.Draw(o)
    for i, (n, q) in enumerate(fr): x, y = i % 3 * w * k, i // 3 * h * k; d.line([(x, y + (fy + 1) * k), (x + w * k, y + (fy + 1) * k)], fill=(50, 46, 62)); b = q.resize((w * k, h * k), 0); o.paste(b, (x, y), b); d.text((x + 4, y + 4), n, fill=(240, 230, 200))
    o.save(f'{OUT}/{name}_look.png'); print(name, len(fr), im.size)
if __name__ == '__main__': [save(n) for n in (sys.argv[1:] or BOOK)]

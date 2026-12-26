# What the glass house is made of: panes between iron ribs, the feathers of the sleeper, moss, leaves, seeds. Used by the region (glass.py) and by
# the passage into it (throat.py). All sizes are dots, all colours come from the picture in worlds.py.
import numpy as np
import worlds as w
from worlds import noise, edge, curve
IRON, IRONLIT, BAR = '172a20', '4a6a48', '39543a'
PANES, LIGHT = ('6f8a55', '7f9a5c', '93aa66', '5f7a4e'), 'e6dd9c'
GOLD, DOWN = ('5a3f24', '74522a', '8d6834', '2f2015', 'c79a4e'), ('6d4e2a', '8c6633', 'a87f40', '3a2816', 'e0b660')
MOSS, MOSSLIT, MOSSRIM = '5f7f3a', '7fa048', 'c4dc6c'
STALK, STALKLIT, POD, PODLIT, PODTIP = '35522c', '86a84c', '8f3f4a', 'd8737a', 'f0b0a0'

def fan(p, m, ax, ay, ribs, ring, first=92, seed=21, broken=.13, thick=3.2, squash=.92, iron=None, lit=None, bar=None):   # panes in rings around one far point, iron between them
    xx, yy = w.xx, w.yy; idn = np.random.default_rng(seed).random((60, 60)); u = np.arctan2(xx - ax, yy - ay); R = np.hypot((xx - ax) * squash, yy - ay); rib = u * ribs; ri = np.floor(rib); rg = np.floor((R - first) / ring)
    v = idn[(ri + 30).astype(int) % 60, (rg + 3).astype(int) % 60]; [p.put(m & (v > a), PANES[i]) for a, i in ((-1, 0), (.30, 1), (.58, 2), (.80, 3))]; gone = m & (v < broken); p.put(gone, LIGHT)
    p.put(m & (np.abs((xx * .5 + yy) % 37 - 4) < 3) & ~gone & (v > .45), 'b3c47e')                                   # the sky on the glass
    q = (R - first) / ring; q = q - np.floor(q); side = np.abs(rib - ri - .5); p.put(gone & (side > .30) & (((xx * 7 + yy * 3) % 23) < 6), '9db06c')      # what is left in the frame
    p.put(m & (np.abs(q - .5) > .5 - 1.6 / ring), bar or BAR); d = np.abs(rib - np.round(rib)) * R / ribs; p.put(m & (d < thick), iron or IRON); p.put(m & (d < thick) & (d > thick * .44) & (rib < np.round(rib)), lit or IRONLIT)
    return gone

def feathers(p, m, cx, cy, step, wide, cs=GOLD, ph=0):
    xx, yy = w.xx, w.yy; d = np.hypot(xx - cx, yy - cy); a = np.arctan2(yy - cy, xx - cx); k = np.floor(d / step); n = np.maximum(np.round(2 * np.pi * np.maximum(k, 1) * step / wide), 4); f = a * n / (2 * np.pi) + (k % 2) * .5 + ph
    t = f % 1; q = d / step - k; tip = 1 - (2 * np.abs(t - .5)) ** 2; s = q < tip * .95; tone = np.random.default_rng(3).random((400, 400))[(k + (~s)).astype(int) % 400, np.floor(f).astype(int) % 400]
    p.put(m, cs[1]); p.put(m & (tone > .66), cs[2]); p.put(m & (tone < .22), cs[0]); p.put(m & (np.abs(q - tip * .95) < 1.3 / step), cs[3]); p.put(m & (np.abs(q - tip * .95 + .16) < .07) & (t < .5), cs[4]); p.put(m & (np.abs(t - .5) * wide < .6) & (q < .5) & s, cs[3])

def moss(p, m, top, seed=14, least=.30, deep=12):        # top: for every column the row where the ground begins
    d = w.yy - top; mo = m & (d >= 0) & (d < 5 + deep * noise(28, 2, seed)[:1]) & (noise(60, 2, seed + 1)[:1] > least); p.put(mo, MOSS); p.put(mo & (noise(4, 1, seed + 2) > .62), MOSSLIT); p.put(mo & (d < 2), MOSSRIM); return mo

def bush(p, x, y, r, c, lit='6f8f50'):
    e = np.hypot(w.xx - x, w.yy - y) + 9 * (noise(11, 2, int(abs(x)) % 97) - .5); p.put(e < r, c); p.put((e < r - 8) & (np.hypot(w.xx - x + r * .3, w.yy - y + r * .35) < r * .55) & (noise(5, 1, int(abs(y)) % 89) > .4), lit)

def ivy(p, x, y, L, seed, c=('2f4a2a', '4d6b40', '7f9a5c')):         # hangs from a rib
    r = np.random.default_rng(seed); q = curve([(x, y), (x + r.integers(-5, 6), y + L * .4), (x + r.integers(-7, 8), y + L * .75), (x + r.integers(-4, 5), y + L)]); p.line(q.tolist(), c[0])
    for i in range(4, len(q), 5): X, Y = q[i]; s = 1 if i % 2 else -1; p.poly([(X, Y - 2), (X + s * 5, Y - 1), (X + s * 6, Y + 3), (X + s * 1, Y + 3)], c[1 + (r.random() > .6)])

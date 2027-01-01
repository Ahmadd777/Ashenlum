# How far is the cloak from what is behind it? Brightness of 100, ring of 6 dots round the cloak, with and without the hero. Wanted: 20
from view import *
from scipy import ndimage as nd
import sys
LU = np.array([.299, .587, .114]) / 2.55
def one(f, new, q):
    a = np.asarray(f(new, **q)).astype(float); b = np.asarray(f(new, **{**q, 'hero': (-900, -900)})).astype(float); m = (a != b).any(2); l = a @ LU; blue = m & (a[..., 2] > a[..., 0]) & (l < 30); ring = nd.binary_dilation(blue, iterations=6) & ~m; c = l[blue].mean(); g = b @ LU; return c, np.median(g[ring]), (np.abs(g[ring] - c) >= 20).mean()
if __name__ == '__main__':
    T = [('torn house, left', (36, 36), (33.6, 33)), ('torn house, door', (36, 36), (36, 33)), ('torn house, right', (36, 36), (38.4, 33)), ('lit house, door', (60, 37), (62, 36)), ('wicker, door', (88, 36), (88.5, 34)), ('clay, door', (113, 38), (113, 36.5)), ('torn roof', (36, 36), (38, 37.6)), ('lit house', (60, 37), (64, 36)), ('wicker right', (88, 36), (91, 34)), ('clay right', (113, 38), (115, 36.5)), ('market', (66, 16), (62, 14.5)), ('market, clay', (66, 16), (72, 14.5)), ('bridge', (48, 33), (48, 31.6)), ('bridge low', (49, 15), (49, 10.8)), ('tray high', (116, 50), (116, 45.5)), ('net', (56, 11.5), (56, 4.6)), ('net left', (20, 12), (18, 8.5)), ('before the big deck', (103, 36), (103, 32.5)), ('high', (100, 58), (100, 57))]
    T += [('first net', (17, 12.5), (16, 8.4)), ('falling in', (16.5, 62), (16.5, 58)), ('hall', (112, 64.85), (111, 61)), ('left pan', (146, 60.85), (145, 57)), ('right pan', (160, 60.85), (159, 57)), ('top of the lift', (79.6, 39.8), (78.6, 36)), ('long deck', (96, 37.85), (95, 34))]
    for n, e, h in T: r = one(town3, True, dict(eye=e, hero=h)); print('%-20s %2.0f against %2.0f, %3.0f%% of the ring is 20 away' % (n, r[0], r[1], r[2] * 100))
    for q in EM + EU: print('ember', q['hero'], ['%2.0f/%2.0f %3.0f%%' % (r[0], r[1], r[2] * 100) for r in (one(ember, k, q) for k in (False, True))])

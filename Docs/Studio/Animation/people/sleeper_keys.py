# What lies between ديما's keys: her body and her heads, cut out of keys.png, and the neck drawn after her own way (bird.py), for any bend. sleeper_flow.py uses it
import os, json, numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as nd
W, H = 105, 82; HX = lambda c: np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], 'u1'); K, D3, D4, D5, N1, ED = (HX(c) for c in '1a1513 5c4636 785a40 93724f b6966a d6bb8c'.split()); EM = [HX(c) for c in ('b5301c', 'f07a1c', 'ffc94a')]
LIT = [(HX(a), HX(b)) for a, b in (('6e3b30', '2b211b'), ('a15f3c', '43342c'), ('b97a46', '5c4636'), ('cf9452', '785a40'))]       # her lit feathers, and what they are asleep
is_ = lambda a, *c: (a[..., 3] > 0) & np.any([(a[..., :3] == q).all(2) for q in c], 0); YY, XX = np.mgrid[0:H, 0:W]
def load(d): j = json.load(open(d + '/keys.json')); im = np.array(Image.open(d + '/keys.png').convert('RGBA')); im[im[..., 3] == 0] = 0; return {n: im[:, i * W:i * W + W].copy() for i, n in enumerate(j['names'])}
# the middle of her neck, from the breast to the skull
EYE = [(80, 66), (88, 63.5), (95, 55), (93, 43), (84.5, 35.5), (75, 35), (68, 37)]; HALF = [(80, 66), (87.5, 62), (91, 52), (90.3, 42), (85.5, 33), (78, 25.5), (69, 23)]; LISTEN = [(80, 66), (86.5, 60.5), (88, 52), (87, 43), (82.3, 33), (77, 24), (76.3, 14)]
mix = lambda a, b, t: [(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(a, b)]
def curve(p, n=12):
    q = np.array([p[0]] + list(p) + [p[-1]], float); o = []
    for i in range(1, len(q) - 2):
        for t in np.arange(n) / n: a, b, c, d = q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [q[-1]])
def neck(im, p, r=(7., 6.4, 6.1, 6.1, 5.7, 5., 4.3)):     # as in her draw(): five tones by how far up and how far to the light, a pale upper rim, loose feathers, black under it
    q = curve(p); n = len(q); wd = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 7), r); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([d[:, 1], -d[:, 0]], 1); dd = np.hypot(XX[..., None] + .5 - q[:, 0], YY[..., None] + .5 - q[:, 1]); k = dd.argmin(2); m = dd.min(2) < wd[k]
    up = (q[k, 1] - YY - .5) / wd[k]; side = (XX + .5 - q[k, 0]) / wd[k]; v = up * .5 - side * .75; edge = nd.binary_dilation(m) & ~m & ((side > .55) | (up < -.5) & (side > -.2)) & (k > 8); im[edge, :3] = K; im[edge, 3] = 255; im[m] = [*D5, 255]
    im[m & (v < -.36), :3] = D4; im[m & (v < -.7) & (k < n * .75), :3] = D3; im[m & (v > .5) & (k < n * .3), :3] = N1
    for i, c in enumerate((.2, .28, .36, .44, .52, .6, .68, .76, .84)):
        j = int(c * (n - 1)); o = q[j] + nn[j] * wd[j] * (.35, -.3, .05)[i % 3]
        for t in range(4): y, x = int(o[1] + d[j][1] * t + nn[j][1] * .2 * t), int(o[0] + d[j][0] * t + nn[j][0] * .2 * t); m[y, x] and im.__setitem__((y, x, slice(0, 3)), D4)
    top = m & ~np.roll(m, 1, 0) & (up > .45) & (side < .25); im[top, :3] = ED; return im
def turned(a, at, to, ang=0., sx=1.):                       # a head: turned (beak up is plus for the one that looks left), made narrower, and set down on the end of the neck
    b = np.zeros_like(a); t = np.deg2rad(ang); x, y = (XX - round(to[0])) / sx, YY - round(to[1]); u = np.round(np.cos(t) * x - np.sin(t) * y + at[0]).astype(int); v = np.round(np.sin(t) * x + np.cos(t) * y + at[1]).astype(int); ok = (u >= 0) & (u < W) & (v >= 0) & (v < H); b[ok] = a[v[ok], u[ok]]
    lab, n = nd.label(b[..., 3] > 0, np.ones((3, 3))); z = np.bincount(lab.ravel()); b[(lab > 0) & (z[lab] < 6)] = 0; return b
class Keys:
    def __init__(s, d):
        s.k = load(d); h, l, li = s.k['key_half'], s.k['key_listen'], s.k['key_listen_in']; cr = [HX('a8602c'), HX('7a4a2c')]
        def head(a, m): z = a.copy(); z[~m] = 0; return z
        s.left = head(h, (YY <= 31) & (XX <= 65) | (YY < 27) & is_(h, *cr)); right = lambda a: head(a, (YY <= 12) | (YY <= 20) & ((XX >= 84) | (XX >= 80) & is_(a, K, HX('c98a3a'), HX('eeb852')) | (XX < 78) & is_(a, *cr))); s.right, s.right_in = right(l), right(li)
        def body(a): z = a.copy(); z[(YY < 41) & (XX > 74) | (YY < 36) | (YY <= 58) & (XX >= 80) | (YY <= 63) & (XX > 82)] = 0; return z
        s.half, s.body, s.body_in = body(h), body(l), body(li); s.la, s.ra = (67, 23), (76, 13)
    def put(s, b, p, hd, ang=0., sx=1., up=0):             # body, neck, head
        o = neck(b.copy(), [(x, y - up * i / 6) for i, (x, y) in enumerate(p)]); e = (p[-1][0], p[-1][1] - up); z = turned(s.left if hd == 'L' else s.right, s.la if hd == 'L' else s.ra, (e[0] - 2, e[1]) if hd == 'L' else e, ang, sx); keep = (b[..., 3] > 0) & (YY >= 59); o[keep] = b[keep]; o[z[..., 3] > 0] = z[z[..., 3] > 0]; return o      # the ruff at the breast stays hers
def dim(a, t):                                              # the near feathers on their way: lit only as far from the ember as t says, 0..1; the ember itself with them
    o = a.copy(); far = np.hypot(XX - 65, YY - 61) > t * 24
    for c, q in LIT: m = is_(a, c) & far; o[m, :3] = q
    return o
def ember(a, k):                                            # k -1: one step weaker, +1: one step brighter
    o = a.copy(); z = is_(a, *EM) & (XX < 76) & (YY > 52)
    for i in range(3): o[z & is_(a, EM[i]), :3] = EM[int(np.clip(i + k, 0, 2))]
    return o
def lid(a):                                                 # the eye of the one that looks right, shut: her own closed lid
    o = a.copy(); y, x = np.argwhere(is_(a, EM[2]) & (YY < 20)).min(0); o[y - 1:y + 3, x - 2:x + 4, :3] = N1; o[y + 1, x - 1:x + 3, :3] = K; o[y, x - 2, :3] = K; o[y + 2, x - 1:x + 3, :3] = D5; return o
if __name__ == '__main__':
    k = Keys('/mnt/project-files/studio-art/sleeper'); L = [k.k['key_half'], k.put(k.half, HALF, 'L'), k.put(dim(k.half, .5), mix(EYE, HALF, .5), 'L', 14), k.put(k.body, mix(HALF, LISTEN, .35), 'L', 6, .9), k.put(k.body, mix(HALF, LISTEN, .68), 'R', -12, .5), k.put(k.body, LISTEN, 'R'), k.k['key_listen'], lid(k.k['key_listen']), k.put(k.body_in, LISTEN, 'R', -8, up=2)]
    o = Image.new('RGB', (5 * 367, 2 * 287), (150, 155, 135)); [o.paste(Image.fromarray(a).resize((367, 287), 0), (i % 5 * 367, i // 5 * 287), Image.fromarray(a).resize((367, 287), 0)) for i, a in enumerate(L)]; o.save('/tmp/t/k.png')

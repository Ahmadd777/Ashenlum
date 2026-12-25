# Puts every picture of the sample into sheets, with a list that says where each one lies.   py -3 pack.py outfolder
import sys, json, os
import hero, mourner
from puppet import *
o = sys.argv[1]; book = {}
def sheet(name, mv, W, H, ox, oy):                        # all moves in one picture, cut to what is drawn; every frame keeps its place against the feet
    fr = [(n, c, ms) for n, v in mv.items() for c, ms in v]; x = y = rh = 0; put = []; BW = 1024
    for n, c, ms in fr:
        ys, xs = np.nonzero(c >= 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; w, h = x1 - x0, y1 - y0
        if x + w > BW: x, y, rh = 0, y + rh + 1, 0
        put.append((n, c[y0:y1, x0:x1], x, y, int(x0 - ox), int(y0 - oy), ms)); x += w + 1; rh = max(rh, h)
    im = Image.new('RGBA', (BW, y + rh)); book[name] = {}
    for n, c, x, y, dx, dy, ms in put: im.paste(Image.fromarray(rgba(c)), (x, y)); book[name].setdefault(n, []).append([x, y, c.shape[1], c.shape[0], dx, dy, ms])
    im.quantize(255, method=2, dither=0).save(f'{o}/{name}.png', optimize=True) if False else im.save(f'{o}/{name}.png', optimize=True); print(name, im.size, os.path.getsize(f'{o}/{name}.png'), flush=True)
def glow(name, R, col, steps=6, ky=1.):                   # light in flat rings with a woven edge, to be added to the picture
    yy, xx = np.mgrid[-R:R, -R:R] + .5; f = np.clip(1 - np.hypot(xx, yy * ky) / R, 0, 1) ** 1.5; b = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16. + 1 / 32, (R // 2 + 1, R // 2 + 1))[:2 * R, :2 * R]; f = np.floor(f * steps + b * .9) / steps; Image.fromarray(np.clip(f[..., None] * np.array(col), 0, 255).astype('u1')).save(f'{o}/{name}.png', optimize=True); book[name] = {'r': R}
which = sys.argv[2:]
if not which or 'hero' in which: sheet('hero', hero.moves(), hero.W, hero.H, hero.X0, hero.GY)
if not which or 'hot' in which: sheet('hot', hero.moves(1), hero.W, hero.H, hero.X0, hero.GY)
if not which or 'mourner' in which: sheet('mourner', mourner.moves(), mourner.W, mourner.H, mourner.X0, mourner.GY)
if not which or 'fx' in which:
    f = lambda w, h, s, seeds: [(lambda z: [lay(z, flame(w, h, w / 2 + dx, h - 6 + dy, s * k, t, 8, 0, sd)) for dx, dy, k, sd in seeds] and z)(np.full((h, w), -1, 'i4')) for t in range(8)]
    big = f(80, 74, 17, ((-14, 0, .62, 4), (13, 0, .68, 7), (0, 0, 1.15, 1))); mid = f(80, 74, 9, ((-9, 0, .6, 4), (9, 0, .6, 7), (0, 0, 1., 1))); low = f(80, 74, 4, ((-7, 0, .7, 4), (3, 0, 1., 7))); pip = f(14, 20, 4.4, ((0, 1, 1., 3),))
    d = Dots(14, 20); d.flat([(5, 17), (9, 17), (8.5, 13), (7, 11), (5.5, 13)], 'cloak', 1., amb=.2)
    sheet('fx', dict(low=[(c, 90) for c in low], mid=[(c, 90) for c in mid], big=[(c, 85) for c in big], pip=[(c, 110) for c in pip], out=[(d.done(), 100)]), 80, 74, 40, 68)
    glow('warm', 150, (150, 74, 26), 7, 1.15); glow('small', 44, (64, 32, 12), 4); glow('half', 90, (110, 56, 20), 6, 1.1)
if not which or 'hit' in which:                          # where a blow lands: one long cut of light, then chips of it that fly on
    def star(k):
        d = Dots(72, 72); r = np.random.default_rng(5); c = v2(36, 36)
        for a, l, w in ((-.12, 33, 3.4), (3.02, 24, 3.0), (-1.0, 17, 2.3), (2.2, 14, 2.2), (1.25, 12, 2.), (-2.15, 15, 2.2)):
            u = v2(np.cos(a), np.sin(a)); n = v2(-u[1], u[0]); s, e, w = ((0, .8, w), (.18, 1., w * .8), (.6, 1.08, w * .5), (2, 2, 0))[k]
            if w: d.flat([c + u * l * s - n * w * (.3 + (k == 0)), c + u * l * s + n * w * (.3 + (k == 0)), c + u * l * e], 'bone', 1., amb=.95 - .16 * k, shade=0)
        if k == 0: d.bone(c, c + v2(.1, 0), 6.5, 6.5, 'bone', amb=.95, shade=0)
        for i in range(9):
            a, q = r.uniform(-1.1, 1.1) + (np.pi if i > 6 else 0), r.uniform(9, 17); p = c + v2(np.cos(a), np.sin(a) * .8) * q * (.7 + .42 * k) + v2(0, .7 * k * k)
            if k and (k < 3 or i % 2): z = 1.5 - .25 * k; d.flat([p + v2(-z, -z), p + v2(z, -z), p + v2(z, z), p + v2(-z, z)], 'fire' if i % 3 == 0 else 'bone', .5, amb=.8 - .1 * k, shade=0)
        return d.done(rim=0)
    sheet('hit', dict(hit=[(star(k), ms) for k, ms in enumerate((45, 50, 60, 70))]), 72, 72, 36, 36)
json.dump(book, open(f'{o}/book_{"_".join(which) or "all"}.json', 'w'), default=int)

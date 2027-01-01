# How much of the hero's outline is lost in front of each house?  python3 outline.py [folder] | python3 outline.py sheet <old folder>   the second writes hero_on_houses_before_after.png
# He stands (idle_0) and runs (run_0 2 4 6), both ways, every 4 dots along the deck. A dot of his edge is lost when it differs less than NEED (of 100) from the mean of the dots that touch it outside.
import sys; sys.dont_write_bytecode = True
from view import *
from scipy import ndimage as nd
LU = np.array([.299, .587, .114]) / 2.55; NEED = 20; B = js('Tools/art/pixel/place_Town.json'); HJ = {i['name']: i for i in js('Tools/art/pixel/Hero.json')['items']}; HI = load(f'{ROOT}/Assets/Resources/Pixel/Hero.png'); FR = ['idle_0', 'run_0', 'run_2', 'run_4', 'run_6']
WHERE = [('house_torn', 32.25, 39.75, 33), ('house_lit', 58, 66, 36), ('house_wicker', 84.5, 92.5, 34), ('house_clay low', 33, 40, 13), ('house_clay high', 109.5, 116.5, 36.5), ('market', 58, 75, 14.5), ('hall, left (branch_1)', 104, 128, 61), ('hall, middle (branch_2)', 128, 131.3, 61), ('last hall (branch_2)', 173, 191, 61), ('last hall, end (branch_far)', 192, 195.5, 61)]
_c = {}
def pick(d, n):
    if (d, n) not in _c: _c[d, n] = load(next(p for p in (f'{d}/{n}.png', f'{ART}/Town/{n}.png', f'{ROOT}/Assets/Sprites/Pixel/Places/Town/{n}.png') if os.path.exists(p)))
    return _c[d, n]
def scene(d, eye):                                       # everything that lies behind him
    v = Image.new('RGBA', (W, H), (0, 0, 0, 255)); air(v, B['back'], lambda n: pick(d, n), eye, B['box'], '')
    for p in sorted(B['pieces'], key=lambda p: p['order']):
        if p['order'] < 5 and abs(p['at'][0] - eye[0]) < 90: f = p['follow']; at(v, pick(d, p['file']), eye, p['at'][0] + (eye[0] - p['at'][0]) * f, p['at'][1] + (eye[1] - p['at'][1]) * f)
    return v
def hero(n, flip):
    i = HJ[n]; im = HI.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])); im = im.crop(im.getbbox()); return im.transpose(0) if flip else im
def edge(im):
    a = np.pad(np.asarray(im), ((2, 2), (2, 2), (0, 0))); m = a[..., 3] > 0; l = a[..., :3].astype(float) @ LU; e = m & ~nd.binary_erosion(m); e[-5:] = False; return m, l, e        # the soles stand on the deck: not counted
def put(v, im, eye, x, y): return round((x - im.width / 2 / D - eye[0]) * D) + W // 2, round((eye[1] - y + 1 / D) * D) + H // 2 - im.height
def lost(l, hm, hl, he, x0, y0):
    g = l[y0 - 2:y0 - 2 + hm.shape[0], x0 - 2:x0 - 2 + hm.shape[1]]; o = ~hm; k = np.ones((3, 3)); n = nd.convolve(o.astype(float), k, mode='constant'); s = nd.convolve(np.where(o, g, 0.), k, mode='constant'); return he & (np.abs(s / np.maximum(n, 1) - hl) < NEED)
def measure(d, heat=None):
    P = [(n, f, *((hero(n, f),))) for n in FR for f in (False, True)]; P = [(n, f, im, *edge(im)) for n, f, im in P]; R = {}
    for name, a, b, y in WHERE:
        r = []
        for x in np.arange(a + .75, b - .74, .25):
            eye = (x + 1, y + 3.85); v = scene(d, eye); l = np.asarray(v.convert('RGB')).astype(float) @ LU
            for n, f, im, hm, hl, he in P: x0, y0 = put(v, im, eye, x, y); q = lost(l, hm, hl, he, x0, y0); dark = he & (hl < 30); r.append((q.sum() / he.sum(), (q & dark).sum() / dark.sum(), x, n, f))
        R[name] = (np.mean([q[0] for q in r]), np.mean([q[1] for q in r]), max(r, key=lambda q: q[1]), [q for q in r])
    return R
def sheet(old):                                          # the worst place of each house before, the same place after
    from PIL import ImageDraw
    new = f'{ART}/Town'; R, N = measure(old), measure(new); K = sorted(R, key=lambda k: -R[k][1]); w, h, z = 120, 72, 3; o = Image.new('RGB', (2 * (2 * w * z + 30), 5 * (h * z + 40)), (18, 16, 20)); d = ImageDraw.Draw(o)
    for i, k in enumerate(K):
        x, n, f = R[k][2][2:]; y = next(q[3] for q in WHERE if q[0] == k); eye = (x + 1, y + 3.85); X, Y = i % 2 * (2 * w * z + 30), i // 2 * (h * z + 40)
        for j, (t, r) in enumerate(((old, R), (new, N))):
            v = scene(t, eye); im = hero(n, f); p = put(v, im, eye, x, y); v.paste(im, p, im); c = (p[0] + im.width // 2 - w // 2, p[1] + im.height - h + 12); o.paste(v.convert('RGB').crop((*c, c[0] + w, c[1] + h)).resize((w * z, h * z), 0), (X + j * (w * z + 6), Y + 30)); same = next(q for q in r[k][3] if q[2:] == (x, n, f))
            d.text((X + j * (w * z + 6) + 4, Y + 6), f"{k + '   ' if not j else ''}{('before', 'after')[j]}: lost {r[k][1] * 100:.0f}%, here {same[1] * 100:.0f}%", fill=(240, 226, 190), font_size=15)
    o.save(f'{ART}/hero_on_houses_before_after.png')
if __name__ == '__main__':
    if sys.argv[1:2] == ['sheet']: sheet(sys.argv[2]); sys.exit()
    R = measure(sys.argv[1] if len(sys.argv) > 1 else f'{ART}/Town')
    for k, q in sorted(R.items(), key=lambda q: -q[1][1]): w = q[2]; print('%-28s whole outline %3.0f%%  cloak edge %3.0f%%   worst %3.0f%% at x %.2f %s%s' % (k, q[0] * 100, q[1] * 100, w[1] * 100, w[2], w[3], ' left' if w[4] else ''), ' stand %2.0f run %2.0f' % tuple(100 * np.mean([t[1] for t in q[3] if t[3].startswith(s)]) for s in ('idle', 'run')))

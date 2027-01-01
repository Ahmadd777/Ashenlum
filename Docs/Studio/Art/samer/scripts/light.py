# LESS LIFE, MORE FLAME. Glow pictures, rims, and the three tiers laid over the REAL screens.   python3 light.py   -> light/*.png
# The real screens were taken apart before (/tmp/s/rl: picture a, back sheets c, how much of the back is seen w, things obj)
import sys; sys.dont_write_bytecode = True
from view import *; from scipy import ndimage as nd
from PIL import ImageDraw
OUT = f'{ART}/light'; os.makedirs(OUT, exist_ok=True); LU = np.array([.299, .587, .114]) / 2.55
def halo(size, radii, tones, seed, lift=0):              # flat rings, no blur, in lying bands of 2 to 4 rows as the light in our skies. Under his feet they are flat: a pool on the ground, not a ball in it
    c = size // 2; r = np.random.default_rng(seed); o = np.zeros((size, size), 'u1'); xx = np.arange(size) - c + .5
    for R, t in zip(radii, tones):
        y = -R
        while y < R * .5:
            n = int(r.integers(2, 5)); m = y + n / 2; q = 1 - (m / (R if m < 0 else R * .5)) ** 2
            if q > 0:
                h = R * np.sqrt(q); l, g = (round(h + r.uniform(-.07, .05) * R) for _ in '12'); ys = slice(max(0, c + y - lift), c + y - lift + n); o[ys, (xx > -l) & (xx < g)] = t
                for sd, e in ((-1, l), (1, g)):          # a dash or two that came loose
                    if r.random() > .55: k = e + r.integers(2, 5); w_ = r.integers(3, 8); o[c + y - lift + n // 2, (xx * sd > k) & (xx * sd < k + w_)] = t
            y += n
    return o
def pictures():
    P = dict(glow_cracked=halo(96, (44, 29), (96, 176), 3))
    for i, (a, b, c) in enumerate(((72, 48, 27), (69, 50, 30), (74, 46, 25))): P[f'glow_{i}'] = halo(160, (a, b, c), (88, 164, 255), 11 + i, (0, 2, 1)[i])
    for n, g in P.items(): Image.fromarray(np.dstack([g, g, g, np.full_like(g, 255)])).save(f'{OUT}/{n}.png', optimize=True)
    for n, R in (('cracked', 56), ('burning', 96)):      # not seen: it only says where the lit edges of the roots may be seen
        s = 2 * R + 16; yy, xx = np.mgrid[:s, :s] - s / 2 + .5; an = np.floor((np.arctan2(yy, xx) + np.pi) * 5).astype(int) % 31; m = np.hypot(xx, yy) < R + np.random.default_rng(5).uniform(-5, 5, 31)[an]; Image.fromarray(np.where(m[..., None], 255, 0).repeat(4, 2).astype('u1')).save(f'{OUT}/fall_mask_{n}.png', optimize=True)
    return P
SPR = json.load(open(f'{ROOT}/Tools/art/pixel/Hero.json'))['items']; HOT = json.load(open(f'{ROOT}/Tools/art/pixel/HeroHot.json'))['items']
def hero(n, hot=False): i = next(q for q in (HOT if hot else SPR) if q['name'] == n); return load(f'{ROOT}/Assets/Resources/Pixel/{"HeroHot" if hot else "Hero"}.png').crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])), i
def find(a, box):                                        # where he stands in the real screen, and in which picture
    best = (-1,)
    for n in [f'idle_{k}' for k in range(6)]:
        im, i = hero(n); p = np.asarray(im).astype(int); m = p[..., 3] > 0
        for y in range(box[1], box[3] - im.height + 1):
            for x in range(box[0], box[2] - im.width + 1): s = (np.abs(a[y:y + im.height, x:x + im.width] - p[..., :3]).sum(2)[m] < 9).mean(); best = max(best, (s, n, x, y))
    return best
COL = np.array([1., .62, .24])
AREA = dict(forest=(.85, .93, 1.0), arcade=(.77, .86, .98), town=(1., 1., 1.))      # town: untouched, the weaver sinks at once
def tier(z, t, P, tint, k=(0, 58, 78), glow=True, under=True, flick=0):      # t 0 whole, 1 cracked, 2 burning
    a, c, w = z['a'], z['c'], z['w'][..., None]; f = np.array([1, 1, 1.]) + (np.array(tint) - 1) * (0, .45, 1)[t]; o = a - w * c * (1 - f); s, n, x, y = z['at']; im, i = hero(n); fx, fy = x + round(i['px'] * i['w']), y + 3; fig = z['fig']
    if t and glow:
        g = P['glow_cracked' if t == 1 else f'glow_{flick}'] / 255.; h = g.shape[0] // 2; G = np.zeros((360 + 400, 640 + 400)); G[fy - h + 200:fy + h + 200, fx - 2 - h + 200:fx - 2 + h + 200] = g; G = G[200:560, 200:840]; G = np.where(fig, 0, G) if under else G; o = o + G[..., None] * COL * k[t]
    o = Image.fromarray(np.clip(o, 0, 255).astype('u1')).convert('RGBA')
    if t == 2: im2, j = hero(n, True); o.alpha_composite(im2, (x + round(i['px'] * i['w']) - round(j['px'] * j['w']), y + im.height - round(i['py'] * i['h']) - im2.height + round(j['py'] * j['h'])))
    return o.convert('RGB')
def cloak(z, t):
    s, n, x, y = z['at']; im, i = hero(n); j = i; q = im
    if t == 2: q, j = hero(n, True)
    m = np.zeros((360, 640), bool); X, Y = (x, y) if t < 2 else (x + round(i['px'] * i['w']) - round(j['px'] * j['w']), y + im.height - round(i['py'] * i['h']) - q.height + round(j['py'] * j['h'])); m[Y:Y + q.height, X:X + q.width] = np.asarray(q)[..., 3] > 0; return m
def edge_lost(img, m, need=20, dark=False):                          # how much of a figure's outline is less than need away from what touches it
    l = np.asarray(img).astype(float) @ LU; e = m & ~nd.binary_erosion(m) & ((l < 30) | (not dark)); k = np.ones((3, 3)); o = ~m; s = nd.convolve(np.where(o, l, 0.), k) / np.maximum(1, nd.convolve(o.astype(float), k)); d = np.abs(s - l)[e]; return (d < need).mean() * 100, d.mean()
SC = {'1': ('forest', (280, 268, 325, 306), {}), '4': ('forest', (280, 218, 320, 260), dict(pigeon=(338, 28, 386, 60), scavenger=(325, 205, 372, 259), ledge=(182, 94, 268, 128))), '3': ('arcade', (280, 268, 325, 306), {}), '6': ('town', (285, 205, 325, 246), dict(weaver=(150, 104, 185, 168))), '8': ('town', (285, 205, 325, 246), {})}
def screen(n):
    z = dict(np.load(f'/tmp/s/rl/{n}w.npz', allow_pickle=True)); area, box, things = SC[n]; z['at'] = find(z['a'].astype(int), box); s, q, x, y = z['at']; im, _ = hero(q); m = np.zeros((360, 640), bool); m[y:y + im.height, x:x + im.width] = np.asarray(im)[..., 3] > 0; z['hero'] = m; z['things'] = {}; fig = m.copy(); ob = z['obj'] if 'obj' in z else ~z['ok'].astype(bool)
    for k, b in things.items(): t = np.zeros_like(m); t[b[1]:b[3], b[0]:b[2]] = ob[b[1]:b[3], b[0]:b[2]]; A_ = z['a']; t &= ((A_ @ LU < 42) | (A_[..., 0] - A_[..., 1] > 28)) if k == 'scavenger' else True; t = nd.binary_dilation(t) & ob if k == 'scavenger' else t; l, c = nd.label(t & ~m); t = l == 1 + np.argmax(np.bincount(l.ravel())[1:]); z['things'][k] = t; fig |= t if k != 'ledge' else False
    z['w'][m] = 0; z['fig'] = fig; z['area'] = area; z['n'] = n; print(n, 'hero', z['at'], {k: int(t.sum()) for k, t in z['things'].items()}); return z
def warm_edges(im, sides, c1='f0a848', c2='8a4a2c'):    # the edges that look at the flame: one bright dot, one dim one behind it. sides: where the flame is, +1 right, -1 left, by column
    a = np.pad(np.asarray(im).astype(float), ((3, 3), (3, 3), (0, 0))); m = a[..., 3] > 0; l = a[..., :3] @ LU; s = np.pad(np.broadcast_to(sides, im.size[::-1]), 3, mode='edge'); o = np.zeros(a.shape, 'u1'); rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    face = lambda k: np.where(s > 0, np.roll(k, -1, 1), np.roll(k, 1, 1)); up = lambda k: np.roll(k, 1, 0); e = m & (~face(m) | ~up(m)); fold = m & face(m) & (l - np.where(s > 0, np.roll(l, -1, 1), np.roll(l, 1, 1)) > 5); in_ = m & (face(e) | up(e)) & ~e
    o[in_ | fold] = rgb(c2); o[e] = rgb(c1); return Image.fromarray(o[3:-3, 3:-3])
def bird():
    im = load(f'{ROOT}/Assets/Sprites/Pixel/Things/EmberfallScenery.png').crop((48, 8, 157, 65)); q = np.asarray(im).copy(); l, n = nd.label(q[..., 3] > 0); q[l != 1 + np.argmax(np.bincount(l.ravel())[1:])] = 0; im = Image.fromarray(q)
    for n, s in (('left', -1), ('right', 1)): warm_edges(im, np.full((1, 1), s), 'f0a848', '9a5a3a').save(f'{OUT}/bird_warm_{n}.png', optimize=True)
    return im
def fall_edges():
    im = load(f'{ART}/Town/throats/Emberfall_Town.png'); a = np.asarray(im).copy(); root = (a[..., :3].astype(float) @ LU > 7) & (np.arange(a.shape[0])[:, None] < 19 * D) & (a[..., 3] > 0); a[~root] = 0
    x = np.arange(a.shape[1]) + .5 - 24 * D; warm_edges(Image.fromarray(a), np.where(x < 0, 1, -1)[None], 'e08a3c', '6e3a26').save(f'{OUT}/fall_warm.png', optimize=True); return im
def scene_bird(t, P, B):                                 # he stands left of her. Built from our pictures: there is no real screen of this place
    eye = (146, 1.6); v = Image.fromarray(np.asarray(ember(True, eye, (-900, -900), light=False)).astype('u1')).convert('RGBA'); at0 = (143 - 3 * 0, -6); back = Image.new('RGBA', (W, H), (0, 0, 0, 255)); b = js('Tools/art/pixel/world_Emberfall.json'); [s.__setitem__('follow', FOLLOW) for s in b['back'] if s['name'] == 'back_open_1']; air(back, b['back'], lambda n: load(f'{ART}/Emberfall/{n}.png'), eye, b['box'], 'open')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); [at(g, load(f'{ROOT}/Assets/Sprites/Pixel/World/Emberfall/{q["name"]}.png'), eye, *q['at'][:2]) for q in b['squares'] if abs(q['at'][0] + 16 - eye[0]) < 60]; al = np.asarray(g)[..., 3:] / 255.; a = np.asarray(v)[..., :3].astype(float); f = 1 + (np.array(AREA['forest']) - 1) * (0, .45, 1)[t]; a = a - (1 - al) * np.asarray(back)[..., :3] * (1 - f); v = Image.fromarray(a.clip(0, 255).astype('u1')).convert('RGBA')
    bx, by = round((147.3 - eye[0]) * D) + 320 - B.width // 2, round((eye[1] + 6.05) * D) + 180 - B.height + 1; d = np.asarray(B).astype(float); d[..., :3] *= (.62, .64, .72); v.alpha_composite(Image.fromarray(d.astype('u1')), (bx, by)); hx_, fy = round((141.6 - eye[0]) * D) + 320, round((eye[1] + 6) * D) + 180
    return figure2(v, t, P, hx_, fy, under=lambda v: v.alpha_composite(load(f'{OUT}/bird_warm_left.png'), (bx, by)) if t == 2 else None)
def figure2(v, t, P, x, y, under=None, glow=True, pose='idle_0', G=True):
    if t and glow: g = P['glow_cracked' if t == 1 else 'glow_0'] / 255.; h = g.shape[0] // 2; a = np.pad(np.asarray(v)[..., :3].astype(float), ((200, 200), (200, 200), (0, 0))); cy = y - 22; a[cy - h + 200:cy + h + 200, x - 2 - h + 200:x - 2 + h + 200] += g[..., None] * COL * (0, 58, 78)[t]; v = Image.fromarray(a[200:-200, 200:-200].clip(0, 255).astype('u1')).convert('RGBA')
    under and under(v); im, i = hero(pose, t == 2); v.alpha_composite(im, (x - round(i['px'] * i['w']), y - im.height + 1)); return v.convert('RGB')
def scene_fall(t, P, im, d=-25.5):
    v = Image.new('RGBA', (W, H), (7, 6, 10, 255)); o = (320 - im.width // 2, round(180 - (d + 36) * D)); v.paste(im, o, im)
    if t: w_ = Image.new('RGBA', (W, H), (0, 0, 0, 0)); e = load(f'{OUT}/fall_warm.png'); w_.paste(e, o, e); g = np.asarray(load(f'{OUT}/fall_mask_{("cracked", "burning")[t - 1]}.png'))[..., 3] > 0; h = g.shape[0] // 2; m = np.zeros((H, W), bool); m[160 - h:160 + h, 318 - h:318 + h] = g; a = np.asarray(w_).copy(); a[~m] = 0; v.alpha_composite(Image.fromarray(a))
    return figure2(v, t, P, 320, 182, glow=False, pose='jump_4')
if __name__ == '__main__':
    P = pictures(); Z = [screen(n) for n in SC]; import pickle; pickle.dump(Z, open('/tmp/s/Z.pkl', 'wb'))
    TOP_ = 30; o = Image.new('RGB', (3 * 645, (len(Z) + 2) * 365 + TOP_), (18, 16, 20)); g_ = ImageDraw.Draw(o); [g_.text((k * 645 + 8, 6), s, fill=(240, 226, 190), font_size=17) for k, s in enumerate(('TODAY (whole)', 'CRACKED', 'BURNING   (last two rows: composed, no real screen exists)'))]
    for j, z in enumerate(Z): [o.paste(tier(z, t, P, AREA[z['area']]), (t * 645, j * 365 + TOP_)) for t in range(3)]
    B = bird(); F_ = fall_edges(); [o.paste(s, (t * 645, (len(Z) + k) * 365 + TOP_)) for t in range(3) for k, s in enumerate((scene_bird(t, P, B), scene_fall(t, P, F_)))]
    o.save(f'{OUT}/light_look.png')
    for z in Z:
        for k, m in [('hero', None)] + list(z['things'].items()):
            H_ = k == 'hero'; f = lambda im, q: '%2.0f/%2.0f' % edge_lost(im, cloak(z, q) if H_ else m, dark=H_); one = (1, 1, 1)
            print(z['n'], k, 'lost%/mean  today', f(tier(z, 0, P, one), 0), '| burning, back x1 .97 .92 .85 .78 .70', [f(tier(z, 2, P, (q, q, q), glow=False), 2) for q in (1, .97, .92, .85, .78, .70)], '| glow behind', f(tier(z, 2, P, one), 2), 'glow over', f(tier(z, 2, P, one, under=False), 2), '| chosen: cracked', f(tier(z, 1, P, AREA[z['area']]), 1), 'burning', f(tier(z, 2, P, AREA[z['area']]), 2))
    # the town in the colours of delivery three: the same weaver before the new sky
    import reals_view as V
    z = Z[3]; eye = (62, 39.87); new = np.asarray(V.scene(eye)).astype(float); sky = Image.new('RGBA', (W, H), (0, 0, 0, 255)); air(sky, V.CUR['back'], V.pick, eye, V.CUR['box'], ''); sky = np.asarray(sky)[..., :3].astype(float); seen = (np.abs(sky - new).sum(2) < 1)[..., None]; m = z['things']['weaver']
    for q in ((1, 1, 1), (.97,) * 3, (.92,) * 3, (.85,) * 3, AREA['town']): im = np.where(seen, new * np.array(q), new); im[m] = z['a'][m]; print('new town colours, weaver, back', q, '%2.0f/%2.0f' % edge_lost(im, m))

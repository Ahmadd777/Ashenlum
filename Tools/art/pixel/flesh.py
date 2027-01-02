# What of a creature can be hit: the drawn body of every picture, without feathers, handles, chains and sparks.
#   py -3 flesh.py          writes Assets/Resources/Pixel/Flesh.txt   (sheet/picture x,y x,y ... in units from the pivot)
#   py -3 flesh.py look     also draws it over the pictures: Temp/flesh_<n>.png
import json, glob, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
R = '../../../'; STEP = 4; PPU = 16
SKIP = ('WeigherIrons', 'WeigherStraw', 'Bloom', 'Clips', 'Words', 'WordsWide', 'GreatWords', 'Letters', 'Coal', 'BoneFlame', 'StepKite', 'Smith', 'Librarian')
# How thick a thing must be to be flesh, in dots. Big birds have thicker feathers.
THICK = {'Matriarch': 9, 'Waker': 9, 'WakerTin': 9, 'LampEater': 9, 'Weigher': 7, 'Bloom': 7, 'GreatLibrarian': 9, 'Maggot': 3, 'GlassMoth': 3, 'PipeBat': 3, 'SparkBat': 3, 'Blot': 3, 'Kiwi': 3, 'Pegion': 3, 'OtherSelf': 4, 'Scavenger': 2, 'GlassCrane': 2, 'InkHeron': 4, 'Slider': 3}
# Pictures on which something is drawn that is not the creature (fire, a wave, a weapon): only what lies in this frame counts, in units: left, bottom, right, top.
ONLY = {'Bearer/blowa': (-2, 0, 2.8, 4), 'Bearer/blowb': (-2, 0, 2.2, 4), 'Snuffer/': (-1.4, 0, 1.3, 3.7), 'OtherSelf/burst': (-1, 0, 1, 2), 'FurnaceGrub/fire': (-9, 0, 2.9, 4), 'CeilingShooter/': (-1.5, -9, 1.5, 1.6), 'Stoker/': (-9, 0, 2.0, 3.6), 'AnchorMan/': (-1.7, 0, 1.6, 4.2), 'OldGuard/': (-1.6, 0, 1.9, 4), 'OldGuard/blow': (-1.6, 0, 1.9, 4.2), 'LampThief/': (-1.2, 0, 1.4, 2.4), 'StiltPriest/': (-2, -.6, 2, 5), 'StiltPriest/idle': (-2, .3, 2, 5), 'StiltPriest/walk': (-2, .3, 2, 5)}

def shape(a, k, only, px, py):                           # k 0: everything drawn, for a strike
    h, w = a.shape; m = a > 100
    if only:
        l, b, r, t = [v * PPU for v in only]; yy, xx = np.mgrid[:h, :w]; m = m & (xx - px >= l) & (xx - px < r) & (py - yy > b) & (py - yy <= t)
    m = nd.binary_fill_holes(m)
    if not k: return outline(m, px, py)
    for t in (k, 3, 1):                                   # a thin creature is thin all over
        d = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * 2 > t
        o = nd.distance_transform_edt(~d) <= t / 2 if d.any() else d
        o &= m
        if o.sum() > .35 * m.sum(): break
    lab, n = nd.label(nd.binary_closing(np.pad(o, 6), iterations=4)[6:-6, 6:-6] | o)
    if not n: return None
    return outline(lab == 1 + np.argmax(nd.sum(o, lab, range(1, n + 1))), px, py)

def outline(o, px, py):
    xs = np.nonzero(o.any(0))[0]; x0, x1 = xs[0], xs[-1] + 1; top, low = [], []
    cuts = np.unique(np.linspace(x0, x1, max(2, round((x1 - x0) / STEP) + 1)).round().astype(int))
    for i, x in enumerate(cuts):
        ys = np.nonzero(o[:, max(x0, x - STEP // 2):min(x1, x + STEP // 2 + 1)].any(1))[0]
        if len(ys): top.append((x, ys[0])); low.append((x, ys[-1] + 1))
    pts = top + low[::-1]; out = []
    for i, p in enumerate(pts):                           # no point on a straight line between its neighbours
        a0, b0 = pts[i - 1], pts[(i + 1) % len(pts)]
        if abs((p[0] - a0[0]) * (b0[1] - a0[1]) - (p[1] - a0[1]) * (b0[0] - a0[0])) > 3: out.append(p)
    return [((x - px) / PPU, (py - y) / PPU) for x, y in out] if len(out) > 2 else None

# The foot point in dots from the upper left corner. Older sheets give it as a share of the cell.
def foot(j): return (j['px'] * j['cw'], (1 - j['py']) * j['ch']) if j['px'] <= 1 else (j['px'], j['py'])

# The clips on which a creature strikes with something drawn in its own picture. Its box hurts only where this is.
STRIKES = {'OldGuard': ('blow',), 'Blot': ('strike',), 'Stoker': (), 'Waker': ('peck',), 'Gardener': ('snip',), 'FirstGardener': ('snip',), 'AnchorMan': ('blow',), 'IceCrane': ('stab',), 'Slider': ('dive', 'slide', 'air'), 'StiltPriest': ('swing',), 'Gulper2': ('leap',), 'Weigher': ('scoop', 'peck', 'peck_b'), 'Weaver': ('dive',), 'Matriarch': ('swoop',), 'LampEater': ('skim', 'spit', 'rise')}

def pictures():
    for f in sorted(glob.glob('sheets/foes/*.json')):
        s = os.path.basename(f)[:-5]; j = json.load(open(f)); png = R + 'Assets/Sprites/Pixel/Foes/' + s + '.png'
        if s in SKIP or not isinstance(j, dict) or 'cw' not in j or not os.path.exists(png): continue
        im = np.array(Image.open(png).convert('RGBA')); cw, ch = j['cw'], j['ch']
        for i, n in enumerate(j['names']):
            if n: x, y = i % j['cols'] * cw, i // j['cols'] * ch; yield s, n, im[y:y + ch, x:x + cw], *foot(j)

if __name__ == '__main__':
    lines, cells = [], {}
    for s, n, c, px, py in pictures():
        if not (c[..., 3] > 100).any(): continue
        only = max(((k, v) for k, v in ONLY.items() if (s + '/' + n).startswith(k)), key=lambda q: len(q[0]), default=(0, None))[1]
        p = shape(c[..., 3], THICK.get(s, 5), only, px, py)
        if not p: print('nothing left of', s, n); continue
        lines.append(f'{s}/{n} ' + ' '.join(f'{x:.3g},{y:.3g}' for x, y in p)); cells.setdefault(s, []).append((n, c, px, py, p))
        if n.rsplit('_', 1)[0] in STRIKES.get(s, ()): lines.append(f'!{s}/{n} ' + ' '.join(f'{x:.3g},{y:.3g}' for x, y in shape(c[..., 3], 0, None, px, py)))
    open(R + 'Assets/Resources/Pixel/Flesh.txt', 'w', newline='\n').write('\n'.join(lines) + '\n'); print(len(lines), 'pictures of', len(cells), 'creatures')
    if 'look' in sys.argv:
        rows = []
        for s, v in cells.items():
            seen = {}
            for q in v: seen.setdefault(q[0].rsplit('_', 1)[0], []).append(q)
            im = Image.new('RGB', (2000, 170), (96, 100, 110)); d = ImageDraw.Draw(im); X = 4
            for q in [u[len(u) // 2] for u in seen.values()]:
                n, c, px, py, p = q; ys, xs = np.nonzero(c[..., 3] > 0); l, t, r, b = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; k = min(2, 150 / (b - t))
                z = Image.fromarray(c[t:b, l:r]).resize((int((r - l) * k), int((b - t) * k)), 0)
                if X + z.width > 2000: break
                im.paste(z, (X, 16), z); d.polygon([(X + (x * PPU + px - l) * k, 16 + (py - y * PPU - t) * k) for x, y in p], outline=(60, 255, 90)); d.text((X, 2), (s + ' ' if X == 4 else '') + n, fill='white'); X += max(z.width, 60) + 8
            rows.append(im)
        for i in range(0, len(rows), 11):
            o = Image.new('RGB', (2000, 170 * len(rows[i:i + 11])))
            for k, r in enumerate(rows[i:i + 11]): o.paste(r, (0, 170 * k))
            o.save(f'{R}Temp/flesh_{i // 11}.png')

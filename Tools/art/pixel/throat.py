# The passages between two places: one drawing, hung in both scenes, dark in the middle (Assets/Scripts/World/Door/Throat.cs says why).
#   py -3 throat.py   -> Assets/Sprites/Pixel/Places/Throats/<From>_<To>.png and a look in Temp/places/
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, noise, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = f'{ROOT}/Assets/Sprites/Pixel/Places/Throats'; os.makedirs(OUT, exist_ok=True); os.makedirs(f'{ROOT}/Temp/places', exist_ok=True)
D, NIGHT = 16, '07060a'
def clumps(seed): return .55 * noise(23, 2, seed) + .3 * noise(9, 2, seed + 1) + .15 * noise(4, 1, seed + 2)          # it goes in patches, never in a weave
def rise(v, a, b): return np.clip((v - a) / (b - a), 0, 1)
def abbey_town(above=36, below=26, wide=48):            # down the shaft of the abbey, out of the wood of the great branch
    w.size(wide * D, (above + below) * D); p = Pic(); d = w.yy / D - above + .5 / D; x = (w.xx + .5) / D - wide / 2
    n = clumps(3); n = (n - n.min()) / (n.max() - n.min())
    p.put(n < rise(d, -35.5, -26) * 1.02, NIGHT); p.put(d > -26, NIGHT)
    # roots that reached into the shaft and found nothing. The last ones are hardly there.
    for i, (s, y, L, drop) in enumerate(((-1, -33.5, 3.4, 2.2), (1, -31.6, 4.4, 1.4), (-1, -29.6, 2.6, 3.4), (1, -27.6, 3.2, 2.6), (-1, -25.4, 4.2, 1.8), (1, -23.4, 2.4, 2.8))):
        c = ('2a3036', '22272c', '1b2025', '15191e', '111419', '0c0e13')[i]; X = lambda v: (v + wide / 2) * D; Y = lambda v: (v + above) * D
        r = curve([(X(s * 4.6), Y(y)), (X(s * (4 - L * .45)), Y(y + drop * .15)), (X(s * (4 - L * .85)), Y(y + drop * .55)), (X(s * (4 - L)), Y(y + drop))]); [p.line([tuple(a), tuple(b)], c, 3 if k < len(r) * .4 else 2 if k < len(r) * .75 else 1) for k, (a, b) in enumerate(zip(r[:-1], r[1:]))]
        a = r[len(r) // 2]; p.line([tuple(a), (a[0] - s * 6, a[1] + 16)], c); p.line([tuple(r[len(r) // 3]), (r[len(r) // 3][0] - s * 3, r[len(r) // 3][1] + 22)], c)
    # the wood comes out of the dark, lit from below: first the rings, then the edge of the hole
    yy = (d - below) * D; g = (yy + 10 * np.sin(w.xx / 41.) + 6 * noise(26, 2, 6)) % 12; n2 = clumps(11); n2 = (n2 - n2.min()) / (n2.max() - n2.min()); on = n2 < rise(d, 16.6, 24.5) * 1.05
    hw = 4 - rise(d, 18, below - .5); e = np.abs(x - .5 * np.sin(yy / 19.) * rise(d, 18, 22)); hole = e < hw
    p.put(on & ~hole, '1d1017'); p.put(on & ~hole & (g < 2.4) & (n2 < rise(d, 18.5, 25.5) * 1.05), '35202a')
    p.put(on & hole, '150a10'); p.put(hole & (n2 < rise(d, 19.5, 26.5)), '1f0f16'); p.put(hole & (n2 < rise(d, 22, 30)), '2b141c')
    rim = ~hole & (e < hw + 2.2 / D); p.put(rim & (n2 < rise(d, 17.6, 21.5) * 1.02), '4d2c30'); p.put(rim & (n2 < rise(d, 21, 25) * 1.02), '8d4738')
    return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
for name, fn in (('Emberfall_Town', abbey_town),):
    a = fn(); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); o = Image.new('RGB', im.size, (120, 60, 120)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/places/throat_{name}.png'); print(name, im.size)

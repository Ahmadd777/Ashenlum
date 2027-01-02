# The irons she has tapped swing on into the next clip: laid over her at `belt` of the picture she stands in.   python3 weigher_irons.py -> Weigher/WeigherIrons.png, .json
from weigher_rig import *; import json; from PIL import Image
S = 112; O = 56; MS = 35; N = 22; w.size(S, S); names, pics = [], []
go = lambda a, t, T: a * np.exp(-t / .38) * np.cos(2 * np.pi * t / T)
for n in ('one', 'two'):
    for i in range(N):
        w.size(S, S); p = Pic(); t = (i + 1) * MS / 1000
        if n == 'two': flown(p, O - 6, O + 1, go(1.7, t, .50), 19)
        flown(p, O, O, go(1.1 if n == 'one' else .8, t, .42), 13); names.append(f'irons_{n}_{i}'); pics.append(np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]))
A = np.zeros((S * 6, S * 8, 4), 'u1')
for i, a in enumerate(pics): a[a[..., 3] == 0] = 0; A[i // 8 * S:i // 8 * S + S, i % 8 * S:i % 8 * S + S] = a
Image.fromarray(A).save(f'{HERE}/Weigher/WeigherIrons.png', optimize=True); json.dump(dict(cw=S, ch=S, cols=8, px=O, py=O, names=names, ms=MS), open(f'{HERE}/Weigher/WeigherIrons.json', 'w')); print(len(pics), 'pictures; rim:', sum(bool(a[[0, -1], :, 3].any() or a[:, [0, -1], 3].any()) for a in pics))

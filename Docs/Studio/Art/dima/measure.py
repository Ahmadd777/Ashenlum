# every frame against the limits. Height: rows from the sole line up (flying: all rows). Length: columns; for the dive the longest straight line through the bird, nail included, smear left out
from kit import *; import pegion as pg
bad = 0
def row(n, what, v, lo, hi): global bad; ok = lo <= v <= hi; bad += not ok; print(f'{n:18}{what:22}{v:6.1f}   {lo}..{hi}   {"ok" if ok else "TOO MUCH" if v > hi else "TOO LITTLE"}')
for s in ('Scavenger', 'Pegion'):
    j = json.load(open(f'{HERE}/{s}.json')); im = Image.open(f'{HERE}/{s}.png'); w, h, c = j['cw'], j['ch'], j['cols']
    for i, n in enumerate(j['names']):
        b = im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)).getbbox(); H, L, tip = b[3] - b[1], b[2] - b[0], b[2] - 1 - j['px']; m = n[:4]
        if s == 'Scavenger':
            row(f'{s[:4]} {n}', 'height', j['py'] + 13 - b[1] + 1, 0, {'walk': 32, 'idle': 32}.get(m, 54)); m in ('walk', 'idle') and row(f'{s[:4]} {n}', 'length', L, 0, 60); m == 'walk' and row(f'{s[:4]} {n}', 'beak ahead', tip, 0, 38); n in ('bite_0', 'bite_1') and row(f'{s[:4]} {n}', 'beak ahead', tip, 48, 50); assert b[3] - 1 - j['py'] == 13
        elif m != 'dive': row(f'{s[:4]} {n}', 'height', H, 0, 38)
        else: y, x = np.nonzero(pg.dive(int(n[-1]), False).full()); q = np.stack([x, y], 1); row(f'{s[:4]} {n}', 'longest line', np.sqrt(((q[:, None] - q[None]) ** 2).sum(-1)).max() + 1, 0, 46)
print('all pass' if not bad else f'{bad} FAIL')

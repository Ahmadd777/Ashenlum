# Dima's pictures untouched, her colours only, loose dots, soles that stay, seams of the loops, how long he waits until one stops     python3 check_people.py
import json, sys; sys.dont_write_bytecode = True; import numpy as np; from scipy import ndimage as nd; from PIL import Image; import people_draw as D
def cut(d, n): j = json.load(open(f'{d}/{n}.json')); im = Image.open(f'{d}/{n}.png').convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; return j, {m: np.array(im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h))) for i, m in enumerate(j['names'])}
def dots(G): o = {}; [o.update({m: z[z < 4].tolist()}) for m, a in G.items() for z in [np.bincount(nd.label(a[..., 3] > 0, np.ones((3, 3)))[0].ravel())[1:]] if (z < 4).any()]; return o
B = json.load(open(f'{D.HERE}/Clips_people.json'))['clips']
for n in ('OldBird', 'Boy', 'Baker', 'RopeMan', 'Washer'):
    j0, A = cut(D.DIMA, n); j, G = cut(D.HERE, n); ok = all((A[m] == G[m]).all() for m in A) and j['names'][:len(A)] == j0['names'] and all(j[k] == j0[k] for k in ('cw', 'ch', 'px', 'py')); pal = lambda S: {tuple(c) for a in S.values() for c in a.reshape(-1, 4) if c[3]}
    print(n, len(G), 'pictures | old ones identical:', ok, '| new colours:', len(pal(G) - pal(A)), '| loose dots:', dots(G), '| half see-through dots:', sum(int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()) for a in G.values()))
    y = j['py'] + 13; used = set()
    for c in [c for c in B if c['sheet'] == n]:
        used |= set(c['frames']); F = [G[f] for f in c['frames']]; s = lambda a: ''.join('.#'[int(v)] for v in a[y - 1:y + 1, :j['px'] + (9 if n != 'RopeMan' else 8), 3].any(0)); soles = {s(a) for a in F}; d = lambda a, b: round(float((a != b).any(2).sum() / ((a[..., 3] > 0) | (b[..., 3] > 0)).sum()), 2); st = [q['ms'] for q in c.get('stopAt', [])]; gap = None
        if st:
            at = [sum(c['time'][:i]) for i in range(len(F))]; gap = max((lambda o: next(k for k in range(200) if at[(i + k) % len(F)] in st) and sum(min(45, c['time'][(i + k) % len(F)]) for k in range(o)))(next(k for k in range(200) if at[(i + k) % len(F)] in st)) for i in range(len(F))); miss = [q for q in st if q not in at]; miss and print('   stop inside a picture', miss)
        p = [q for q in c['time'] if q >= 300]; print('  ', c['clip'].split('/')[1].ljust(18), 'loop' if c['loop'] else 'once', str(c['ms']).rjust(6), 'ms', len(c['frames']), 'steps | sole rows:', len(soles), '| biggest change', max([d(a, b) for a, b in zip(F, F[1:])] or [0]), '| seam', d(F[-1], F[0]) if c['loop'] else '-', f'| pauses {p} | longest wait to stop {gap}' if st else '')
    print('   never used:', sorted(set(G) - used))

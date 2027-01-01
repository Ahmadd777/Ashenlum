# Old pictures untouched, loose dots, how much a warning moves, how long the clips are, where the lowest dot lies
import json, numpy as np; from scipy import ndimage as nd; import foes_flow as F, os
from PIL import Image
for n in F.SETS:
    j = json.load(open(f'{F.HERE}/{n}/{n}.json')); im = Image.open(f'{F.HERE}/{n}/{n}.png'); w, h, c = j['cw'], j['ch'], j['cols']; G = {m: np.array(im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h))) for i, m in enumerate(j['names'])}; o, O = F.old(n)
    same = all((G[m] == np.array(g)).all() for m, g in zip(o['names'], O)) and j['names'][:len(o['names'])] == o['names']; loose = {}; edge = []
    for m, a in G.items():
        on = a[..., 3] > 0; lab, k = nd.label(on, np.ones((3, 3))); z = np.bincount(lab.ravel())[1:]; (z < 4).any() and loose.update({m: z[z < 4].tolist()})
        if m not in o['names'] and (on[0].any() or on[:, 0].any() or on[:, -1].any()): edge.append(m)
    print(n, 'old pictures identical:', same, '| loose dots:', loose, '| touch the cell edge (not the floor):', edge)
    ch = lambda a, b: round(float(((a != b).any(2) & ((a[..., 3] > 0) | (b[..., 3] > 0))).sum() / ((a[..., 3] > 0) | (b[..., 3] > 0)).sum()), 2); sil = lambda a, b: round(float(((a[..., 3] > 0) ^ (b[..., 3] > 0)).sum() / ((a[..., 3] > 0) | (b[..., 3] > 0)).sum()), 2)
    S = [G[f] for f in {'Scavenger': F.N('rear', *range(15)), 'Pegion': F.N('hover', *range(13)), 'Weaver': F.WEAVER['tell']['frames']}[n]]; print('  warning, outline changed from picture to picture', [sil(a, b) for a, b in zip(S, S[1:])])
    W = [G[f] for f in {'Scavenger': F.N('step', *range(16)), 'Pegion': F.N('beat', *range(12)), 'Weaver': F.N('sway', *range(8))}[n]]; print('  walk / beat / sway, dots changed', [ch(a, b) for a, b in zip(W, W[1:] + W[:1])])
for c in F.CLIPS: print(' ', c['clip'], c['end'] - 1, 'hundredths,', len(c['frames']), 'pictures')
for k, c in F.WEAVER.items(): print('  Weaver', k, round(len(c['frames']) * c['frameTime'], 2), 's')
print('lowest dot of lie_0 under the middle:', max(np.nonzero(np.array(F.draw(('Pegion', 'lie', 0))[1])[..., 3])[0]) - F.cellbox('Pegion')['py'])

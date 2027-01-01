# Checks that need no eye: feet on the floor, skull never changes, loose dots, how much of a picture changes to the next, reach of the blow against small_hero.py
from hero_flow import *
import small_hero as S
if __name__ == '__main__':
    M, C = build(); OLD = S.moves()
    # feet: a sole that lies on row 0 must go back by exactly 5 dots a picture
    R = [legpic(running(i)) for i in range(16)]; bad = []
    for near, let in ((1, 'hb'), (0, 'H')):
        F = []
        for i in range(16): P = full(running(i)); L = new(); leg(L, V(-.5, round(P['hip'][1] + .5) - .5) + V(.6 * (1 - 2 * near) + .2 * near, 0), *(P['near'] if near else P['far']), bool(near)); F.append(set(np.nonzero(np.isin(L[OY], list(let)))[0] - OX))
        for i in range(16):
            a, b = F[i], F[(i + 1) % 16]
            if a and b: bad.append((near, i, len({x - 5 for x in a} ^ b), sorted(map(int, a)), sorted(map(int, b))))
    print('standing soles, dots that do not stay:', [(('far', 'near')[n], i, c) for n, i, c, *_ in bad])
    def change(a, b): on = (a != '.') | (b != '.'); return ((a != b) & on).sum() / max(1, on.sum())
    print('change from picture to picture (share of his dots), new / old'); 
    for n in ('idle', 'run'): N = [whole(M[n], i) for i in range(len(M[n].pics))]; O = [g for g, _ in OLD[n]]; f = lambda Q: [round(change(Q[i], Q[(i + 1) % len(Q)]), 2) for i in range(len(Q))]; print(' ', n, f(N), '/', f(O))
    for n in ('run_start', 'run_stop', 'turn', 'air', 'land_soft', 'land_hard', 'hurt', 'kneel', 'idle_look', 'fall', 'dash'): N = [whole(M[n], i) for i in range(len(M[n].pics))]; print(' ', n, [round(change(a, b), 2) for a, b in zip(N, N[1:])])
    # seams: last picture of one move against the first of what follows
    for a, i, b, j in (('run_start', -1, 'run', 2), ('turn', -1, 'run', 4), ('dash_run', -1, 'run', 15), ('run_stop', -1, 'idle', 0), ('land_soft', -1, 'idle', 0), ('takeoff', -1, 'air', 0), ('air', -1, 'fall', 0), ('dash_air', -1, 'air', 5), ('wall_jump', -1, 'air', 1), ('idle', -1, 'idle', 0), ('idle', 0, 'run_start', 0), ('run', 4, 'run_stop', 0), ('run', 4, 'turn', 0)):
        x = whole(M[a], range(len(M[a].pics))[i]); print('  seam', a, '->', b, j, round(change(x, whole(M[b], j)), 2))
    # loose dots: pieces under 3 dots that are neither flame, bone nor light
    from scipy import ndimage as nd
    for hot in (0, 1, 2):                                    # every weapon, healthy and near death. A dot of cloth, limb or blade may not hang free
        lo = {}; G = everything(M, hot)
        for n, v in G.items():
            for i, (g, _) in enumerate(v):
                on = np.isin(g, list('kdmlHhb')); lab, k = nd.label(g != '.', np.ones((3, 3))); z = np.bincount(lab.ravel()); c = sum(1 for q in range(1, k + 1) if z[q] < 5 and on[lab == q].any())
                if c: lo.setdefault(n, []).append((i, c))
        print('loose dots of cloth or limb,', ('Hero', 'HeroHot', 'HeroWarm')[hot], sum(len(v) for v in G.values()), 'pictures:', lo)
    # reach: outermost dots of arc and blade
    def box(g, c='WieE'): ys, xs = np.nonzero(np.isin(g, list('We')) | (g == 'i')); return int(xs.min() - OX), int(ys.min() - OY), int(xs.max() - OX), int(ys.max() - OY)
    for n in S.BLADE: print('  reach', n, 'old', box(arc(*S.read()[n][2]['arc'])), 'new', box(arc(*map(str, M[n].arcs[0]))), 'with blade old', box(OLD[n][2][0]), 'new', box(upper(M[n], 0)))
    print('  reach strike3', box(arc(*map(str, M['strike3'].arcs[0]))))
    for w in ('cinder-fists', 'lumen-spear', 'moonless-katana', 'moonless-katana-drawn'):
        for n in ('strike', 'strike2', 'up', 'down'):
            if w[-5:] == 'drawn' and n not in ('strike', 'strike2'): continue
            a = box(OLD[n + '-' + w][2][0]); b = box(upper(M[n], 0, 0, w, n)); print('  ', w, n, 'old', a, 'new', b)

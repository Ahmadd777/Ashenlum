"""The double blow: is it itself, and does a string of it stay a string? python3 double.py [write] -> double_blow.mp3"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3, preview
G = groups([mock3.scene.NEW]); Q = ('HitDealt', 'HitBone', 'HitDouble', 'HitFleshHeavy', 'HitFleshLast', 'Kill')
def row(q, gap, c=3, pad=1.2):
    y = np.zeros((int((gap * (c - 1) + pad) * SR), 2)); [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i, x in ((int(gap * j * SR), read(G[q][j % len(G[q])])[:len(y) - int(gap * j * SR)]) for j in range(c))]; return y
def phone(m): return sosfilt(butter(4, 300, 'high', fs=SR, output='sos'), m)
def shape(f, small):
    m = read(f).mean(1)[:int(.4 * SR)]; m = phone(m) if small else m; P = 10 * np.log10(picture(np.pad(m, (0, max(0, int(.4 * SR) - len(m))))) + 1e-9); P = np.maximum(P, P.max() - 45); P -= P.mean(); k = np.array([0, 2, 4, 6, 9, 14, 22, 40]); v = np.array([P[:, a:b].mean(1) for a, b in zip(k, k[1:])]).ravel(); return v / np.linalg.norm(v)
if __name__ == '__main__':
    print(HEAD); [print(line(q, G[q])) for q in Q]
    for q in Q[:1] + Q[2:]:
        xs = [read(f).mean(1) for f in G[q]]; lo = np.mean([loud(sosfilt(butter(4, 120, 'low', fs=SR, output='sos'), x)) for x in xs]); wl = np.mean([10 * np.log10((sosfilt(butter(4, 120, 'low', fs=SR, output='sos'), x)[:SR // 4] ** 2).mean()) for x in xs]); d = []
        for g in (.33, .40): y = row(q, g).mean(1); e = 20 * np.log10(env(y, 20) + 1e-9); i = lambda s: int(s * SR); d.append(f'{g}: falls {min(e[i(g * j):i(g * j + .04)].max() - e[i(g * j - .05):i(g * j - .02)].max() for j in (1, 2)):.0f} dB before the next, string {loud(y) - np.mean([loud(x) for x in xs]):+.1f} dB')
        print(f'{q:14} weight under 120 Hz {wl:.1f} dB, phone (over 300 Hz) {np.mean([loud(phone(x)) for x in xs]):.1f} dB | ' + ' | '.join(d))
    for small in (0, 1):
        X = [shape(f, small) for q in Q for f in G[q]]; Y = [q for q in Q for f in G[q]]; S = np.array(X) @ np.array(X).T; np.fill_diagonal(S, -9); ok = [Y[i] == Y[S[i].argmax()] for i in range(len(Y)) if Y[i] == 'HitDouble']; wrong = sum(Y[S[i].argmax()] == 'HitDouble' for i in range(len(Y)) if Y[i] != 'HitDouble'); A = np.array(Y); D = A == 'HitDouble'; print('phone' if small else 'full ', f'HitDouble finds its own kind {sum(ok)} of {len(ok)}, others taken for it {wrong};  likeness', {q: round(float(S[np.ix_(D, A == q)][S[np.ix_(D, A == q)] > -9].mean()), 2) for q in Q})
    if 'write' in sys.argv:
        t = preview.Tape('double_blow'); two = lambda *a: np.concatenate(a)
        for w, a in (('a normal blow', ('HitDealt',)), ('the DOUBLE blow', ('HitDouble',)), ('normal', ('HitDealt',)), ('DOUBLE', ('HitDouble',))): t.add(row(a[0], 1, 1, 1.1), w, .25)
        for g in (.4, .33): t.add(row('HitDealt', g), f'three normal blows, {g} s apart', .35); t.add(row('HitDouble', g), f'three DOUBLE blows, {g} s apart', .5)
        for w, q in (('for comparison: heavy', 'HitFleshHeavy'), ('nearly dead', 'HitFleshLast'), ('kill', 'Kill')): t.add(row(q, 1, 1, 1.3), w, .2)
        n_ = lambda ev, s: mock3.play(ev, s); t.add(n_([('ScavengerAttack', 0, 1), ('HitTaken', .05, 1)], 1.3), 'a bite that hits him', .3); t.add(n_([('ScavengerAttack', 0, 1), ('ScavengerStuck', .03, 1)], 1.3), 'a bite that misses: the bill is stuck', .3)
        for q, w in (('ScavengerTug', 'it pulls, three takes'), ('ScavengerFree', 'it is free')): t.add(n_([(q, .35 * i, 1) for i in range(3 if 'Tug' in q else 1)], 1.6), w, .2)
        t.write(); f = preview.OUT + '/index.json'; ix = json.load(open(f)) if (json := __import__('json')) else 0; ix['files'].update(preview.index); json.dump(ix, open(f, 'w'), indent=1, ensure_ascii=False)

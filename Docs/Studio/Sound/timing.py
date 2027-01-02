"""Do the warnings grow to the end of the wind-up, and does it go quiet before the blow? And can four birds be told apart? python3 -I timing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, glob
from compare import *
E_ = os.environ.get("EFF", os.path.join(os.path.dirname(os.path.abspath(__file__)), "Effects")) + "/"
WIND = dict(ScavengerTell=.85, PegionTell=.80, KiwiTell=.75, WeaverTell=.80, WeigherSquat=.50, WeigherSquatShort=.25, WeigherShadow=.70, WeigherDraw=.50, WeigherDrawShort=.26, WeigherPeckTell=.38, WeigherHopTell=.40, WeigherSquatFar=.50, WeigherSquatShortFar=.25, WeigherShadowShort=.52)
if __name__ == '__main__':
    print('warning          wind-up  loudest at   in the last third   audible by   150 ms after the end')
    for q, w in WIND.items():
        r = []
        for f in sorted(glob.glob(E_ + q + '_*.wav')):
            e = env(read(f).mean(1), 40); d = 20 * np.log10(e / e.max() + 1e-9); i = lambda s: min(len(d) - 1, int(s * SR)); r.append((e.argmax() / SR + .02, 10 * np.log10((e[i(w * .66):i(w)] ** 2).sum() / (e ** 2).sum()), np.argmax(d > -20) / SR, d[i(w + .15)]))
        r = np.array(r); print(f'{q:16} {w:5.2f}   {r[:,0].mean():5.2f} s      {100 * 10 ** (r[:,1].mean() / 10):4.0f} %            {r[:,2].mean():.2f} s       {r[:,3].mean():5.0f} dB')
    # nearest neighbour, every sound of a bird against all the others, its own kind of event left out of the reckoning only for itself
    X, Y, N = [], [], []
    for b in ('Scavenger', 'Pegion', 'Kiwi', 'Weaver'):
        for f in sorted(glob.glob(E_ + b + '*.wav')):
            m = read(f).mean(1)[:SR]; P = 10 * np.log10(picture(np.pad(m, (0, SR - len(m)))) + 1e-9); P = np.maximum(P, P.max() - 50); P -= P.mean(); a = np.array([P[:, j:j + 10].mean(1) for j in range(0, 100, 10)]); X.append(a.ravel() / np.linalg.norm(a)); Y.append(b); N.append(os.path.basename(f))
    X = np.array(X); S = X @ X.T; np.fill_diagonal(S, -9); hit = [Y[i] == Y[S[i].argmax()] for i in range(len(Y))]; print(f'nearest other sound is the same bird: {100 * np.mean(hit):.0f} % of {len(Y)} (chance 25)')
    # the same again, but a hurt may not answer for a hurt: first what all hurts (deaths, warnings ...) share is taken away, then only its other kinds of sounds may answer
    role = [re.sub('Long|Scavenger|Pegion|Kiwi|Weaver', '', n.split('_')[0]).replace('Wing', 'Step').replace('Sway', 'Step') for n in N]; Z = []
    for f in N:
        m = read(E_ + f).mean(1)[:SR]; P = 10 * np.log10(picture(np.pad(m, (0, max(0, SR // 2 - len(m))))).mean(1) + 1e-9); Z.append(P - P.mean())
    Z = np.array(Z)
    for q in set(role): w = [i for i in range(len(Y)) if role[i] == q]; Z[w] -= Z[w].mean(0)
    Z /= np.linalg.norm(Z, axis=1)[:, None]; T = Z @ Z.T; ok = []
    for i in range(len(Y)): T[i, [j for j in range(len(Y)) if role[j] == role[i]]] = -9; ok.append(Y[i] == Y[T[i].argmax()])
    print(f'same bird, when only its other kinds of sounds may answer: {100 * np.mean(ok):.0f} %  ' + '  '.join(f'{b} {100 * np.mean([o for o, y in zip(ok, Y) if y == b]):.0f}' for b in dict.fromkeys(Y)))
    print('wrong:', ', '.join(f'{N[i]}~{N[S[i].argmax()]}' for i in range(len(Y)) if not hit[i])[:400])

"""Are the warnings different things? Each take of each warning looks for its nearest neighbour among all takes of all warnings. python3 -I apart.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; from timing import WIND, E_
def shape(f, w):
    m = read(f).mean(1)[:int(w * SR)]; P = 10 * np.log10(picture(np.pad(m, (0, max(0, int(.25 * SR) - len(m))))) + 1e-9); P = np.maximum(P, P.max() - 50); P = P - P.mean(); k = np.linspace(0, P.shape[1], 9).astype(int); return np.array([P[:, a:b].mean(1) for a, b in zip(k, k[1:])]).ravel()
X, Y = [], []
for q, w in WIND.items():
    for f in sorted(glob.glob(E_ + q + '_*.wav')): X.append(shape(f, w)); Y.append(q.replace('Short', ''))
X = np.array(X); X /= np.linalg.norm(X, axis=1)[:, None]; S = X @ X.T; np.fill_diagonal(S, -9); ok = [Y[i] == Y[S[i].argmax()] for i in range(len(Y))]; print(f'nearest warning is the same warning: {sum(ok)} of {len(ok)}'); np.fill_diagonal(S, np.nan); N = list(dict.fromkeys(Y)); A = np.array(Y)
print(' ' * 16 + ''.join(f'{b[-9:]:>11}' for b in N)); [print(f'{a:16}' + ''.join(f'{np.nanmean(S[np.ix_(A == a, A == b)]):11.2f}' for b in N)) for a in N]

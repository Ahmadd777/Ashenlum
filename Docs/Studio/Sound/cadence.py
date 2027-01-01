"""Steps in a row: do they stay steps? python3 cadence.py [folder]   dip = how far the sound falls between two steps (dB, median; over 10 dB an ear still counts them)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *
def row(files, gap, count=24, seed=2):
    r = np.random.default_rng(seed); y = np.zeros((int((count * gap + 1.5) * SR), 2)); at = []
    for i in range(count):
        x = read(files[r.integers(len(files))]); k = 1 + r.uniform(-.05, .05); x = np.stack([np.interp(np.arange(int(len(x) / k)) * k, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); j = int((i * gap + .05) * SR); y[j:j + len(x)] += x; at.append(j)
    return y, at
def dips(y, at):
    e = 20 * np.log10(env(y.mean(1), 15) + 1e-9); d = []
    for a, b in zip(at[3:], at[4:]): p = e[a:a + int(.03 * SR)].max(); d.append(p - e[a + int(.03 * SR):b - int(.012 * SR)].min())
    return np.median(d), min(d)
if __name__ == '__main__':
    H = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else H + '/Effects'
    for nm, d in (('now', H + '/../../../Assets/Sound/Effects'), ('new', F)):
        for q, f in groups([d]).items():
            if q.startswith('Footstep') or q in ('ScavengerStep', 'KiwiStep'): print(f'{nm} {q:16}', '  '.join(f'every {g:.2f} s: {dips(*row(f, g))[0]:4.1f} ({dips(*row(f, g))[1]:4.1f}) loud {loud(row(f, g)[0].mean(1)):.1f}' for g in (.30, .24, .18)))

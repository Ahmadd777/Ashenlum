"""Less life, harder blows: what sounds in each tier, and does it add up? python3 tiers.py [write] -> tiers.mp3"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3, preview; from double import phone, shape
from longlook import load
G = groups([mock3.scene.NEW]); low = lambda m: sosfilt(butter(4, 120, 'low', fs=SR, output='sos'), m)
ROWS = {'normal': (('HitDealt',), ('HitDealt', 'HitUnder'), ('HitDealt', 'HitBurn')), 'last of the chain': (('HitFleshHeavy',), ('HitFleshHeavy', 'HitUnder'), ('HitFleshLast', 'HitBurn')),
        'double': (('HitDouble',), ('HitDouble', 'HitUnder'), ('HitDouble', 'HitBurn')), 'kill': (('Kill',), ('Kill', 'HitUnder'), ('Kill', 'HitBurn'))}
TIER = ('whole', 'cracked', 'burning'); STEP = (.45, .41, .38)     # .40 / .36 / .33 s and the .05 s the game stands still
def one(row, i, swing=None):
    """all layers in one frame; take i of each. swing: seconds the swing starts before the blow"""
    xs = [(read(G[q][(i * (1 + 2 * k) + k) % len(G[q])]) * bank.volume(q), 0. if swing is None else swing) for k, q in enumerate(row)]
    if swing is not None: xs += [(read(G[q][i % len(G[q])]) * bank.volume(q), 0.) for q in (('Attack', 'FireTongue') if 'HitBurn' in row else ('Attack',))]
    y = np.zeros((max(int(a * SR) + len(x) for x, a in xs), 2)); [y.__setitem__(slice(int(a * SR), int(a * SR) + len(x)), y[int(a * SR):int(a * SR) + len(x)] + x) for x, a in xs]; return y
def string(rows, gap, swing=.05, pad=1.):
    y = np.zeros((int((gap * len(rows) + pad) * SR), 2))
    for j, r in enumerate(rows): x = one(r, j, swing); i = int(j * gap * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x
    return y
def aw(m, cut=None):
    """A-weighted energy of the first 150 ms after the blow, dB; cut: nothing under it, a small speaker"""
    m = m[:int(.15 * SR)]; m = sosfilt(butter(4, cut, 'high', fs=SR, output='sos'), m) if cut else m; F = np.abs(np.fft.rfft(m, 1 << 14)) ** 2; f = np.fft.rfftfreq(1 << 14, 1 / SR) ** 2 + 1e-9
    W = (12194. ** 2 * f ** 2 / ((f + 20.6 ** 2) * np.sqrt((f + 107.7 ** 2) * (f + 737.9 ** 2)) * (f + 12194. ** 2))) ** 2 * 10 ** .2; return 10 * np.log10((F * W).sum() / (1 << 14) / (.15 * SR) * 2)
def steps():
    """swing and blow in one frame, as the game and the film do it; mean of 12"""
    print(f'{"":18}{"tier":9}{"A 150ms":>9}{"A >250":>8}{"<120":>7}{"peak":>6}'); ok = True; out = []
    for w, ts in ROWS.items():
        V = []
        for j, r in enumerate(ts): ys = [one(r, i, 0.) for i in range(12)]; m = [y.mean(1) for y in ys]; V.append((np.mean([aw(x) for x in m]), np.mean([aw(x, 250) for x in m]), np.mean([10 * np.log10((low(x)[:SR // 4] ** 2).mean()) for x in m]), max(np.abs(one(r, i)).max() for i in range(12)), max(np.abs(y).max() for y in ys))); print(f'{w:18}{TIER[j]:9}{V[-1][0]:9.1f}{V[-1][1]:8.1f}{V[-1][2]:7.1f}{V[-1][3]:6.2f}{V[-1][4]:6.2f}')
        ok &= all(V[0][k] < V[1][k] < V[2][k] for k in range(3)); out.append((w, V))
    print('every step rises:', ok); return out
if __name__ == '__main__':
    steps()
    if 'steps' in sys.argv: sys.exit()
    print(f'{"":18}{"tier":9}{"peak":>6}{"+swing":>8}{"loud":>7}{"<120":>7}{"phone":>7}{"falls":>7}{"string":>8}')
    T = {}
    for w, tiers in ROWS.items():
        for j, r in enumerate(tiers):
            ys = [one(r, i) for i in range(6)]; m = [y.mean(1) for y in ys]; s = [np.abs(one(r, i, .05)).max() for i in range(6)]; g = STEP[j]; z = string([r] * 3, g, 0.).mean(1); e = 20 * np.log10(env(z, 20) + 1e-9); I = lambda a: int(a * SR)
            fall = min(e[I(g * k):I(g * k + .05)].max() - e[I(g * k - .05):I(g * k - .02)].max() for k in (1, 2)); L = np.mean([loud(x) for x in m]); T[w, j] = L
            print(f'{w:18}{TIER[j]:9}{max(np.abs(y).max() for y in ys):6.2f}{max(s):8.2f}{L:7.1f}{np.mean([10 * np.log10((low(x)[:SR // 4] ** 2).mean()) for x in m]):7.1f}{np.mean([loud(phone(x)) for x in m]):7.1f}{fall:7.0f}{loud(z) - L:+8.1f}   ' + ' + '.join(r))
    # is the crack of the double blow still there? 30-90 ms after it, over 300 Hz, against what lies under it
    for q in ('HitUnder', 'HitBurn'): a = [phone(read(f).mean(1))[int(.03 * SR):int(.09 * SR)] for f in G['HitDouble']]; b = [phone(read(f).mean(1))[int(.03 * SR):int(.09 * SR)] for f in G[q]]; print(f'crack of HitDouble over {q}: {10 * np.log10(np.mean([(x ** 2).mean() for x in a]) / np.mean([(x ** 2).mean() for x in b])):.0f} dB')
    W = lambda r: np.mean([10 * np.log10((phone(one(r, i).mean(1))[int(.08 * SR):int(.28 * SR)] ** 2).mean()) for i in range(6)])     # the same blow, behind its edge, through a phone
    for w, ts in ROWS.items(): print(f'{w}: over 300 Hz from .08 to .28 s, against whole: cracked {W(ts[1]) - W(ts[0]):+.1f} dB, burning {W(ts[2]) - W(ts[0]):+.1f} dB')
    import tempfile; d = tempfile.mkdtemp(); save = lambda n_, y: (wavfile.write(f'{d}/{n_}.wav', SR, (np.clip(y / 1.6, -1, 1) * 32767).astype(np.int16)), f'{d}/{n_}.wav')[1]
    for small in (0, 1):
        C = [(k, shape(save(f'{k}{j}', one(r, j)), small)) for k, r in (('normal burning', ROWS['normal'][2]), ('double burning', ROWS['double'][2]), ('normal cracked', ROWS['normal'][1]), ('double cracked', ROWS['double'][1]), ('normal', ROWS['normal'][0]), ('double', ROWS['double'][0])) for j in range(6)]; S = np.array([v for _, v in C]); S = S @ S.T; np.fill_diagonal(S, -9); dbl = [k.startswith('double') for k, _ in C]; print('phone' if small else 'full ', 'double or not, told right by its nearest neighbour:', sum(dbl[i] == dbl[S[i].argmax()] for i in range(len(C))), 'of', len(C))
    # the fire that stays
    fl = load(mock3.M + 'FlameNear.mp3'); m = fl[4 * SR:48 * SR].mean(1); h = SR // 50; e = np.sqrt(np.add.reduceat(m[:len(m) // h * h] ** 2, np.arange(0, len(m) // h * h, h)) / h); d_ = 20 * np.log10(e); d_ -= d_.mean(); a = np.correlate(d_, d_, 'full')[len(d_) - 1:]; a /= a[0]
    print(f'FlameNear: loud {loud(m):.1f}; its level wanders {d_.std():.1f} dB; strongest return between .25 and 4 s {a[12:200].max():.2f} (a beat is over .5); shares', [round(x) for x in shares(m)])
    for w, n_, v in (('air of Ashfall', 'AirAshfall', 1.), ('music of Ashfall', 'Ashfall', .62), ('BossWeigher', 'BossWeigher', .62)): x = load(mock3.M + n_ + '.mp3')[8 * SR:48 * SR].mean(1) * v; B_ = lambda z: 10 * np.log10((bp(z, 150, 900, 2) ** 2).mean()); print(f'   150-900 Hz against {w}: {B_(m) - B_(x):+.0f} dB')
    N = lambda q, i=0: read(G[q][i]) * bank.volume(q)
    def pad(x, k): return np.pad(x, ((0, max(0, k - len(x))), (0, 0)))[:k]
    u, t_ = N('FlameUp'), N('HitTaken'); k = max(len(u), len(t_)); print(f'FlameUp over HitTaken in the same frame {mock3.over(pad(u, k), pad(t_, k)):+.0f} dB, .10 s later {mock3.over(np.pad(u, ((4410, 0), (0, 0))), pad(t_, k + 4410)):+.0f} dB')
    for q in ('FlameDown', 'FlameUp', 'Heal'):
        x = N(q).mean(1); cen = lambda z: (lambda F, f: (F * f).sum() / F.sum())(np.abs(np.fft.rfft(z)) ** 2, np.fft.rfftfreq(len(z), 1 / SR)); i = lambda a: int(a * SR); print(f'{q}: loud in the game {loud(x):.1f}; its middle goes from {cen(x[i(.03):i(.15)]):.0f} to {cen(x[i(.35):i(.5)]):.0f} Hz')
    if 'write' in sys.argv:
        t = preview.Tape('tiers'); S = lambda j: [ROWS[w][j] for w in ('normal', 'normal', 'last of the chain')]; fire = lambda sec: fl[6 * SR:][:int(sec * SR)]
        def scene_(j, rows, pad_=1.3): y = string(rows, STEP[j], .05, pad_); return y + fire(len(y) / SR)[:len(y)] if j == 2 else y
        for j in range(3): t.add(scene_(j, S(j)), f'{TIER[j].upper()}: two blows and the last of the chain, {STEP[j]} s apart' + (', his fire under it' if j == 2 else ''), .5)
        for j in range(3): t.add(scene_(j, [ROWS['double'][j]] * 2 + [ROWS['kill'][j]]), f'{TIER[j]}: two double blows and a kill', .5)
        y = np.zeros((int(4.5 * SR), 2)); f = fire(4.5).copy(); w = np.interp(np.arange(len(f)) / SR, (0, .55, 1.1, 2.9, 3.6, 4.5), (0, 0, 1, 1, 0, 0)); y += f * w[:, None]
        for q, a in (('HitTaken', .4), ('FlameUp', .5), ('FlameDown', 2.9)): x = N(q); i = int(a * SR); y[i:i + len(x)] += x
        t.add(y, 'he is struck and falls a tier (.5 FlameUp, his fire stays), then he heals over it (2.9 FlameDown, it goes)', .4)
        for q in ('SwingBurn', 'FlameUp', 'FlameDown', 'BurnAway'): t.add(N(q), 'alone: ' + q, .3)
        t.add(fire(6.) * 10 ** (12 / 20) * np.minimum(1, np.minimum(np.arange(6 * SR), np.arange(6 * SR)[::-1]) / SR)[:, None], 'FlameNear alone, 12 dB louder than in the game', .1)
        t.write(); f = preview.OUT + '/index.json'; ix = json.load(open(f)); ix['files'].update(preview.index); json.dump(ix, open(f, 'w'), indent=1, ensure_ascii=False)

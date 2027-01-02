"""Her sign, "she has understood you": is it alone in the fight, and are two irons two? python3 weigher_count.py [folder of effects] ; python3 weigher_count.py write -> weigher_count.mp3
likeness: shape() of double.py, seven moments of .4 s in 24 bands, 1 = the same picture. ring: how much of .06 to .30 s lies within 2 % of ONE frequency (500-4000 Hz): a bell has it, a knock has not."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3; from double import shape, phone
def ring(x):
    m = x[int(.06 * SR):int(.30 * SR)]; m = np.pad(m, (0, max(0, int(.24 * SR) - len(m)))) * np.hanning(int(.24 * SR)); F = np.abs(np.fft.rfft(m, 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / SR); z = (f > 500) & (f < 4000); p = f[z][F[z].argmax()]; return 100 * F[(f > p * .98) & (f < p * 1.02)].sum() / (F[f > 60].sum() + 1e-12), p
def table(folder, extra=('Clang', 'ClangWall', 'HitDouble', 'HitDealt', 'Attack', 'PanRise', 'PanCreak')):
    import tempfile; G = groups([folder]); d = tempfile.mkdtemp(); G['WeigherEye'] = [(wavfile.write(f'{d}/{i}.wav', SR, (read(f)[int(.3 * SR):] * 32767).astype(np.int16)), f'{d}/{i}.wav')[1] for i, f in enumerate(G['WeigherEye'])] if 'WeigherEye' in G else []     # from its clang on
    S = ('WeigherEye', 'WeigherCountTwo'); Q = [q for q in G if q.startswith(('Weigher', 'Iron', 'Net')) or q in extra]; ref = groups([mock3.scene.NEW]); out = {}
    V = {s: {q: np.array([shape(f, s) for f in (ref if q in S and q not in G else G)[q]]) for q in list(Q) + list(S)} for s in (0, 1)}
    for q in Q:
        r = [ring(read(f).mean(1)) for f in G[q]]; out[q] = (max(r)[0], max(r)[1], *(float((V[s][q] @ V[s][k].T).max()) for s in (0, 1) for k in S))
    return out
def pair(gap, before=None):
    """the two taps of CountTwo at another distance: the same file cannot be pulled apart, so they are played again from the same recordings"""
    import weigher as W, kit; kit.rng = np.random.default_rng(3); y = W.two(gap); return np.pad(y, (0, max(0, int(1.2 * SR) - len(y))))[:int(1.2 * SR)]
def dip(y, t0, gap):
    """how far the level (5 ms) falls between the taps, and how high the second one climbs over that, dB; over 300 Hz"""
    m = phone(y); h = int(.005 * SR); e = 20 * np.log10(np.sqrt(np.convolve(m ** 2, np.ones(h) / h, 'same')) + 1e-9); i = lambda s: int(s * SR); return e[i(t0):i(t0 + .015)].max() - e[i(t0 + .02):i(t0 + gap - .003)].min(), e[i(t0 + gap):i(t0 + gap + .015)].max() - e[i(t0 + gap - .02):i(t0 + gap - .003)].max()
if __name__ == '__main__' and 'write' not in sys.argv:
    fs = sys.argv[1:] or [mock3.scene.NEW]; A = [table(f) for f in fs]
    print(f'{"":21}' + '   |   '.join('ring  at Hz | like eye, two | phone eye, two' for _ in A))
    for q in sorted(A[-1]): print(f'{q:21}' + '   |   '.join((f'{a[q][0]:4.0f} {a[q][1]:6.0f} |  {a[q][2]:5.2f} {a[q][3]:5.2f}  |  {a[q][4]:5.2f} {a[q][5]:5.2f} ') if q in a else ' ' * 44 for a in A))
    import glob
    hits = [phone(read(f).mean(1)) for f in groups([mock3.scene.NEW])['HitDealt']]
    for g in (.054, .09, .12, .14, .18): y = pair(g); z = np.zeros(len(y) + 4410); z[2955:2955 + len(y)] += y / np.abs(y).max() * .8; h = read(groups([mock3.scene.NEW])['HitDealt'][0]).mean(1); z[:len(h)] += h[:len(z)]; d, u = dip(y, 0, g); d2, u2 = dip(z, .067, g); print(f'taps {1000 * g:.0f} ms apart: falls {d:.1f} dB between, the second climbs {u:.1f} dB | his blow 67 ms before the first: {d2:.1f}, {u2:.1f}')
    from longlook import load; G = groups([mock3.scene.NEW]); m = load(mock3.M + 'BossWeigher.mp3') * .62       # over her music, everywhere in its loop, and the irons in the music itself
    for q in ('WeigherEye', 'WeigherCountTwo'):
        x = read(G[q][0])[int(.3 * SR) * (q == 'WeigherEye'):]; o = [mock3.over(x, m[int(s * SR):int(s * SR) + len(x)]) for s in np.arange(0, 72, .7)]; print(f'{q} over her music: {np.median(o):.0f} dB, worst place {min(o):.0f}')
    r = [(ring(m[int(s * SR):int(s * SR) + SR].mean(1)), s) for s in np.arange(0, 74, .15)]; print('most ringing place in the music:', max(r))
if __name__ == '__main__' and 'write' in sys.argv:
    import preview, json; t = preview.Tape('weigher_count'); G = groups([mock3.scene.NEW]); z = np.load('/tmp/wf.npy').astype(float)
    al = lambda q, i=0, s=1.6: np.pad(read(G[q][i]), ((0, int(3 * SR)), (0, 0)))[:int(s * SR)]
    old = pair(.054)[:int(1.6 * SR)]; old = np.repeat(old[:, None], 2, 1) * .6 / np.abs(old).max()
    for _ in range(2): t.add(al('WeigherCount'), 'ONE: one iron', .3)
    for i in range(2): t.add(al('WeigherCountTwo', i), 'TWO: two irons, .14 s apart, the second higher', .3)
    t.add(old, 'for comparison: two irons .054 s apart, as far as the picture shows them', .4); t.add(al('WeigherOutwitted', 0, .7), 'OUTWITTED: her irons knock dead', .7)
    for q in ('WeigherIron', 'WeigherHopTell', 'IronOff'): t.add(al(q, 0, 1.), 'other irons of hers, they do not ring: ' + q, .1)
    for w, a, b in (('from the film: ONE', 11.6, 15.), ('from the film: TWO', 18.8, 22.), ('from the film: ONE again, then TWO before part 3', 38., 41.), ('TWO', 46.9, 49.2), ('from the film: she jumps across and he was not fooled: OUTWITTED', 56.6, 60.), ('from the film: TWO, her answer, OUTWITTED, his last blows', 69.4, 73.4)):
        x = z[int(a * SR):int(b * SR)].copy(); k = int(.05 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; t.add(x, w, .4)
    t.write(); f = preview.OUT + '/index.json'; ix = json.load(open(f)); ix['files'].update(preview.index); json.dump(ix, open(f, 'w'), indent=1, ensure_ascii=False)

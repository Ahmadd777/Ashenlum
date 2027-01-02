"""The tongue of fire (FireTongue) beside the dry swing. python3 fire_tongue.py [write] -> fire_tongue.mp3"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3, preview; from tiers import aw, G, ROWS, low
from double import phone
V = lambda q, i: read(G[q][i % len(G[q])]) * bank.volume(q)
def lay(qs, i, sec=1.1):
    y = np.zeros((int(sec * SR), 2)); [y.__setitem__(slice(0, min(len(x), len(y))), y[:min(len(x), len(y))] + x[:len(y)]) for x in (V(q, i) for q in qs)]; return y
def string(qs, gap=.33, k=3, sec=1.4):
    y = np.zeros((int((gap * (k - 1) + sec) * SR), 2)); [y.__setitem__(slice(int(j * gap * SR), int(j * gap * SR) + int(sec * SR)), y[int(j * gap * SR):int(j * gap * SR) + int(sec * SR)] + lay(qs, j, sec)) for j in range(k)]; return y
def cen(x, a, b): z = x[int(a * SR):int(b * SR)] * np.hanning(int(b * SR) - int(a * SR)); F = np.abs(np.fft.rfft(z)) ** 2; f = np.fft.rfftfreq(len(z), 1 / SR); k = f > 120; return (F * f)[k].sum() / F[k].sum()
dry, burn = ('Attack',), ('Attack', 'FireTongue'); hd, hb = dry + ROWS['normal'][0], burn + ROWS['normal'][2]
if __name__ == '__main__':
    lv = lambda m, a, b: 10 * np.log10((phone(m)[int(a * SR):int(b * SR)] ** 2).mean())
    for w, a, b in (('the swing alone', dry, burn), ('swing and blow on flesh', hd, hb)):
        A = [lay(a, i).mean(1) for i in range(12)]; B = [lay(b, i).mean(1) for i in range(12)]; m = lambda f: np.mean([f(x) for x in B]) - np.mean([f(x) for x in A]); print(f'{w}: burning over dry: {m(aw):+.1f} dB (A, .15 s), phone {m(lambda x: aw(x, 250)):+.1f}, first .03 s {m(lambda x: lv(x, 0, .03)):+.1f}, .03-.2 s {m(lambda x: lv(x, .03, .2)):+.1f}, under 120 Hz {m(lambda x: 10 * np.log10((low(x)[:SR // 4] ** 2).mean())):+.1f}; loud {np.mean([loud(x) for x in A]):.1f} -> {np.mean([loud(x) for x in B]):.1f}; highest peak {max(np.abs(lay(b, i)).max() for i in range(12)):.2f}')
    xs = [V('FireTongue', i).mean(1) for i in range(6)]; print('it flies away: middle of the sound, Hz, at 0-.04, .04-.1, .1-.16, .16-.24 s:', [round(np.mean([cen(x, a, b) for x in xs])) for a, b in ((0, .04), (.04, .1), (.1, .16), (.16, .24))], 'level, dB:', [round(np.mean([lv(x, a, b) - lv(x, 0, .04) for x in xs]), 1) for a, b in ((0, .04), (.04, .1), (.1, .16), (.16, .24), (.28, .33))])
    for w, q in (('tongue alone', ('FireTongue',)), ('swing + tongue', burn), ('dry swing', dry)):
        e = 20 * np.log10(env(string(q).mean(1), 20) + 1e-9); i = lambda s: int(s * SR); print(f'{w}, every .33 s: falls', [round(e[i(.33 * (j - 1)):i(.33 * j)].max() - e[i(.33 * j - .04):i(.33 * j - .01)].mean()) for j in (1, 2)], 'dB before the next')
    if 'write' in sys.argv:
        t = preview.Tape('fire_tongue'); t.add(string(hb, .33), 'three BURNING blows, .33 s apart: swing, tongue, blow', .6); t.add(string(hd, .40), 'three DRY blows, .40 s apart, as after healing', .8); t.add(string(burn, .33), 'the same without the blow: swing and tongue', .5); t.add(string(dry, .40), 'swing alone', .5); t.add(np.concatenate([lay(('FireTongue',), j, .8) for j in range(3)]), 'the tongue alone, three takes', .3); t.write()
        import json; f = preview.OUT + '/index.json'; ix = json.load(open(f)); ix['files'].update(preview.index); json.dump(ix, open(f, 'w'), indent=1, ensure_ascii=False)

"""The eye in the shadow, and the net. python3 weigher_eye.py [write] -> weigher_eye.mp3. An answer as 05_minds (b2) has it, counted from her leaving; music BossWeigher at .62 and the air under it."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weigher_count as C; from weigher_fight import B; from compare import *; import bank, mock3, preview; from longlook import load
from fractions import Fraction; from scipy.signal import resample_poly
G = groups([mock3.scene.NEW]); M = load(mock3.M + 'BossWeigher.mp3') * .62; AIR = load(mock3.M + 'AirTown.mp3'); LAND = (1.29, 1.12, 1.10)
phone2 = lambda x: sosfilt(butter(4, 300, 'high', fs=SR, output='sos'), x, axis=0)
def fall(part, z=0., eye=True, net=False, steps=True):
    """(second, id, speed, volume); z: she leaves"""
    L = LAND[part - 1]; ev = [(z, 'WeigherLeave', 1, .6 if eye else 1), (z + .42, 'WeigherShadow' if part == 1 else 'WeigherShadowShort', 1, 1), (z + L - .17, 'WeigherFall', 1, 1), (z + L, 'WeigherLand', 1, .7 if net else 1)]
    return ev + [(z, 'WeigherEye', 1, 1)] * eye + [(z, 'NetTremble', 1.29 / L, 1), (z + L, 'NetStruck', 1, 1)] * net + [(z + x, 'FootstepWood', 1, 1) for x in (.1, .28, .46, .64)] * (steps and not net)
def lay(ev, sec, s0=None, k=0):
    """everything, and each sound by itself; s0: where in the music"""
    N_ = int(sec * SR); y = np.zeros((N_, 2)); one = []
    for a, q, s, v in ev:
        x = read(G[q][k % len(G[q])]) * bank.volume(q) * v; f = Fraction(1 / s).limit_denominator(60); x = resample_poly(x, f.numerator, f.denominator, axis=0) if s != 1 else x; i = int(a * SR); x = x[:N_ - i]; z = np.zeros((N_, 2)); z[i:i + len(x)] = x; y += z; one.append((a, q, z))
    if s0 is not None: y += M[int(s0 * SR):][:N_] + AIR[4 * SR:][:N_]
    return y, one
def share(y, z, a, b, small=False):
    i, j = int(a * SR), int(b * SR); x, r = z[i:j], (y - z)[i:j]; x, r = (phone2(x), phone2(r)) if small else (x, r); s = 10 * np.log10(B(x) / B(r)); return 100 * ((s >= 3).sum(0) >= 3).mean(), np.sort(s, 0)[-3].max()
if __name__ == '__main__':
    P = np.arange(0, 70, 2.1)
    for small in (0, 1):
        for what, q, a, b, net in (('the clang, .30-.55', 'WeigherEye', .30, .55, 0), ('the lid, 0-.25', 'WeigherEye', 0, .25, 0), ('the shadow beside the eye', 'Shadow', .42, 0, 0), ('NetTremble', 'NetTremble', 0, 0, 1), ('the shadow beside the net', 'Shadow', .42, 0, 1), ('NetStruck, .25 s', 'NetStruck', -1, 0, 1)):
            for p in (1, 2, 3):
                r = []
                for k, s0 in enumerate(P):
                    y, one = lay(fall(p, eye=not net, net=bool(net)), 2.2, s0, k); z = next(z for _, n_, z in one if q in n_); L = LAND[p - 1]; r.append(share(y, z, L if a < 0 else a, L + .25 if a < 0 else b or L - .17, small))
                h = [x[0] for x in r]; o = [x[1] for x in r]; print('phone' if small else 'full ', f'part {p} {what:28} heard {np.mean(h):3.0f} % (worst {min(h):3.0f}), over everything else {np.median(o):3.0f} dB (worst {min(o):.0f})')
    if 'write' in sys.argv:
        import json; t = preview.Tape('weigher_eye'); sig = lambda q, s=1.7: read(G[q][0])[:int(s * SR)]
        two, eye = sig('WeigherCountTwo'), sig('WeigherEye'); t.add(two, 'the question: two irons', .1); t.add(eye, 'the answer: a lid opens, the same iron lower at .30', .6)
        y, _ = lay([(.2, 'WeigherCountTwo', 1, 1), (3.3, 'WeigherSquat', 1, 1)] + [(a + 3.9, *r) for a, *r in fall(2)], 7.2, 12.); t.add(y * .6, 'in her music, part 2: two irons at .2, she squats 3.3, leaves and the eye opens 3.9, its iron 4.2, she lands 5.0', .6)
        y, _ = lay([(a + .3, *r) for a, *r in fall(2, eye=False)], 2.9, 12.); t.add(y * .6, 'for comparison: a plain fall, no eye', .6)
        t.add(sig('NetTremble'), 'the net begins to tremble, part 1', .3); t.add(sig('NetStruck'), 'the pan hits the net', .4)
        for p in (1, 3): y, _ = lay([(a + .3, *r) for a, *r in fall(p, eye=False, net=True)], 3.3, 20.); t.add(y * .6, f'he is in the net, part {p}: she leaves, it trembles, she lands and it throws him', .5)
        t.write(); f = preview.OUT + '/index.json'; ix = json.load(open(f)); ix['files'].update(preview.index); json.dump(ix, open(f, 'w'), indent=1, ensure_ascii=False)

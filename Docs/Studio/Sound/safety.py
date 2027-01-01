"""What a compressor on the master would do to the two mock scenes, and what covers the sweep's warning. python3 safety.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scene
W = dict(ev=scene.fight(), music=scene.HERE + '/Music/BossWeigher.mp3', air='AirTown', sec=34)
def squash(y, th, ratio, att, rel, pre):
    y = y * 10 ** (pre / 20); want = np.minimum(0, (th - 20 * np.log10(np.abs(y).max(1) + 1e-9)) * (1 - 1 / ratio)); g = np.empty(len(y)); s = 0.; A, B = np.exp(-1 / (att * 44.1)), np.exp(-1 / (rel * 44.1))
    for i, w in enumerate(want): c = A if w < s else B; s = c * s + (1 - c) * w; g[i] = s
    return y * 10 ** (g / 20)[:, None], g
if __name__ == '__main__':
    for nm, kw in (('walk', dict(duck=5)), ('Weigher', dict(duck=5, **W))):
        y, p = scene.build(**kw)
        for lab, a in (('as it is', (0, 1, 10, 100, 0)), ('-4 dB', (0, 1, 10, 100, -4)), ('-3 dB, compressor -10 dB 4:1 10/100 ms', (-10, 4, 10, 100, -3))): z, g = squash(y, *a); q = np.abs(z).max(1); print(f'{nm:8} {lab:42} peak {q.max():.2f}, over full scale {1000 * (q > 1).mean():.2f}/1000, pulls over 3 dB {100 * (g < -3).mean():.1f} % of the time, at most {-g.min():.1f} dB')
    for lab, drop, mus in (('everything', (), 1), ('without music', (), 0), ('without his blows', ('Hit', 'Attack'), 1), ('without her own other sounds', ('WeigherHurt', 'WeigherStuck', 'WeigherFree', 'PanRise', 'WeigherLand'), 1)):
        kw = dict(W); kw['ev'] = [e for e in W['ev'] if not e[0].startswith(drop)] if drop else W['ev']; kw['music'] = W['music'] if mus else None; y, p = scene.build(**kw); print(f'sweep warning at 9.6 s, {lab}:', [round(h[2]) for h in scene.heard(y, p) if h[1] == 9.6])

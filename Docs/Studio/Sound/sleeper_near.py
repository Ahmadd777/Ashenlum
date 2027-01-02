"""The bird before it is woken: is it heard, how far, over what? python3 sleeper_near.py [write] -> sleeper_near.mp3"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3, preview; from double import phone; from longlook import load
G = groups([mock3.scene.NEW]); B = read(G['SleeperBreath'][0]); C = 4.4; X0 = 147.; RUN = 13.8
DB = ((0, -4), (6, -8), (14, -14), (17, -26), (20, -64)); gain = lambda d: 10 ** (np.interp(np.abs(d), *zip(*DB)) / 20) * (np.abs(d) < 20)
def hear(x, d):      # his ears at x - d; stereo like AudioSource.panStereo
    p = np.clip(np.broadcast_to(d, len(x)) / 10, -.7, .7); g = gain(d); return x * np.stack([np.minimum(1, 1 - p), np.minimum(1, 1 + p)], 1) * np.broadcast_to(g, len(x))[:, None]
def bands(x, lo=150, hi=5000):
    """power in .1 s, 24 bands"""
    ed = np.geomspace(lo, hi, 25); f, t, z = stft(x.mean(1), SR, nperseg=4410, noverlap=0); P = np.abs(z) ** 2; return np.stack([P[(f >= a * .98) & (f <= b * 1.02)].mean(0) for a, b in zip(ed, ed[1:])]) + 1e-13
def out_over(d, rest, lo=150):
    """best three bands of 24 over everything else, the loudest half second of the breath out; the middle and the worst of many places in the music"""
    r = []; a = bands(hear(B[:int(1.7 * SR)], np.full(int(1.7 * SR), float(d))), lo); j = np.argsort(a.sum(0))[-5:]
    for s in range(0, len(rest) - 2 * SR, 3 * SR): b = bands(rest[s:s + int(1.7 * SR)], lo); r.append(np.sort(10 * np.log10(a[:, j].mean(1) / b[:, j].mean(1)))[-3])
    return np.median(r), min(r)
hp = butter(2, 320, 'high', fs=SR, output='sos'); LI = sosfilt(hp, B, axis=0)          # what AudioHighPassFilter (320 Hz) makes of it
if __name__ == '__main__':
    m = B.mean(1); i = lambda s: int(s * SR); print('loop', len(B) / SR, 's, peak', round(np.abs(B).max(), 2)); 
    for a, b, w in ((0, 1.7, 'out'), (1.75, 2.5, 'still'), (2.5, 4.1, 'in'), (4.15, 4.4, 'held')): print(f'  {w:6}', ' '.join(f'{10 * np.log10((m[i(c * C + a):i(c * C + b)] ** 2).mean()):.0f}' for c in range(6)), 'dB in six breaths')
    e = np.abs(B).max(1); print('  first 2 %% of the peak after %.0f ms, half of it after %.0f ms; over the seam the step is %.4f' % (np.argmax(e > .02 * e[:i(1.7)].max()) / SR * 1000, np.argmax(env(m[:i(1.7)], 20) > .5 * env(m[:i(1.7)], 20).max()) / SR * 1000, np.abs(B[0] - B[-1]).max()))
    al = load(mock3.M + 'Ashfall.mp3')[:80 * SR] * .62; ai = load(mock3.M + 'AirAshfall.mp3'); ai = np.concatenate([ai, ai])[:len(al)]; ch = read(G['BurstCharge'][0]) * bank.volume('BurstCharge'); held = ai + al; hold = held.copy()
    for s in range(0, len(hold) - len(ch), 3 * SR): hold[s:s + len(ch)] += ch
    print('breath out over the rest, dB (middle / worst place in the music)\n  units  loud | wind alone | wind and music | he holds to heal | phone, over 300 Hz, wind and music')
    for d in (14, 10, 6, 2): h = hear(B[:i(1.7)], np.full(i(1.7), float(d))); print(f'  {d:5}{loud(h.mean(1)):6.1f} |' + ' |'.join(f'{a:5.0f} /{b:4.0f}' for a, b in (out_over(d, ai), out_over(d, held), out_over(d, hold), out_over(d, held, 300))))
    st = read(G['SleeperTwitch'][0]) * bank.volume('SleeperTwitch'); print('stir: over wind and music %.0f dB, seconds %.2f' % (np.median([mock3.over(st, held[s * SR:][:len(st)]) for s in range(0, 70, 5)]), len(st) / SR))
    # what a wind does not do: it comes and goes in time
    for w, x in (('breath', B.mean(1)), ('wind', ai[:len(B)].mean(1))): q = 20 * np.log10(env(bp(x, 200, 1500), 100)[::441] + 1e-5); print(f'  {w}: 200-1500 Hz swings {np.percentile(q, 95) - np.percentile(q, 10):.0f} dB')
    # shut roots: four blows, .43 s apart; she stirs in the frame of the first
    nm = lambda q, k=0: read(G[q][k % len(G[q])]) * bank.volume(q); L = 2 * SR
    def stroke(y, at, j): [y.__setitem__(slice(a, a + len(x)), y[a:a + len(x)] + x) for q in ('Attack', 'ColdRoots') for a, x in ((i(at), nm(q, j)[:len(y) - i(at)]),)]
    for lo, w_ in ((150, 'all'), (300, 'phone')):
        V = []
        for k in range(3): a_ = np.zeros((L, 2)); x = nm('SleeperStir', k)[:L]; a_[:len(x)] = x; r_ = held[i(7 * k + 9):][:L].copy(); [stroke(r_, .43 * j, j + k) for j in range(4)]; V.append(np.sort(10 * np.log10(bands(a_, lo) / bands(r_, lo)), 0)[-3])
        print(f'stir over his blows, wind and music, {w_}, every .1 s from 0 to 1.1:', ' '.join(f'{v:.0f}' for v in np.mean(V, 0)[0:11]))
    for d in (6, 2): print(f'listening at {d}: loud {loud(hear(LI[:i(1.7)], np.full(i(1.7), float(d))).mean(1)) + 4:.1f}, sleeping {loud(hear(B[:i(1.7)], np.full(i(1.7), float(d))).mean(1)):.1f}')
    leg = [(0., 118.), (4.1, 174.6), (5.1, 174.6), (5.1 + 42.6 / RUN, 132.)]; w0 = leg[-1][0] + .3; leg += [(w0, 132.), (w0 + 19.5 / 5, 151.5)]; stand = leg[-1][0]; hit = stand + .5; stir = hit; listen = stir + .8; wake = listen + 6.; end = wake + 7.
    N_ = i(end); u = np.arange(N_) / SR; d = X0 - np.interp(u, *zip(*leg)); y = mock3.bed(end, 'AirAshfall', (wake, wake + 2.2)); br = np.zeros_like(y); br2 = np.zeros_like(y); rng = np.random.default_rng(5); log = []; on = None; armed = True; h = SR // 60
    for k in range(0, i(stir), h):
        a = abs(d[k]); s_ = np.arange(k, min(k + h, N_))
        if on is None and a < 14: on = k; off = int(rng.integers(6)) * i(C); log.append((k / SR, 'the breath begins, going out'))
        elif on is not None and a > 20: on = None
        if on is not None: br[s_] = B[(s_ - on + off) % len(B)]
        if a < 5 and armed: armed = False; x = nm('SleeperTwitch', len(log)); y[k:k + len(x)] += x; log.append((k / SR, 'she twitches'))
        armed |= a > 14
    f = i(.08); p = i(stir); q_ = np.arange(p, p + f); br[p - h:p + f] = B[(np.arange(p - h, p + f) - on + off) % len(B)]; br[p:p + f] *= np.linspace(1, 0, f)[:, None]; br = hear(br, d)
    a, b = i(listen), i(wake); z = np.arange(a, b + f); br2[a:b + f] = LI[(z - a + i(2 * C)) % len(B)]; br2[b:b + f] *= np.linspace(1, 0, f)[:, None]; br += hear(br2, d) * 10 ** (4 / 20)
    print('biggest step round the wake %.4f, in the breath before %.4f' % (np.abs(np.diff(br[b - f:b + 2 * f], axis=0)).max(), np.abs(np.diff(br[b - 4 * SR:b - f], axis=0)).max()))
    acc = np.cumsum(np.abs(np.diff(np.interp(u, *zip(*leg)), prepend=118.))); y += mock3.play([('Footstep', k / SR, 1) for k in np.nonzero(np.diff(np.floor(acc / 2.48)) > 0)[0]] + [('BirdGive', wake, 1), ('BirdFeathers', wake + .6, 1), ('FlameCatch', wake + 2.2, 1), ('BirdSparks', wake + 3., 1)], end)
    [stroke(y, hit + .43 * j, j) for j in range(4)]; x = nm('SleeperStir'); y[p:p + len(x)] += x; y += br
    log += [(stand, 'he stands at the roots'), (hit, 'four blows on the shut roots'), (stir, 'she stirs'), (listen, 'she listens, lighter and nearer'), (wake, 'he wakes her, the breath stops')]; print([(round(a, 2), b) for a, b in log], 'peak', round(np.abs(y).max(), 2))
    best = np.sort(10 * np.log10(bands(br) / bands(y - br)), 0)[-3]; print('running past: over the rest, every .2 s:', ' '.join(f'{v:.0f}' for v in best[int(log[0][0] * 10):][:21:2]))
    if 'write' in sys.argv:
        t = preview.Tape('sleeper_near'); t.add(y * 10 ** (5 / 20), 'everything 5 dB up. He runs past her at full speed, comes back running, then walks up: ' + '; '.join(f'{a:.1f} {b}' for a, b in log), .6)
        for w_, xs in (('two breaths asleep', [B[:i(8.8)]]), ('the same two, listening', [LI[:i(8.8)] * 10 ** (4 / 20)]), ('she twitches', [nm('SleeperTwitch', j) for j in (0, 1)]), ('she stirs', [nm('SleeperStir', j) for j in range(3)]), ('shut roots', [nm('ColdRoots', j) for j in range(4)])): t.add(np.concatenate(xs) * 1.6, 'alone, louder: ' + w_, .3)
        t.write(); f = preview.OUT + '/index.json'; ix = json.load(open(f)); ix['files'].update(preview.index); json.dump(ix, open(f, 'w'), indent=1, ensure_ascii=False)

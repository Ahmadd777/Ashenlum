"""Sound on weigher_eye.mp4. python3 weigher_see.py eye ; python3 weigher_eye_film.py [only] -> weigher_eye_sound.mp4. Four pieces of one fight: at a cut the sounds of the piece before fade in .06 s, her music runs over it."""
import sys, os, json, math, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3, safety; from tiers import ROWS; from longlook import load; from timing import WIND; from weigher_fight import B, HANDS, heard; from fractions import Fraction; from scipy.signal import resample_poly; from scipy.ndimage import minimum_filter1d as mn, uniform_filter1d as un
A = '/mnt/project-files/studio/animation/'; G = groups([mock3.scene.NEW]); E = json.load(open(mock3.scene.HERE + '/../Animation/foes/weigher_eye_events.json'))['events']; S = json.load(open('/tmp/weigher_eye_see.json')); FR, CUT = S['frames'], S['cuts'] + [len(S['frames']) / 60]; SEC = CUT[-1]; N_ = int(SEC * SR)
T = lambda *w: [e['t'] for e in E if e['what'] in w]; at = lambda t_: FR[min(len(FR) - 1, int(round(t_ * 60)))]; part = lambda t_: at(t_)[4]; hot = lambda t_: dict(whole=0, warm=1, hot=2)[at(t_)[1]]; piece = lambda t_: max(c for c in CUT[:-1] if c <= t_ + .01); end = lambda t_: min(c for c in CUT if c > t_ + .01)
def events():
    """(second, id, volume, speed, seconds left out at the front)"""
    ev, warn = [], []; add = lambda t_, q, v=1., s=1., skip=0.: ev.append((t_, q, v, s, skip)); L3 = (.5, .45, .41)
    def w(t_, q, wind, s=1., skip=0.): add(t_, q, 1., s, skip); warn.append((t_, wind))
    for what, q in (('squat_near', 'WeigherSquat'), ('squat_far', 'WeigherSquatFar')): [w(t_, q, L3[part(t_) - 1], round(.5 / L3[part(t_) - 1], 2)) for t_ in T(what)]
    eye = T('eye opens'); [w(t_, 'WeigherEye', .55) for t_ in eye]
    for t_ in T('leave'): add(t_, 'WeigherLeave', .6 if t_ in eye else 1.)
    for t_ in T('fall'):
        q, d = ('WeigherShadow', .70) if part(t_) == 1 else ('WeigherShadowShort', .52); a = t_ - d; c = piece(t_); a_ = max(a, c); w(a_, q, t_ - a_, 1., a_ - a); add(t_, 'WeigherFall')
    for what, q in (('land', 'WeigherLand'), ('pan rise: he is thrown', 'PanRise'), ('outwitted', 'WeigherOutwitted'), ('count2, tap 1', 'WeigherCountTwo'), ('free', 'WeigherFree'), ('hero hurt', 'HitTaken'), ('part 3', 'WeigherPart'), ('hero jump', 'Jump')): [add(t_, q) for t_ in T(what)]
    for t_ in T('stuck'):
        d = min([x for x in T('free', 'count2, tap 1') if x > t_] + [end(t_)]) - t_; cut = t_ + d == end(t_)
        if d > 1.6 or cut: add(t_, 'WeigherStuckLong'); add(t_ + 1.225, 'WeigherStuckLong') if d > 2.3 else None
        elif d > .5: add(t_, 'WeigherStuck')
    for t_ in T('step'): add(t_ + .24, 'WeigherStep') if not any(0 < x - t_ < .24 for x, _ in warn) else None
    last = -9; quiet = T('count2, tap 1')
    for e in E:
        t_, h = e['t'], e['what']
        if h.startswith('hero land'): add(t_, 'Land')
        if h.startswith('hero hit '):
            j = hot(t_); [add(t_, q) for q in ('Attack',) + ('FireTongue',) * (j == 2) + ROWS['double' if '4.5' in h else 'normal'][j]]
            if t_ - last >= .6 and not any(-.25 <= t_ - x < .3 for x in quiet) and not any(a - .02 <= t_ < a + b for a, b in warn) and not any(0 <= t_ - x < .3 for x in T('free')): add(t_ + 1 / 60, 'WeigherHurt'); last = t_
    way = 0.
    for k in range(1, len(FR)):
        d = abs(FR[k][0] - FR[k - 1][0]); way = way + d if FR[k][3] and d < .5 else way
        if way >= 2.48: way = 0.; add(k / 60, 'FootstepWood')
    return sorted(ev), sorted(warn), quiet
def mix():
    ev, warn, sign = events(); fl, mine = np.zeros((N_, 2)), np.zeros((N_, 2)); last, log = {}, []; out = T('outwitted')
    for t_, q, v, s, skip in ev:
        t_ = round(t_ * 60) / 60; k = last[q] = (last.get(q, -1) + 1) % len(G[q]); x = read(G[q][k])[int(skip * SR):] * v * bank.volume(q)
        if s != 1: f = Fraction(1 / s).limit_denominator(60); x = resample_poly(x, f.numerator, f.denominator, axis=0)
        i = int(round(t_ * SR)); x = x[:N_ - i]; u = np.arange(len(x)) / SR; x = x * np.interp(t_ + u, (end(t_), end(t_) + .06), (1, 0))[:, None]
        for b in out: x = x * np.interp(u, (b - t_, b - t_ + .06), (1, 0))[:, None] if 0 <= b - t_ < .2 and q in ('WeigherLand', 'PanRise') else x
        own = q.startswith(HANDS); (mine if own else fl)[i:i + len(x)] += x; log.append((t_, q, x, own, s))
    u = np.arange(N_) / SR; g = np.zeros(N_)
    for a, b in warn + [(a, .30) for a in sign]: g = np.maximum(g, np.interp(u, (a, a + .02, a + b, a + b + .15), (0, 1, 1, 0)))
    gain = 10 ** (-8 * g / 20)[:, None]; m = load(mock3.M + 'BossWeigher.mp3')[12 * SR:][:N_] * .62 * 10 ** (sum(np.interp(u, (b - .02, b + .03, b + .40, b + .9), (0, -12, -12, 0)) for b in out) / 20)[:, None]
    return fl + mine * gain + m + load(mock3.M + 'AirTown.mp3')[4 * SR:][:N_], log, gain
if __name__ == '__main__':
    y, log, gain = mix(); H = heard(np.pad(y, ((0, SR), (0, 0))), [l for l in log if not ('Shadow' in l[1] and any(abs(l[0] - c) < .03 for c in CUT))], gain)
    for q in dict.fromkeys(h[1] for h in H): r = [h for h in H if h[1] == q]; print(f'{q:19} x{len(r)} heard {np.mean([h[2] for h in r]):3.0f} % (worst {min(h[2] for h in r):3.0f} at {min(r, key=lambda h: h[2])[0]:.2f}), over everything else {np.median([h[3] for h in r]):3.0f} dB')
    for t_, q, x, own, s in log:
        if q == 'WeigherEye': i = int((t_ + .3) * SR); k = int(.25 * SR); a = x[int(.3 * SR):][:k]; d = 10 * np.log10(B(a) / B(y[i:i + k] - a)); print(f'   the eye\'s clang at {t_ + .3:.2f}: {100 * ((d >= 3).sum(0) >= 3).mean():.0f} %, {np.sort(d, 0)[-3].max():.0f} dB over everything else')
    p0 = np.abs(y).max(); z, g = safety.squash(y, -10, 4, 10, 100, -3); lim = un(mn(np.minimum(1, .9 / np.maximum(np.abs(z).max(1), 1e-6)), 441), 221); z = z * lim[:, None]; k = int(.05 * SR); z[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.25 * SR); z[-k:] *= np.linspace(1, 0, k)[:, None]; print(f'{len(log)} sounds, peak {p0:.2f} before the mixer, {np.abs(z).max():.2f} after (limiter {20 * np.log10(lim.min()):.1f} dB at most)'); np.save('/tmp/we.npy', z.astype(np.float32))
    if 'only' in sys.argv: sys.exit()
    w = '/tmp/we.wav'; o = A + 'weigher_eye_sound.mp4'; wavfile.write(w, SR, (z * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', A + 'weigher_eye.mp4', '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o], check=True); time.sleep(10)
    d = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', o, '-map', '0:a', '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float); md, mz = d.mean(1), z.mean(1); print(f'{os.path.getsize(o) / 1e6:.1f} MB, {len(d) / SR:.2f} s, peak in the finished file {np.abs(d).max():.2f}; whole mix off by', [int(fftconvolve(md[a - 2000:a + 46100], mz[a:a + 44100][::-1], 'valid').argmax() - 2000) for a in (2 * SR, 12 * SR, 21 * SR)], 'samples')
    hp = butter(4, 300, 'high', fs=SR, output='sos'); md = sosfilt(hp, md); miss = []
    for t_, q, x, own, s in log:
        c0 = int(.3 * SR) if q == 'WeigherEye' else 0; x = sosfilt(hp, x.mean(1))[c0:c0 + int(.25 * SR)]; i = int(round(t_ * SR)) + c0; a = max(0, i - 2205); c = md[a:i + 2205 + len(x)]; cc = fftconvolve(c, x[::-1], 'valid'); e = np.sqrt(np.maximum(fftconvolve(c ** 2, np.ones(len(x)), 'valid'), 1e-9)); off = (a + (cc / e).argmax() - i) / SR; miss += [f'{t_:.2f} {q} {1000 * off:+.0f} ms'] if abs(off) > 1 / 60 else []
        if q in ('WeigherCountTwo', 'WeigherEye', 'WeigherOutwitted'): print(f'   {t_ + c0 / SR:6.3f} {q} {1000 * off:+.1f} ms')
    print(f'within one frame: {len(log) - len(miss)} of {len(log)}; not:', '; '.join(miss))

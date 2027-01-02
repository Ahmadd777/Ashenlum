"""The Weigher's whole fight on the animators' film. python3 weigher_fight.py [only]  -> weigher_fight_sound.mp4, tables; "only": tables, no film.
Times: Animation/foes/weigher_events.json and weigher_see.py (run first). 0-6 s is the old fight: old sounds that are in the copy of the game, old volumes. From 6.0 ours, through the mixer as HANDOFF.md asks."""
import sys, os, json, math, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3, safety; from tiers import ROWS; from longlook import load; from timing import WIND; from fractions import Fraction; from scipy.signal import resample_poly
A = '/mnt/project-files/studio/animation/'; ANI = mock3.scene.HERE + '/../Animation/'; SEC = 4916 / 60; N_ = int(SEC * SR)
E = json.load(open(ANI + 'foes/weigher_events.json'))['events']; SEE = json.load(open('/tmp/weigher_see.json')); FR = SEE['frames']; T = lambda *w: [e['t'] for e in E if e['what'] in w and e['t'] >= 6]
NEW = groups([mock3.scene.NEW]); OLD = groups([mock3.scene.OLD, mock3.scene.old_extra()]); HANDS = ('Hit', 'Attack', 'Swing', 'Fire', 'Kill', 'Dash', 'Jump', 'Land', 'DoubleJump', 'Footstep'); SIGN = ('WeigherCount', 'WeigherCountTwo')
P2, P3 = T('part 2')[0], T('part 3')[0]; part = lambda t_: 1 if t_ < P2 else 2 if t_ < P3 else 3; HOT = next(k for k, f in enumerate(FR) if f[2] == 'hot') / 60; MUTE = T('iron thrown')[0]; tier = lambda t_: {'whole': 0, 'warm': 1, 'hot': 2}[FR[min(len(FR) - 1, int(round(t_ * 60)))][2]]
def events():
    """(second, id, volume, speed)"""
    ev = []; add = lambda t_, q, v=1., s=1.: ev.append((t_, q, v, s)); old = [(t_, w) for t_, w, _ in SEE['old']]
    for t_, w in old:
        for q in {'hero jump': ('Jump',), 'hero swing': ('Attack',), 'hero hit 2': ('HitDealt',), 'hero hit 3': ('HitDealt',), 'squat': ('BruteTell',), 'hero land on right pan': ('Land',)}.get(w, ()): add(t_, 'old:' + q)
    add(6., 'VoiceWeigher'); [add(7.5 + a, 'VoiceWeigher') for a in (0, .2, .4, .62)]; add(7.5, 'WeigherTurn'); add(7.867, 'PanRise', .6); [add(T('Now weigh me.')[0] + a, 'VoiceWeigher') for a in (0, .24, .5)]
    warn = []
    def w(t_, q, wind): add(t_, q, 1., round(max(1., WIND[q] / wind), 2)); warn.append((t_, wind))
    long_ = (.5, .45, .41)
    for t_ in T('squat_far', 'squat_far_turn'): w(t_, 'WeigherSquatFar', long_[part(t_) - 1])
    for t_ in T('squat_near'): w(t_, 'WeigherSquat', long_[part(t_) - 1])
    for t_ in T('squat_short_near'): w(t_, 'WeigherSquatShort', .25)
    for t_ in T('draw'): w(t_, 'WeigherDraw', long_[part(t_) - 1])
    for t_ in T('draw_short'): w(t_, 'WeigherDrawShort', .25)
    for t_ in T('peck_tell'): w(t_, 'WeigherPeckTell', .38)
    for t_ in T('hop_tell'): w(t_, 'WeigherHopTell', .40)
    for t_ in T('fall'): u_ = t_ - max(x for x in T('leave') if x < t_) - .42; w(t_ - u_, 'WeigherShadow' if u_ > .6 else 'WeigherShadowShort', u_); add(t_, 'WeigherFall')
    near = lambda t_, ts, a, b: any(a <= t_ - x < b for x in ts)
    for what, q in (('leave', 'WeigherLeave'), ('land', 'WeigherLand'), ('sweep', 'WeigherSweep'), ('peck', 'WeigherPeck'), ('outwitted', 'WeigherOutwitted'), ('spent', 'WeigherSpent'), ('light', 'WeigherEnd'), ('hop_land', 'WeigherHopLand')): [add(t_, q) for t_ in T(what)]
    for t_ in T('free'): add(t_, 'WeigherFree') if not any(0 < a - t_ < .3 for a, _ in warn) else None     # free_short: the next warning is .12 s away
    for t_ in T('spent'): add(t_ + .70, 'WeigherGather')
    for t_ in T('hop'): add(t_, 'WeigherLeave', .6)
    for t_ in T('pan rise: he is thrown'): add(t_, 'PanRise')
    for t_ in T('count1, tap 1'): add(t_, 'WeigherCount')
    for t_ in T('count2, tap 1'): add(t_, 'WeigherCountTwo')
    ends = T('free', 'count1, tap 1', 'count2, tap 1', 'dead')
    for t_ in T('stuck'):
        d = min(x for x in ends + [99] if x > t_) - t_
        if d > 1.6: add(t_, 'WeigherStuckLong'); add(t_ + 1.225, 'WeigherStuckLong') if d > 2.4 else None
        elif d > .5: add(t_, 'WeigherStuck')
    w0 = [a for a, _ in warn]
    for t_ in T('turn')[1:]: add(t_, 'WeigherTurnQuick') if not near(t_, w0, -.02, .02) else None
    busy = w0 + T('turn')
    for t_ in T('step'): add(t_ + .24, 'WeigherStep') if not any(0 < x - t_ < .24 for x in busy) else None
    for t_ in T('part 2', 'part 3'): add(t_, 'WeigherPart')
    add(52.0, 'PanCreak', .8); last = -9; sign = T('count1, tap 1', 'count2, tap 1')
    for e in E:
        t_, h = e['t'], e['what']
        if t_ < 6: continue
        if h.startswith('hero hit '):
            j = tier(t_); row = ROWS['normal' if h.endswith(' 3') else 'double'][j]; [add(t_, q) for q in ('Attack',) + ('FireTongue',) * (j == 2) + row]
            if t_ - last >= .6 and t_ < T('dead')[0] - .1 and not near(t_, sign, -.25, .3) and not any(a - .02 <= t_ < a + b for a, b in warn) and not near(t_, T('free'), 0, .3): add(t_ + 1 / 60, 'WeigherHurt'); last = t_
        elif h == 'hero swing': add(t_, 'Attack') if not any(x['what'].startswith('hero hit') and abs(x['t'] - t_) < .02 for x in E) else None
        elif h == 'hero jump': add(t_, 'Jump')
        elif h.startswith('hero land'): add(t_, 'Land')
        elif h == 'hero hurt': add(t_, 'HitTaken')
    way = 0
    for k in range(361, len(FR)):
        d = abs(FR[k][0] - FR[k - 1][0]); way = way + d if FR[k][4] and d < .5 else way
        if way >= 2.48: way = 0; add(k / 60, 'FootstepWood')
    add(T('dead')[0], 'WeigherPart', .7)     # the last blow: the strand goes
    thrown, land = T('iron thrown'), T('iron lands')
    for i, (a, b) in enumerate(zip(thrown, land)): add(a, 'IronOff', 1, 1 + .04 * i); add(b, 'IronLand', 1 - .06 * i, 1 + .03 * i)
    return sorted(ev), sorted(warn), sign
def mix(duck=8., music=True, hands=True):
    ev, warn, sign = events(); fl = np.zeros((N_, 2)); mine = np.zeros((N_, 2)); last, log = {}, []
    for t_, q, v, s in ev:
        t_ = math.ceil(t_ * 60 - 1e-2) / 60; old = q.startswith('old:'); q = q[4:] if old else q; G = OLD if old else NEW; k = last[q] = (last.get(q, -1) + 1) % len(G[q]); x = read(G[q][k]) * v * bank.volume(q, old)
        if s != 1: f = Fraction(1 / s).limit_denominator(60); x = resample_poly(x, f.numerator, f.denominator, axis=0)
        i = int(round(t_ * SR)); x = x[:N_ - i]; dead = [b - t_ for b in T('outwitted') if 0 <= b - t_ < .2 and q in ('WeigherLand', 'PanRise')]; x = x * np.interp(np.arange(len(x)) / SR, (dead[0], dead[0] + .06), (1, 0))[:, None] if dead else x; own = q.startswith(HANDS) and not old and q != 'HitTaken'
        if own and not hands: continue
        (mine if own else fl)[i:i + len(x)] += x; log.append((t_, ('old ' if old else '') + q, x, own, s))
    u = np.arange(N_) / SR; g = np.zeros(N_)
    for a, b in warn + [(a, .30) for a in sign]: g = np.maximum(g, np.interp(u, (a, a + .02, a + b, a + b + .15), (0, 1, 1, 0)))
    gain = 10 ** (-duck * g / 20)[:, None]; air = load(mock3.M + 'AirTown.mp3'); air = np.concatenate([air[4 * SR:56 * SR], air[:30 * SR]])[:N_] ; bed = air * 1.
    if music: m = load(mock3.M + 'BossWeigher.mp3') * .62; i = 6 * SR; j = int(MUTE * SR); m = m[:j - i + int(.12 * SR)].copy(); k = int(.12 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]; m *= 10 ** (sum(np.interp(6 + np.arange(len(m)) / SR, (b - .02, b + .03, b + .40, b + .9), (0, -12, -12, 0)) for b in T('outwitted')) / 20)[:, None]; bed[i:i + len(m)] += m
    hot = HOT; f = load(mock3.M + 'FlameNear.mp3')[4 * SR:][:N_ - int(hot * SR)]; w = np.interp(np.arange(len(f)) / SR, (0, .3), (0, 1)) ** 2; bed[int(hot * SR):int(hot * SR) + len(f)] += f * w[:, None]
    return fl + mine * gain + bed, log, gain, warn, sign
ED = np.geomspace(150, 5000, 25)
def B(x): f, t_, z = stft(x.mean(1), SR, nperseg=2205, noverlap=0); P = np.abs(z) ** 2; return np.stack([P[(f >= l * .98) & (f <= h * 1.02)].mean(0) for l, h in zip(ED, ED[1:])]) + 1e-13
def heard(y, log, gain):
    """as scene.heard: 50 ms count as heard when 3 of 24 bands lie 3 dB over everything else. The signs: their first .25 s"""
    out = []
    for t_, q, x, own, s in log:
        if q not in WIND and q not in SIGN + ('WeigherOutwitted',): continue
        k = int((WIND[q] / s if q in WIND else .25) * SR); i = int(round(t_ * SR)); a = np.zeros((k, 2)); a[:min(k, len(x))] = x[:k]; s_ = 10 * np.log10(B(a) / B(y[i:i + k] - a)); out.append((t_, q, 100 * ((s_ >= 3).sum(0) >= 3).mean(), np.sort(s_, 0)[-3].max()))
    return out
if __name__ == '__main__':
    y, log, gain, warn, sign = mix(); H = heard(y, log, gain); y0, l0, g0, *_ = mix(0.); H0 = {(a, q): h for a, q, h, _ in heard(y0, l0, g0)}
    for q in dict.fromkeys(h[1] for h in H): r = [h for h in H if h[1] == q]; print(f'{q:19} x{len(r):2}  heard {np.mean([h[2] for h in r]):3.0f} % (worst {min(h[2] for h in r):3.0f} at {min(r, key=lambda h: h[2])[0]:.2f}; without the 8 dB {min(H0[h[0], q] for h in r):3.0f})   over everything else by {np.median([h[3] for h in r]):3.0f} dB (worst {min(h[3] for h in r):.0f})')
    p0 = np.abs(y).max(); z, g = safety.squash(y, -10, 4, 10, 100, -3); p1 = np.abs(z).max()
    from scipy.ndimage import minimum_filter1d as mn, uniform_filter1d as un
    lim = un(mn(np.minimum(1, .9 / np.maximum(np.abs(z).max(1), 1e-6)), 441), 221); z = z * lim[:, None]; k = int(.5 * SR); z[-k:] *= np.linspace(1, 0, k)[:, None]
    print(f'{len(log)} sounds; peak {p0:.2f} -> compressor {p1:.2f} -> limiter {np.abs(z).max():.2f} (held {20 * np.log10(lim.min()):.1f} dB at most, over 1 dB for {100 * (lim < .89).mean():.1f} % of the time); compressor over 3 dB {100 * (g < -3).mean():.1f} %, at most {-g.min():.1f}')
    np.save('/tmp/wf.npy', z.astype(np.float32))
    if 'only' in sys.argv: sys.exit()
    w = '/tmp/wf.wav'; o = A + 'weigher_fight_sound.mp4'; wavfile.write(w, SR, (z * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', A + 'weigher_fight.mp4', '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o], check=True); import time; time.sleep(10)
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', o, '-map', '0:a', '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True).stdout; d = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); print(f'{os.path.getsize(o) / 1e6:.1f} MB, sound {len(d) / SR:.2f} s, peak in the finished file {np.abs(d).max():.2f}')
    md = d.mean(1); mz = z.mean(1)[:len(md)]; lag = [(lambda c: c.argmax() - 2000)(fftconvolve(md[a - 2000:a + 46100], mz[a:a + 44100][::-1], 'valid')) for a in (8 * SR, 40 * SR, 70 * SR)]; print('whole mix against the finished file, samples off at 8, 40, 70 s:', lag)
    hp = butter(4, 300, 'high', fs=SR, output='sos'); md = sosfilt(hp, md); good = bad = 0; miss = []
    for t_, q, x, own, s in log:
        x = sosfilt(hp, x.mean(1))[:int(.25 * SR)]; i = int(round(t_ * SR)); a = max(0, i - 2205); c = md[a:i + 2205 + len(x)]; cc = fftconvolve(c, x[::-1], 'valid'); e = np.sqrt(np.maximum(fftconvolve(c ** 2, np.ones(len(x)), 'valid'), 1e-9)); off = (a + (cc / e).argmax()) / SR - t_; ok = abs(off) <= 1 / 60; good += ok; miss += [] if ok else [f'{t_:.2f} {q} {1000 * off:+.0f} ms']
        if q in SIGN + ('WeigherOutwitted', 'WeigherPart', 'IronOff', 'IronLand'): print(f'   {t_:6.3f} {q:17} found {1000 * off:+.1f} ms')
    print(f'found within one frame: {good} of {len(log)}; not found there (covered by a louder one in the same moment):', '; '.join(miss))

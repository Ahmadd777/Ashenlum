"""Sound on the animators' films. python3 film.py thaw|sleeper|kiwi|scavenger_stuck|tiers|sleeper_near   -> *_sound.mp4. The pictures lead: every event is a picture in their own clips, put on the first frame that shows it
(60 a second, timing as in people/preview_people.py and foes/preview_kiwi.py). Air and music as the game plays them (.62), effects through bank.py, no pitch variance."""
import sys, os, subprocess, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *; import bank, mock3
A = '/mnt/project-files/studio/animation/'; E = mock3.scene.HERE + '/Effects'; G = groups([E]); ANI = mock3.scene.HERE + '/../Animation/'
FEET = (0, 8)     # the walk pictures in which a foot comes down
fr = lambda t: math.ceil(t * 60 - 1e-6) / 60
def safe(y, nm):
    """Over full scale: what HANDOFF asks of the mixer, all 4 dB down, and the last peaks held at .9 (5 ms ahead)."""
    p = np.abs(y).max(); low = 0.
    if p > .98: from scipy.ndimage import minimum_filter1d as mn, uniform_filter1d as un; y = y * 10 ** (-4 / 20); g = un(mn(np.minimum(1, .9 / np.maximum(np.abs(y).max(1), 1e-6)), 1323), 441); y = y * g[:, None]; low = 20 * np.log10(g.min())
    print(nm, 'peak', round(p, 2), '->', round(np.abs(y).max(), 2), f'held {low:.1f} dB at most'); return y
def thaw():
    Z = 1.5; c = mock3.CL; ev = [(Z + .0, 'HearthCatch', 1)]; T = c['OldBird/thaw']; at = dict(zip(T['frames'][::-1], (np.cumsum([0] + T['time'][:-1]) / 1000)[::-1])); w = T['ms'] / 1000
    ev += [(Z + at['thaw_1'], 'FrostRun', 1), (Z + at['thaw_13'], 'GoalNote', 1)]
    for s, text, L in ((w, 'The King took our fire.', .066), (w + 2.5, 'Bring it back, or your daughter freezes.', .037)): ev += [(t_, q, 1) for q, t_, _ in mock3.talk('VoiceOld', text, Z + s, L)[0] if t_ < Z + s + 1.5]
    b0 = w + 4.14 + c['OldBird/to_warm']['ms'] / 1000; ev.append((Z + b0 + c['OldBird/warm_habit']['events'][0]['ms'] / 1000, 'HabitWarm', 1)); ev += [(x, 'HabitAsh', 1) for e in c['OldBird/habit']['events'] for x in [e['ms'] / 1000 - 9.5] if 0 <= x < Z - .35]
    return ev, 12.5, 'AirAshfall', (Z, Z + w)
def sleeper():
    W = {c['clip'].split('/')[1]: c for c in json.load(open(ANI + 'people/Clips_sleeper.json'))['clips']}['wake']; return [(1.5 + e['ms'] / 1000, e['sound'], 1) for e in W['events'] if e['sound']], 17.5, 'AirAshfall', (1.5, 3.7)
def kiwi():
    L = [('walk', .8), ('turn', .24), ('peck', 1.1), ('notice', .5), ('chase', .6), ('prepare', .75), ('attack', .66), ('skid', .99), ('turn', .24), ('walk', .5), ('hurt', .26), ('walk', .3), ('dead', 1.8)]; src = open(ANI + 'foes/preview_kiwi.py').read(); assert all(f"('{a}', {str(b).lstrip('0')}," in src for a, b in L)
    C = {c['clip'].split('/')[-1].lower(): c for c in json.load(open(ANI + 'foes/Clips_kiwi.json'))['items']}; one = dict(turn='KiwiTurn', notice='KiwiAlert', prepare='KiwiTell', attack='KiwiRun', skid='KiwiSkid', hurt='KiwiHurt', dead='KiwiDeath'); ev = []; T = 0.
    for q, d in L:
        if q in one: ev.append((T, one[q], 1))
        if q == 'attack': ev.append((T, 'KiwiAttack', 1))
        for a, f in zip(C[q]['at'], C[q]['frames']):
            if a / 100 < d - 1e-6 and ((q in ('walk', 'chase') and f in ('walk_0', 'walk_3')) or (q in ('peck', 'skid') and f == 'peck_0')): ev.append((T + a / 100, 'KiwiStep' if f[0] == 'w' else 'KiwiPeck', 1))
        T += d
    return ev, T, 'AirTown', None
def scavenger_stuck():
    """True-speed part only. Times from foes/preview_stuck.py: a three double blows, b he is hit, c nobody strikes."""
    sys.path.insert(0, ANI + 'foes'); sys.dont_write_bytecode = True; import preview_stuck as F; ev = []; O = 0.; C = F.C; one = dict(Notice='ScavengerAlert', Prepare='ScavengerTell', Bite='ScavengerAttack', Stuck='ScavengerStuck', LiftOff='ScavengerFree')
    for S in (F.A, F.B, F.D_):
        for i, (a, q, x, v, *_) in enumerate(S['foe']):
            end = S['foe'][i + 1][0] if i + 1 < len(S['foe']) else S['len']
            if q in one: ev.append((O + a, one[q], 1))
            if q == 'Stuck': ev += [(O + a + m / 1000, 'ScavengerTug', l) for m, l in ((240, .6), (500, 1), (1200, 1), (1290, 1)) if not any(0 <= a + m / 1000 - b < .2 for b in S['blows'])] + [(O + a + 1.15, 'ScavengerStep', 1)] * (not any(0 <= a + 1.15 - b < .2 for b in S['blows']))
            if q == 'Walk' and v: ev += [(O + a + n + C['Walk']['at'][k] / 100, 'ScavengerStep', 1) for n in range(3) for k in FEET if a + n + C['Walk']['at'][k] / 100 < end - .01]
            if q == 'Free': ev.append((O + a, 'HitTaken', 1))
        ev += [(O + b, q, 1) for b in S['blows'] for q in ('HitDouble', 'ScavengerHurt')]
        for i, (a, q, *_) in enumerate(S['he']):
            if q.startswith('strike'): ev.append((O + a, 'Attack', 1))
            if q == 'run_start': ev += [(O + a + .06 + .18 * n, 'Footstep', 1) for n in range(2) if a + .06 + .18 * n < S['he'][i + 1][0]]
        O += S['len']
    return ev, O, 'AirAshfall', None
def tiers():
    """Times from Animation/preview_tiers.py. First three heroes side by side at once: only air and music there. Then the one hero who falls through the tiers and heals: everything. Slow parts: nothing."""
    sys.dont_write_bytecode = True; from tiers import ROWS; sys.path.insert(0, os.path.abspath(ANI)); mine = sys.modules.pop('preview'); import preview_tiers as F; sys.modules['preview'] = mine      # two files of that name
    Z = int(max(s.real for s in F.lanes()) * 60) / 60; s = F.falling(); at = lambda a: Z + s.back_to(a); ev = []; order = ('whole', 'warm', 'hot')
    for a, c in s.foes[0]['clips']: ev += [(at(a), q, 1) for q in {'Notice': ('ScavengerAlert',), 'Prepare': ('ScavengerTell',), 'Bite': ('ScavengerAttack',), 'Free': ('HitTaken',)}.get(c, ())]
    for a, T, _, dmg, left in s.log: j = order.index(T); ev += [(at(a), q, 1) for q in ('Attack',) + ('SwingBurn',) * (j == 2) + ROWS['normal' if left else 'kill'][j] + (('ScavengerHurt',) if left else ('BurnAway',) * (j == 2))]; ev += [] if left else [(at(a) + .04, 'ScavengerDeath', 1)]; kill = at(a)
    for (_, a_), (t_, b_) in zip(s.tiers, s.tiers[1:]): ev.append((at(t_), 'FlameUp' if order.index(b_) > order.index(a_) else 'FlameDown', 1))
    hot, cool = [at(t_) for t_, T in s.tiers if T == 'hot'][0], [at(t_) for t_, T in s.tiers if T == 'warm'][-1]
    def more(y):                                # his fire, and the drums of an ordinary fight: until 4 s after the last foe, or until he burns no more
        u = np.arange(len(y)) / SR; end = min(kill + 4, cool); e = mock3.load(mock3.scene.HERE + '/../../../Assets/Resources/Music/Ember.mp3'); k = int(80 / 3 * SR); e = e[:k] + np.pad(e[k:2 * k], ((0, max(0, 2 * k - len(e))), (0, 0)))
        y += mock3.load(mock3.M + 'FlameNear.mp3')[4 * SR:][:len(y)] * (np.interp(u, (hot, hot + .6, cool, cool + .5), (0, 1, 1, 0)) ** 2)[:, None]; y += e[(np.arange(len(y)) + 8 * SR) % k] * (.62 * np.interp(u, (hot, hot + .8 * .68, end, end + 2.5 * .68), (0, .68, .68, 0)) ** 2)[:, None]; return y
    return ev, Z + int(s.real * 60) / 60, 'AirAshfall', None, more
BREATH = []
def sleeper_near():
    """Every frame is asked what clip she is in (Animation/people/preview_sleeper.py): part a 15 s, part b 7 s. The breath lies on the clock of `sleep` and `listen`."""
    sys.dont_write_bytecode = True; import sleeper_near as N; mine = sys.modules.pop('preview'); sys.path[:0] = [os.path.abspath(ANI), os.path.abspath(ANI + 'people')]; import preview_sleeper as F; sys.modules['preview'] = mine
    parts = [(F.A(), 0., 9.), (F.B_(), 15., 1.)]; W = {c['clip'].split('/')[1]: c for c in json.load(open(ANI + 'people/Clips_sleeper.json'))['clips']}; ev = []; runs = []; ds = []
    for P_, Z, kneel in parts:
        was = None; way = 0.; old = P_[0][2]
        for k, (_, _, x, c, ct, fx, kn) in enumerate(P_):
            t_ = Z + k / 60; ds.append((F.BX - x) / 16); new = was is None or c != was[0] or ct < was[1] - 1 and c not in ('sleep', 'listen')
            if new and c in ('sleep', 'listen'): runs.append([t_, c, ct, None])
            if new and was and was[0] in ('sleep', 'listen'): (runs[-2] if c in ('sleep', 'listen') else runs[-1])[3] = (t_, .45 if c == 'twitch' else .08)
            if new and c in ('twitch', 'stir', 'stir_again'): ev.append((t_, dict(twitch='SleeperTwitch', stir='SleeperStir', stir_again='SleeperTwitch')[c], 1))
            if new and c.startswith('wake'): ev += [(t_ + e['ms'] / 1000, e['sound'], 1) for e in W[c]['events'] if e['sound']]
            if any(z[1] == 'Hit' and z[0] < .5 / 60 for z in fx): ev += [(t_, 'Attack', 1), (t_, 'ColdRoots', 1)]
            way += abs(x - old) / 16; old = x
            if way >= 2.48: way -= 2.48; ev.append((t_, 'Footstep', 1))
            was = (c, ct)
        if runs[-1][3] is None: runs[-1][3] = (Z + len(P_) / 60, .08)
    def more(y):
        a, b = mock3.bed(15., 'AirAshfall', (9., 11.2)), mock3.bed(7.05, 'AirAshfall', (1., 3.2), 23.); k = int(.05 * SR); y = np.zeros((22 * SR, 2)); a[-k:] *= np.linspace(1, 0, k)[:, None]; b[:k] *= np.linspace(0, 1, k)[:, None]; y[:15 * SR] = a; y[15 * SR - k:] += b[:7 * SR + k]
        u = np.arange(len(y)) / SR; d = np.interp(u, np.arange(len(ds)) / 60, ds); go = np.nonzero(np.abs(d) < 14)[0][0] / SR
        for j, (t0, c, ct, (t1, fade)) in enumerate(runs):
            t0_ = max(t0, go); ct += t0_ - t0; i0, i1 = int(t0_ * SR), min(len(y), int((t1 + fade) * SR)); z = np.arange(i0, i1); w = (N.LI if c == 'listen' else N.B)[(z - i0 + int((ct + 4.4 * (j % 6)) * SR)) % len(N.B)]; g = np.clip((t1 + fade - z / SR) / fade, 0, 1) * np.minimum(1, (z - i0) / (.005 * SR)); w = N.hear(w, d[i0:i1]) * g[:, None] * (10 ** .2 if c == 'listen' else 1); y[i0:i1] += w; BREATH.append((t0_, f'{c} at {ct:.2f}', t1, w))
        return y
    return ev, 22., 'AirAshfall', None, more
if __name__ == '__main__':
    for nm in sys.argv[1:]:
        ev, sec, air, dip, *more = globals()[nm](); y = mock3.bed(sec, air, dip); y = more[0](y) if more else y; last = {}; log = []
        for t_, q, v in sorted(e for e in ev if e[0] < sec - .05):
            t_ = fr(t_); k = last[q] = (last.get(q, -1) + 1) % len(G[q]); x = read(G[q][k]) * v * bank.volume(q); i = int(round(t_ * SR)); m = min(len(x), len(y) - i); y[i:i + m] += x[:m]; log.append((t_, q, k))
        k = int(.4 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; full = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', A + nm + '.mp4'], capture_output=True, text=True).stdout); y = np.pad(y, ((0, max(0, int(full * SR) - len(y))), (0, 0))); y = safe(y, nm); w = f'/tmp/{nm}.wav'; wavfile.write(w, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16)); o = A + nm + '_sound.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', A + nm + '.mp4', '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o], check=True)
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', o, '-map', '0:a', '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True).stdout; z = np.frombuffer(r, np.float32).reshape(-1, 2).mean(1).astype(float)
        for t_, q, k in log:                     # where does it really lie in the finished file?
            x = read(G[q][k]).mean(1)[:int(.25 * SR)]; i = int(t_ * SR); a = max(0, i - 2205); s = z[a:i + 2205 + len(x)]; c = fftconvolve(s, x[::-1], 'valid'); e = np.sqrt(np.maximum(fftconvolve(s ** 2, np.ones(len(x)), 'valid'), 1e-9)); print(f'   {t_:6.3f} {q:13} found at {(a + (c / e).argmax()) / SR - t_:+.4f} s')
        for t0, c, t1, w in BREATH:
            i = int(t0 * SR); x = w.mean(1)[:int(1. * SR)]; a = max(0, i - 2205); s = z[a:i + 2205 + len(x)]; cc = fftconvolve(s, x[::-1], 'valid'); print(f'   {t0:6.3f} breath, {c}, until {t1:.3f}: found at {(a + cc.argmax()) / SR - t0:+.4f} s')

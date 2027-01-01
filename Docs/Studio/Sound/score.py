"""Places and music out of real strings, brass, skins and iron. python3 score.py [AirAshfall AirTown Ashfall BossWeigher]   writes Music/*.wav and .mp3
Like the game's own files: a file is its loop and four seconds of ringing; the next round starts under the ringing (MusicDirector)."""
from lib import *
import re, subprocess
TAIL = 4.; OUTM = os.path.join(HERE, 'Music'); TRACKS = {}
def track(level, loop):
    def add(f): TRACKS[f.__name__] = (f, level, loop); return f
    return add
# ── players ──
SEC = {  # where the notes lie, and which loudness layers there are, soft first
    'cello': ('/Strings/Cello Section/susvib/susvib_{}_v{}_1.wav', (1, 3)), 'cellospic': ('/Strings/Cello Section/spic/spic_{}_v{}_RR{}.wav', (1, 2)), 'cellotrem': ('/Strings/Cello Section/trem/trem_{}_v{}_1.wav', (1, 2)),
    'viola': ('/Strings/Viola Section/susvib/ViolaEns_susvib_{}_v{}_1.wav', (1, 2)), 'violatrem': ('/Strings/Viola Section/trem/*_{}_v{}_*.wav', (1, 2)), 'violin': ('/Strings/Violin Section/susVib/*_{}_v{}*.wav', (1, 2, 3)), 'violintrem': ('/Strings/Violin Section/Trem/*_{}_v{}*.wav', (1, 2, 3)),
    'bass': ('/Strings/Solo Contrabass/SusNV/BKCtbss_SusNV_{}_v{}_rr1.wav', (1, 3)), 'bassspic': ('/Strings/Solo Contrabass/Spic/*_{}_v{}_*.wav', (1, 2, 3)), 'basstrem': ('/Strings/Solo Contrabass/Trem/*_{}_v{}_*.wav', (1, 2)),
    'tuba': ('/Brass/Tuba/sus/Tuba3_sus_{}_v{}_rr1_Mid.wav', (1, 2, 3)), 'tubastac': ('/Brass/Tuba/stac/Tuba3_stac_{}_v{}_rr*_Sum.wav', (1, 2)), 'horn': ('/Brass/F Horn/sus/MOHorn_sus_{}_v{}_1.wav', (1, 2, 3)), 'tbn': ('/Brass/Tenor Trombone/sus/tenortbn_sus_{}_v{}_1.wav', (1, 2, 3)), 'tbnstac': ('/Brass/Tenor Trombone/stac/tenortbn_stac_{}_v{}_rr*.wav', (1, 2, 3, 4)),
    'bassoon': ('/Woodwinds/Bassoon/sus/PSBassoon_{}_v{}_1.wav', (1, 2))}
PC = dict(zip(('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'), range(12)))
_map = {}
def zone(inst):
    """midi -> layer -> files. The names are an octave under what sounds (measured)."""
    if inst not in _map:
        pat, layers = SEC[inst]; m = {}
        for f in glob.glob(VSCO + re.sub(r'\{\}', '*', pat)):
            q = re.search(r'_([A-G]#?)(-?\d)_v(\d)', f)
            if q: m.setdefault(12 * (int(q[2]) + 2) + PC[q[1]], {}).setdefault(int(q[3]), []).append(f)
        assert m, inst; _map[inst] = m
    return _map[inst]
_st = {}
def stereo(p):
    if p not in _st: sr, x = wavfile.read(p); x = x.astype(np.float32); x = x if x.ndim > 1 else np.stack([x, x], 1); _st[p] = (sr, x / (np.abs(x).max() + 1e-9))
    return _st[p]
def play(inst, m, sec, soft=0., up=.05, down=.5):
    """One note by one player or section. soft 0 the quiet layer .. 1 the loudest. Longer than the recording: another bow, crossed over."""
    z = zone(inst); near = min(z, key=lambda q: abs(q - m) + (q > m) * .1); ls = sorted(z[near]); fs = z[near][ls[min(len(ls) - 1, int(soft * len(ls)))]]; p = sorted(fs)[int(kit.rng.integers(len(fs)))]
    USED.setdefault(p, set()).add(NOW[0]); sr, x = stereo(p); a = np.abs(x).max(1); i = max(0, int(np.argmax(a > .06)) - int(.004 * sr)); x = x[i:]; r = 2 ** ((m - near) / 12) * sr / SR; need = n(sec + down)
    last_ = len(a) - i - np.argmax(a[::-1] > .12); have = int(last_ / r); y = np.zeros((need, 2)); at = 0
    def pull(k0, k): return np.stack([np.interp(np.arange(k) * r + k0, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    if have >= need or 'spic' in inst or 'stac' in inst: k = min(need, int((len(x) - 2) / r)); y[:k] = pull(0, k)
    else:
        X = n(.7); step = max(n(1.), have - X - n(.2))
        while at < need:
            k = min(step + X, need - at); s = pull(0 if at == 0 else .25 * sr, k)
            if at: s[:min(X, k)] *= np.sin(np.linspace(0, np.pi / 2, X))[:min(X, k), None]
            if k == step + X: s[-X:] *= np.cos(np.linspace(0, np.pi / 2, X))[:, None]
            y[at:at + k] += s; at += step
    u = np.arange(need) / SR; e = np.minimum(1, u / up) ** 1.5 * np.sin(np.clip((sec + down - u) / down, 0, 1) * np.pi / 2); y *= e[:, None]; return y / (np.sqrt((y ** 2).mean()) * 3.2 + 1e-9) if 'spic' not in inst and 'stac' not in inst else y * .8
class Sheet:
    def __init__(self, loop): self.loop = loop; self.dry = np.zeros((n(loop + TAIL + 3), 2)); self.wet = np.zeros_like(self.dry)
    def put(self, x, at, g, pan=0., wet=.35):
        x = both(x) * np.sqrt([1 - pan, 1 + pan]) * g; i = max(0, int(at * SR)); k = min(len(x), len(self.dry) - i)
        if k > 0: self.dry[i:i + k] += x[:k] * (1 - .4 * wet); self.wet[i:i + k] += x[:k] * wet
    def finish(self, size, dark, cut=None):
        ir = kit.room(size, dark); w = np.stack([kit.fftconvolve(self.wet[:, c], ir[:, c])[:len(self.dry)] for c in (0, 1)], 1); y = self.dry + w; y = np.stack([band(y[:, c], 30) for c in (0, 1)], 1)
        if cut: y = dull(y, cut)
        y = y[:n(self.loop + TAIL)]; k = n(1.6); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None] ** 2; return y
# ── things ──
TIMP = {}
def timp(m, loud_=1., sec=2.5):
    if not TIMP:
        for f in glob.glob(VSCO + '/Percussion/Timpani/Timpani*_Hit_v[134]_rr1_Sum.wav'):
            sr, x = raw(f); i = np.argmax(np.abs(x) > .2); w = x[i + int(.12 * sr):][:sr]; F = np.abs(np.fft.rfft(w * np.hanning(len(w)), 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / sr); k = (fr > 60) & (fr < 190); TIMP[f] = 69 + 12 * np.log2(fr[k][F[k].argmax()] / 440)
    lay_ = [f for f in TIMP if ('_v4' in f or ('Timpani1' in f and '_v3' in f) if loud_ > .5 else '_v1' in f)]; f = min(lay_, key=lambda q: abs(TIMP[q] - m)); return die(blow(f, 2 ** ((m - TIMP[f]) / 12), sec), sec * .35)
def drum(k=1., sec=3.): return mix((blow('big', .85 * k, sec), 1, 0), (blow('hide', .6 * k, .9), .7, 0), (die(blow('skinopen', .8 * k, 1.5), .5), .5, 0))
def weight(k=1.): return mix((die(blow('scrap', .55 * k, 1.6), .35), 1, 0), (die(blow('tin', .4 * k, 1.2), .25), .5, .004), (die(blow('iron', .3 * k, .8), .15), .35, 0))
def far(x, cut=900, size=5., wet=1.6): y = hall(band(x, 50, cut, 1), size, wet, cut * 1.3); return y / np.abs(y).max()
def groan(sec=2.6, k=1.): a = R(7, 12); return band(creak(sec, [(0, a), (sec * .45, a * 2.3), (sec, a * .8)], (R(95, 130), R(190, 260), 430), .2), 60, 1500, 1) / 3 * swell(sec, sec * .25, sec * .5) + .5 * fit(rec('guirolong', .16 * k, sec, .1, 90, 1100, start=None), n(sec)) * swell(sec, .6, 1.2)
def wind(sec, lo, hi, w=.7, rate=2.5, src='sand'):
    k = int(56 / rate) + 1; ks = np.linspace(0, 56, k); u = t(sec) % 56; a, b = R(np.log(lo), np.log(hi), k), R(.3, .8, k); a[-1], b[-1] = a[0], b[0]      # comes round to where it began, so the seam is not heard
    f = np.exp(np.interp(u, ks, a)); g = .35 + .65 * np.interp(u, ks, b)
    x = .5 * noise(sec) + long_(src, sec, .5); y = moving(moving(x / x.std(), f, f * w, 400), f * 1.2, f * w * 1.3, 400) * g; return y / (y.std() + 1e-9) * .2
def long_(name, sec, pitch, **k):
    """A long floor made of overlapping pieces of a recording."""
    L = 6.; y = np.zeros(n(sec) + n(L)); w = np.sin(np.linspace(0, np.pi, n(L)))
    for i in range(int(sec / (L / 2)) + 1): y[n(i * L / 2) if i else 0:][:n(L)] += chunk(name, L, pitch, **k) * w
    return y[:n(sec)] / (y.std() + 1e-9)
def melt(y):
    k = n(TAIL); r = np.sin(np.linspace(0, np.pi / 2, k))[:, None]; y = y[:n(56 + TAIL)]; y[:k] *= r; y[-k:] *= r[::-1]; return y
def place(parts, events, seed):
    """parts: the floor. events: (sound, at, gain, pan), far away, and never one on the beat of another."""
    S = Sheet(56.); [S.put(x, 0, g, pan, .2) for x, g, pan in parts]; [S.put(x, a, g * 2.1, pan, 0) for x, a, g, pan in events]; y = S.dry; return melt(y)
LIBAIR = [MISC + 'ambience1']; LIB['room'] = LIBAIR; LIB['bdroll'] = [MS + 'Bass Drum 2/bassdrum_roll_pp', MS + 'Bass Drum 2/bassdrum_roll_fast_pp']

@track(-36, 56)
def AirAshfall(): # open, cold, nothing near. Once in a while something very big moves, far off.
    L = 60.; return place([(wind(L, 105, 250, .8), 1., 0), (long_('room', L, .8), .07, 0), (long_('bdroll', L, .7), .04, 0), (wind(L, 300, 620, .5, 3.4), .20, -.5), (wind(L, 420, 800, .4, 4.1), .13, .5)],
        [(far(groan()), 4.8, .5, -.5), (far(mix((drum(.55), 1, 0), (debris(1.4, 26, 'brick', 80, 900, .4, (.25, .6)), .7, .1)), 420), 16.3, .55, .55), (far(tube(chunk('phrase', 2.6, .55), 1.3) * swell(2.6, .9, 1.4), 700), 31.1, .42, .15), (far(mix((groan(1.8, 1.3), 1, 0), (die(blow('boxlow', .4, .5), .15), .8, 1.5))), 43.9, .45, -.25)], 1)
@track(-37, 48)
def FlameNear():  # his own fire, close by, while he burns. Nothing in it comes back: no crackle that counts, no beat. Breath of a fire, wandering by 2 dB, and the seam lies under four seconds of crossing
    L = 48.; T = L + TAIL; out = []
    for c in (0, 1): a = band(noise(T), 90, 360, 1); b = band(chunk('sand', T, .22), 260, 900, 1); a, b = a / a.std(), b / b.std(); out.append(a * 10 ** (lazy(T, .45, -2, 2) / 20) * 10 ** (lazy(T, 5.3, -1.5, 1.5) / 20) + .55 * b * 10 ** (lazy(T, .31, -3, 2) / 20) * 10 ** (lazy(T, 7.1, -2, 2) / 20))
    y = np.stack([.8 * out[0] + .6 * out[1], .8 * out[1] + .6 * out[0]], 1); k = n(TAIL); g = np.sin(np.linspace(0, np.pi / 2, k))[:, None]; y[:k] *= g; y[-k:] *= g[::-1]; return dull(y, 1100)
@track(-36, 56)
def AirTown():    # hung from ropes: the floor is closer and warmer, the ropes carry weight, one bell nobody rings
    L = 60.; return place([(wind(L, 120, 240, .7), .9, 0), (long_('room', L, 1.), .07, 0), (rec_bow(L, 38), .10, 0), (wind(L, 260, 480, .5, 3.1), .2, .5), (long_('sand', L, .2, lo=150, hi=900) * .2 * lazy(L, .4, .2, 1), .18, -.4)],
        [(far(mix((groan(3., .9), 1, 0), (groan(1.4, 1.2), .6, 2.2)), 1100), 6.1, .5, .5), (far(mix((die(blow('gonghit', .8, 5., which=5), 1.6), 1, 0), (blow('hide', .6, .6), .4, 0)), 700), 18.9, .42, -.5), (far(mix((weight(.8), 1, 0), (chunk('chain', .9, .4, 150, 1800) * swell(.9, .05, .7), .35, .2)), 900), 30.2, .36, .3), (far(mix((groan(2.2), 1, 0), (die(blow('log', .45, .6), .2), .6, 1.7)), 1000), 45.0, .46, -.2)], 2)
def rec_bow(sec, m):
    y = np.zeros(n(sec)); at = 0.
    while at < sec: x = play('bass', m, 7., 0, 2.5, 3.).mean(1); i = n(at) if at else 0; k = min(len(x), len(y) - i); y[i:i + k] += x[:k]; at += 6.3
    return y / (y.std() + 1e-9) * .2

@track(-33, 80)
def Ashfall():    # a road. A low bow, long nothing, the old tune once by celli a long way off, half of an answer by a horn. 72 a minute, 24 bars, as before, so the Ember drums fit.
    S = Sheet(80.); b = 60 / 72; A = 45; sc = (0, 2, 3, 5, 7, 8, 10); N = lambda q, o=0: A + 12 * (o + q // 7) + sc[q % 7]
    for bar, root, L in ((0, 0, 20), (5.5, 0, 16), (9.5, 5 - 7, 16), (13.5, 0, 14), (17, 3 - 7, 14), (20.5, 0, 13)): S.put(play('bass', N(root, -1), L * b, 0, 2.2, 3.5), bar * 4 * b, .75, -.1, .35)
    for bar, qs, L in ((3, (4,), 9), (8.6, (0, 4), 10), (12.4, (2, 5), 9), (16.5, (0, 3), 9), (21, (4,), 9)): [S.put(play('viola' if j else 'cello', N(q, 0 + (j == 0) * 0), L * b, 0, 2.6, 3.4), bar * 4 * b + .4 * j, .24, .35 - .7 * j, .7) for j, q in enumerate(qs)]
    at = 6.
    for q, L in [(-3, 3), (0, 1), (1, 2), (2, 2), (1, 3), (-1, 1), (0, 5)]: S.put(play('cello', N(q, 0), L * b * 1.02, 0, .18, .8), at * 4 * b + R(-.03, .03), .50, -.25, .75); at += L / 4
    at = 15.
    for q, L in [(4, 3), (3, 1), (2, 2), (1, 2), (-1, 6)]: S.put(play('horn', N(q, 0), L * b, 0, .25, 1.2), at * 4 * b + R(-.03, .03), .30, .4, .95); at += L / 4
    for bar, g in ((0, .5), (11, .32), (19.4, .4)): S.put(drum(.7, 4.), bar * 4 * b, g, 0, .8)
    S.put(die(rec('gonghit', .7, 7., which=7), 2.6), 11 * 4 * b, .22, -.3, .9); S.put(far(groan()), 2.1 * 4 * b, .3, .5, .4); S.put(far(groan(2.2, 1.2)), 19. * 4 * b + .7, .26, -.5, .4)
    return S.finish(4.6, 2400, 5200)

@track(-23, 75.6)
def BossWeigher():
    """Seven beats: three and a half on one pan, three and a half on the other, and it never comes out even. While the basses go down a step a bar the
    violas go up one: one pan sinks, the other rises. Bars 1-4 the weights, 5-8 her tune, 9-11 she is in the air, 12-16 she comes down, 17-18 the rope."""
    b = .6; bar = 7 * b; S = Sheet(18 * bar); D = 38; at = lambda m, q: m * bar + q * b
    down = [0, -1, -2, -3, -4, -5, -6, -7]; up = [7, 8, 9, 10, 11, 12, 13, 14]
    def ost(m, root, g, full=False):
        for i, q in enumerate((0, None, 0, 7, None, 6, 0, 0, None, 0, 3, None, 1, None)):
            if q is None: continue
            a = (1.7 if i in (0, 7) else 1.05) * g; T = at(m, i / 2) + R(-.006, .006); S.put(play('bassspic', D + root + q, .5, .7, .003, .15), T, a * .9, -.15, .2); S.put(play('cellospic', D + 12 * full + root + q, .45, .7, .003, .15), T + R(0, .008), a * .75, .25, .25)
    def skins(m, g, busy=0):
        S.put(drum(.9, 2.2), at(m, 0), 1.5 * g, 0, .4); S.put(drum(1.1, 1.6), at(m, 3.5), 1.1 * g, .1, .4); S.put(timp(D + 12 - (5 if m % 2 else 0), 1.), at(m, 0), .42 * g, -.2, .4)
        for q, a in ((2, .35), (5.5, .4)) + (((2.5, .3), (4.5, .3), (6, .45), (6.5, .5)) if busy else ()): S.put(die(blow('hide', R(.72, .8), .7), .2), at(m, q) + R(-.005, .005), 1.5 * a * g, .25, .3)
    def irons(m, g): S.put(weight(.9), at(m, 1.75), .30 * g, .55, .5); S.put(weight(.68), at(m, 5.25), .36 * g, -.55, .5)
    TUNE = [[(0, 2), (3, 1), (2, 1), (-4, 3)], [(0, 2), (5, 1), (3, 1), (-1, 3)], [(0, 1), (3, 1), (7, 2), (6, 1), (3, 2)], [(2, 3), (1, 4)]]
    def tune(m0, inst, octv, g, soft, pan, legato=1.):
        for k, line in enumerate(TUNE):
            q0 = 0
            for q, L in line: S.put(play(inst, D + 12 * octv + q, L * b * legato, soft, .06, .45), at(m0 + k, q0) + R(-.008, .008), g, pan, .45); q0 += L
    for m in range(4): ost(m, down[m], .62); skins(m, .9 if m else 1.1); irons(m, 1.)
    for m in range(4): S.put(play('tuba', D + down[m], 6.4 * b, .3, .15, .6), at(m, 0), .30, 0, .35)
    for m in range(4, 8):
        ost(m, down[m], .7); skins(m, 1., m == 7); irons(m, .9); S.put(play('viola', D + 12 + up[m], 6.8 * b, .6, .5, .7), at(m, 0), .19, .4, .5); S.put(play('tuba', D + down[m] + 12 * (down[m] < -5), 6.4 * b, .5, .12, .6), at(m, 0), .34, 0, .35)
    tune(4, 'horn', 1, .44, .6, -.3)
    # she is gone up: no drum, no floor. Three bars of held breath, the shadow on one pan.
    for j, (q, a) in enumerate(((21, .26), (22, .22), (15, .24))): S.put(play('violintrem' if j < 2 else 'violatrem', D + 12 + q, 20.4 * b, 0, 2.5, .25), at(8, 0), a, (-.5, .5, 0)[j], .7)
    S.put(play('bass', D + 1, 20. * b, 0, 1.5, .4), at(8, 0), .42, 0, .3); S.put(groan(3.), at(8, 2), .34, .5, .6); S.put(weight(.6), at(9, 1.75), .34, -.5, .8); S.put(groan(2.4, .8), at(9, 4), .36, -.4, .6)
    roll = raw(VSCO + '/Percussion/Timpani/Rolls/Timpani1_Roll_v5_rr1_Sum.wav'); USED.setdefault(VSCO + '/Percussion/Timpani/Rolls/Timpani1_Roll_v5_rr1_Sum.wav', set()).add(NOW[0]); q = roll[1][int(.5 * roll[0]):][:n(8 * b)].astype(float); S.put(q * np.linspace(0, 1, len(q)) ** 2.2, at(11, 0) - len(q) / SR, .62, 0, .3)
    for m, r_ in zip(range(11, 16), (0, -2, -4, -5, -6)):   # and down
        ost(m, r_, .8, True); skins(m, 1.15, True); irons(m, 1.1); S.put(play('tuba', D + r_, 6.5 * b, .6, .05, .6), at(m, 0), .5, 0, .35); S.put(play('tbn', D + 12 + r_ + 7, 3.3 * b, .6, .05, .4), at(m, 0), .2, .35, .45); S.put(play('tbn', D + 12 + r_ + 6, 3.3 * b, .6, .05, .5), at(m, 3.5), .22, .35, .45)
        S.put(play('violin', D + 24 + (7, 8, 10, 12, 14)[m - 11], 6.9 * b, .6, .15, .6), at(m, 0), .17, -.45, .55)
    tune(11, 'tbn', 1, .46, .6, -.2); tune(11, 'viola', 2, .20, .9, .3); S.put(play('tbn', D + 12 + 6, 6.5 * b, .7, .05, .6), at(15, 0), .4, -.2, .45); S.put(play('horn', D + 24 + 1, 6.5 * b, .7, .05, .8), at(15, 0), .3, .3, .5)
    S.put(die(rec('gonghit', .55, 7., which=7), 2.4), at(11, 0), .5, 0, .6); S.put(die(rec('gonghit', .6, 7., which=6), 2.4), at(0, 0), .35, 0, .6)
    for m in (16, 17): S.put(play('bass', D - (6 if m == 16 else 5), 6.9 * b, .6, .1, .5), at(m, 0), .6, 0, .3); S.put(drum(.85, 3.), at(m, 0), .8, 0, .5); irons(m, 1.2)
    S.put(groan(3.2, .9), at(16, 1), .5, .4, .5); S.put(play('basstrem', D - 5, 6.6 * b, .6, 2., .2), at(17, 0), .5, 0, .3); [S.put(die(blow('hide', .78, .7), .2), at(17, 3.5 + i * .5), .25 + .07 * i, .2, .3) for i in range(7)]
    return S.finish(2.8, 3000, 7000)

def make(name):
    f, level, loop = TRACKS[name]; NOW[0] = name; USED.clear(); kit.rng = np.random.default_rng(zlib.crc32(name.encode())); globals()['rng'] = kit.rng
    y = f(); w = f'/tmp/{name}.wav'; l, p = save(w, y, level); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-ar', '48000', '-b:a', '160k', f'{OUTM}/{name}.mp3'], check=True)
    # where the next round begins: is there a hole or a bump?
    L = n(loop); z = np.zeros((L + len(y), 2)); z[:len(y)] += y; z[L:L + len(y)] += y; e = env_(z.mean(1)); at = int(loop / .1); print(f'{name:12} file {len(y) / SR:.2f} s, loop {loop} s, loud {l:.1f}, peak {p:.2f}; round the seam, dB in 0.5 s: ' + ' '.join(f'{v:.0f}' for v in e[at - 20:at + 20:5])); return name, {k: sorted(v) for k, v in USED.items()}
def env_(m): k = n(.1); r = np.sqrt(np.add.reduceat(m ** 2, np.arange(0, len(m), k)) / k); return 20 * np.log10(np.convolve(r, np.ones(5) / 5, 'same') + 1e-9)
if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(OUTM, exist_ok=True)
    with Pool(4) as P: got = P.map(make, sys.argv[1:] or list(TRACKS), 1)
    log = os.path.join(HERE, 'used.json'); old = json.load(open(log)) if os.path.exists(log) else {}
    for q, u in got: old[q] = sorted(u)
    json.dump(old, open(log, 'w'), indent=0)

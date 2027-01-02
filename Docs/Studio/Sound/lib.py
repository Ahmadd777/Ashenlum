# Basil's bench: real recordings (two CC0 libraries, only read), a throat built like a throat, and the way every sound leaves the house.
import os; [os.environ.setdefault(v_, "1") for v_ in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")]   # four workers that each start four threads stand in each other's way for minutes
import sys, glob, json, zlib, warnings
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..', '..', '..', 'Tools', 'audio'))]
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample, sosfilt, butter, lfilter
import kit
from kit import *
warnings.filterwarnings('ignore', category=wavfile.WavFileWarning)
VCSL, VSCO = '/home/user/sgossner/vcsl', '/home/user/sgossner/vsco-2-ce'
IS, MS = VCSL + '/Idiophones/Struck Idiophones/', VCSL + '/Membranophones/Struck Membranophones/'
DIDG = VCSL + '/Aerophones/Lip Aerophones/Didgeridoo/'; TRANH = VCSL + '/Chordophones/Zithers/Dan Tranh/FX/'; KNIGHT = VCSL + '/Chordophones/Zithers/Upright Piano, Knight/'
V1, MISC = VSCO + '/VSCO 1 Percussion/', VSCO + '/Miscellania Raw/Misc 1/'; GIANT = V1 + 'drums/other/ethnic/giant/'
LIB = {  # a name for a use: recordings that can stand in for each other
    'boxhard': [IS + 'Cajon/Cajon_hit1_*'], 'box': [IS + 'Cajon/Cajon_hit2_*'], 'boxlow': [IS + 'Cajon/Cajon_hit3_*'],
    'clap': [IS + 'Claps/Clap_rr*'], 'solo': [IS + 'Claps/SoloClap*'], 'crack': [IS + 'Slapstick/*'],
    'skin': [MS + 'Bass Drum 3 - Legacy/bdrum_muted_f*'], 'skinsoft': [MS + 'Bass Drum 3 - Legacy/bdrum_muted_[mp]*'], 'skinopen': [MS + 'Bass Drum 3 - Legacy/bdrum_f*'],
    'big': [MS + 'Bass Drum 2/bassdrum_hit_f*', MS + 'Bass Drum 2/bassdrum_hit_mf*'], 'kick': [MS + 'Bass Drum 1/*v[57]*'],
    'rub': [MS + 'Bass Drum 2/bassdrum_rub*'], 'frame': [MS + 'Frame Drum/*'],
    'guiro': [IS + 'Guiro/Legacy/guiro_short*'], 'guirolong': [IS + 'Guiro/Guiro_Slow*', IS + 'Guiro/Guiro_Med*', IS + 'Guiro/Legacy/guiro_superlong*'], 'guirohit': [IS + 'Guiro/Guiro_Hit*'],
    'sand': [VCSL + '/Membranophones/Other Membranophones/Ocean Drum/*'], 'shake': [IS + 'Shaker, Large/LShaker_Shake1*'], 'shakehit': [IS + 'Shaker, Large/LShaker_Hit*'], 'shakeroll': [IS + 'Shaker, Small/*Roll*'],
    'cabasa': [IS + 'Cabasa/*Rub*'], 'rattle': [IS + 'Vibraslap/Legacy/*'], 'ratchet': [IS + 'Ratchet/*Crank*'],
    'anvil': [IS + 'Anvil/*'], 'iron': [IS + 'Brake Drum/*Hammer*'], 'plate': [IS + 'Brake Drum/*Susp*'], 'ironbow': [IS + 'Brake Drum/*Bowed*'],
    'log': [IS + 'Slit Drum/LogDrumLo*'], 'loghi': [IS + 'Slit Drum/LogDrumHi*'], 'block': [IS + 'Woodblock/*click*'], 'clave': [IS + 'Claves/*Hit*'],
    'knock': [KNIGHT + 'Pedal/O*/*'], 'bark': [DIDG + '*Bark*'], 'pipe': [DIDG + '*Sus*'], 'phrase': [DIDG + '*Phrase*'], 'pipeshort': [DIDG + '*Short*'], 'tap': [DIDG + '*Tap*'],
    'hide': [GIANT + 'hand/*hit_[fm]*', GIANT + 'mallet/*hit_[fm]*', GIANT + 'sticks/*hit_[fm]*'], 'hidesoft': [GIANT + 'hand/*_p*', GIANT + 'mallet/*pp*', GIANT + 'sticks/*_p*'],
    'scrap': [MISC + 'metal_hit[6789]*'], 'tin': [MISC + 'metal_hit[1-5]', MISC + 'metal_hit1[0-4]'], 'brick': [MISC + 'brick_scrape*'], 'chain': [MISC + 'chain_grind*', MISC + 'chaingrind*'], 'bubble': [MISC + 'bubbles*'],
    'buzz': [VSCO + '/Brass/OldTrombone/Buzz/*'], 'fall': [VSCO + '/Brass/OldTrombone/Fall/*'], 'reed': [VSCO + '/Woodwinds/Bassoon/sus/*_[ACF]*[012]_v*'], 'slit': [V1 + 'varWood/log_drum/slitdrum[0-3]_[fm]*'], 'slitsoft': [V1 + 'varWood/log_drum/*ppp*'],
    'tumba': [VSCO + '/Percussion/Tumba-HitN*'], 'tumbatap': [VSCO + '/Percussion/Tumba-Tap*'], 'gonghit': [V1 + 'varMetal/Gong/gong_hit_[mp]*'], 'gongrub': [VSCO + '/Percussion/gongscrape*'],
    'bassbow': [VSCO + '/Strings/Solo Contrabass/SusNV/*_[EFG]*0_*'], 'bassup': [VSCO + '/Strings/Solo Contrabass/SusNV/*2_v*'], 'basspizz': [VSCO + '/Strings/Solo Contrabass/Pizz/*'], 'bassspic': [VSCO + '/Strings/Solo Contrabass/Spic/*'],
    'wire': [TRANH + 'FX_*'], 'gong': [IS + 'Gong */*'],
}
USED = {}; NOW = ['?']
_f, _w = {}, {}
def files(name):
    if name not in _f:
        _f[name] = sorted(f for p in LIB.get(name, [name]) for f in glob.glob(p if p.endswith('.wav') else p + '.wav'))
        assert _f[name], name
    return _f[name]
def raw(p):
    if p not in _w:
        sr, x = wavfile.read(p); x = x.astype(np.float32); x = x.mean(1) if x.ndim > 1 else x; x = x - x.mean(); _w[p] = (sr, x / (np.abs(x).max() + 1e-9))
    return _w[p]
def rec(name, pitch=1., dur=.5, at=0., lo=None, hi=None, which=None, start='hit', fade=.02):
    """A recording, from its first moment (start 'hit') or from `at` seconds in (start None), slower and lower by `pitch`, at most `dur` s long as heard. Peak 1."""
    fs = files(name); p = fs[int(kit.rng.integers(len(fs))) if which is None else which % len(fs)]; USED.setdefault(p, set()).add(NOW[0])
    sr, x = raw(p); i = 0
    if start == 'hit': i = max(0, int(np.argmax(np.abs(x) > .10)) - int(.0006 * sr))
    if start == 'peak': i = max(0, int(np.argmax(np.abs(x[:int((i / sr + .12) * sr)]))) - int(.0016 * sr * pitch))
    i = min(i + int(at * sr), max(0, len(x) - int(.05 * sr))); m = x[i:i + int(dur * pitch * sr) + 64].astype(float)
    k = max(8, int(round(len(m) * SR / sr / pitch))); m = resample(m, k)[:n(dur)]
    if lo or hi: m = band(m, lo, hi, 1)
    q = min(len(m), n(.0004)); m[:q] *= np.linspace(0, 1, q); q = min(len(m), n(fade)); m[-q:] *= np.linspace(1, 0, q)
    return m / (np.abs(m).max() + 1e-9)
def chunk(name, dur, pitch=1., lo=None, hi=None):
    """Any piece out of the middle of a long recording: texture."""
    fs = files(name); w = int(kit.rng.integers(len(fs))); sr, x = raw(fs[w]); room_ = len(x) / sr - dur * pitch
    if room_ <= .3: return fit(rec(name, pitch, dur, 0, lo, hi, w), n(dur))
    m = rec(name, pitch, dur, kit.rng.uniform(.15 * room_, .8 * room_), lo, hi, w, None, .004); return fit(m, n(dur))
def bend(x, rate):
    """Played faster or slower as it goes: rate is one value per sample of the result."""
    p = np.cumsum(rate); p = p[p < len(x) - 2]; return np.interp(p, np.arange(len(x)), x)
def blow(name, pitch=1., dur=.4, **k): return rec(name, pitch, dur, start='peak', **k)
def cloth(sec, lo=260, hi=2400, rate=55, up=.25):
    """Stuff that rubs and snaps: real hiss, torn into folds."""
    x = chunk('sand', sec, .45, lo, hi); return x * lazy(sec, rate, .05, 1) ** 2 * swell(sec, sec * up, sec * (1 - up)) * 2
def debris(sec, count, name='brick', lo=200, hi=3500, late=.3, pitch=(.5, 1.4), width=.03):
    """Bits that come off and fall: splinters cut out of recordings."""
    return mix(*[(die(chunk(name, vary(width, .5), R(*pitch), lo, hi), width * .3), R(.15, 1), abs(kit.rng.exponential(sec * late)) % sec) for _ in range(count)])
def tube(x, L, gains=(1, .9, .8, .6, .45, .35, .2)):
    """A long neck: rings at uneven multiples of a quarter wave. L in metres, may change."""
    L = np.broadcast_to(np.asarray(L, float), len(x)); return sum(g * moving(x, (2 * k + 1) * 343 / 4 / L, 26 + 16 * k) for k, g in enumerate(gains))
def croak(sec, rate, L, rasp=.5, src='buzz', hard=.25):
    """Slow separate pulses down a long neck. rate: (time, pulses a second)."""
    r = curve(sec, rate) * (1 + .12 * lazy(sec, 30, -1, 1)); ph = np.cumsum(r) / SR; p = ph % 1; c = np.floor(ph).astype(int); a = kit.rng.uniform(.55, 1, c.max() + 2)[c]
    k = r / SR; pulse = np.exp(-p / np.maximum(k * SR * .004, 1e-4)) * a; x = band(noise(sec), 120, 3200, 1) * pulse * (1 + rasp) + band(np.diff(pulse, prepend=0), 80, 1500, 1) * 9
    if src: q = chunk(src, sec, .5); x = x + hard * q / (q.std() + 1e-9) * (.25 + pulse)
    y = tube(x, L); return y / (np.abs(y).max() + 1e-9)
def die(x, decay, hold=0.):
    """Let it die sooner than it did in the hall it was recorded in."""
    return x * np.exp(-np.maximum(0, np.arange(len(x)) / SR - hold) / decay)
def R(*a): return kit.rng.uniform(*a)
v = vary
def moving(x, f, q, step=48):
    """A resonance whose place changes: f in Hz, q its width in Hz (arrays or numbers). Gain 1 at its peak."""
    f = np.broadcast_to(np.asarray(f, float), len(x)); q = np.broadcast_to(np.asarray(q, float), len(x)); y = np.empty(len(x)); z = np.zeros(2)
    for i in range(0, len(x), step):
        r = np.exp(-np.pi * q[i] / SR); c = 2 * r * np.cos(2 * np.pi * min(f[i], SR * .45) / SR); g = (1 - r) * np.sqrt(1 - 2 * r * np.cos(4 * np.pi * f[i] / SR) + r * r)
        y[i:i + step], z = lfilter([g], [1, -c, r * r], x[i:i + step], zi=z)
    return y
def air(sec, points, width=.8, src='sand', pitch=.5):
    """Something going through air: a real hiss (a drum full of shot), squeezed through a place that moves. width in octaves-ish."""
    f = slide(sec, points); x = chunk(src, sec, pitch); x = x / (np.sqrt((x ** 2).mean()) + 1e-9); x = .6 * x + .4 * noise(sec); y = moving(moving(x, f, f * width), f * 1.15, f * width * 1.2); return y / (np.abs(y).max() + 1e-9)

# ── a throat ──
def glottis(f, jitter=.02, shimmer=.1, open_=.62, creaky=0.):
    """What the vocal folds let through: pulses, none quite like the last. creaky: every second one weaker."""
    f = f * (1 + jitter * np.interp(np.arange(len(f)), np.arange(0, len(f) + SR // 60, SR // 60), kit.rng.standard_normal(len(range(0, len(f) + SR // 60, SR // 60)))))
    ph = np.cumsum(f) / SR; c = np.floor(ph).astype(int); p = ph - c; N = c.max() + 2; amp = 1 + shimmer * kit.rng.standard_normal(N); amp[1::2] *= 1 - creaky
    a = p / (open_ * .68); b = (p - open_ * .68) / (open_ * .32); g = np.where(a < 1, .5 * (1 - np.cos(np.pi * np.clip(a, 0, 1))), np.where(b < 1, np.cos(np.pi / 2 * np.clip(b, 0, 1)), 0.)) * amp[c]
    return np.diff(g, prepend=0.) * SR / f / 6, g
MOUTH = {  # first four places a mouth rings, for a grown body; m is a closed mouth
    'a': (690, 1120, 2350, 3300), 'o': (430, 790, 2300, 3200), 'u': (320, 660, 2150, 3100), 'e': (470, 1650, 2350, 3350), 'i': (290, 1950, 2600, 3400), 'h': (560, 1350, 2200, 3300), 'r': (400, 1080, 1550, 3000),
    'm': (240, 900, 2050, 3100), 'n': (250, 1350, 2150, 3100), 'b': (220, 740, 2100, 3100), 'g': (260, 1250, 1900, 3000)}
def say(sec, pitch, path, size=1., breathy=.25, grit=0., jitter=.02, shimmer=.12, shut=.35, bright=1., source=None, src_gain=0.):
    """pitch: (time, Hz). path: (time, letter). A mouth that moves through letters, over folds that shake.
    shut: how much quieter closed letters are. source: a recording that shakes the same air (a bow, a pipe)."""
    f = slide(sec, pitch); buzz, g = glottis(f, jitter, shimmer, .66 if breathy > .4 else .58, grit)
    x = buzz + breathy * band(noise(sec), 300, 6000, 1) * (.25 + g) * .9
    if source is not None: s = fit(source, len(x)); x = x + src_gain * np.diff(s, prepend=0.) * 6
    T = np.array([a for a, _ in path]); u = t(sec); lips = np.interp(u, T, [0. if l in 'mnbg' else 1. for _, l in path])
    y = np.zeros(len(x)); bw = (85, 110, 170, 260)
    for k, gain in enumerate((1., bright * .9, bright * .55, bright * .3)):
        fk = np.exp(np.interp(u, T, [np.log(MOUTH[l][k] / size) for _, l in path])); part = moving(x, fk, bw[k] * (1 + .5 * breathy + .7 * (1 - lips))); y += part * gain * (1 if k == 0 else shut ** 1 * (1 - lips) + lips) * (-1) ** k
    y = band(y + .12 * band(x, 90, 260, 1), 95, None, 2)            # a little chest, no rumble
    return y * (shut + (1 - shut) * lips)

# ── out of the house ──
def finish(y, path, level, wet=.2, size=1.3, cut=5200, dark=2600, lead=True, floor=.004, snap=0., loop=0.):
    if loop:                # a loop exactly this long: nothing is cut off in front, and what rings over its end rings into its beginning
        y = hall(dull(y, cut), size, wet * 1.5, dark); L = n(loop); y = np.stack([band(y[:, c], 30) for c in (0, 1)], 1); z = np.zeros((L, 2))
        for i in range(0, len(y), L): q = y[i:i + L]; z[:len(q)] += q
        return save(path, z, level)
    if snap: i = max(0, int(np.argmax(np.abs(y) > .02 * np.abs(y).max())) - 8); g = np.ones(len(y)); g[i:] += snap * np.exp(-np.arange(len(y) - i) / SR / .0045); y = y * g   # the first moment a little harder than the rest
    y = dull(y, cut); y = hall(y, size, wet * 1.5, dark); a = np.abs(y).max(1); pk = a.max()
    if lead: i = max(0, int(np.argmax(a > .025 * pk)) - n(.0005)); y = y[i:]; a = a[i:]
    keep = np.nonzero(a > pk * floor)[0][-1] + n(.01); y = y[:keep]; y = np.stack([band(y[:, c], 30) for c in (0, 1)], 1)
    k = min(len(y), n(.06)); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; y[:12] *= np.linspace(0, 1, 12)[:, None]
    return save(path, y, level)
SOUNDS = {}
def sound(level, takes=1, wet=.2, size=1.3, cut=5200, dark=2600, **k):
    def add(f): SOUNDS[f.__name__] = (f, level, takes, dict(wet=wet, size=size, cut=cut, dark=dark, **k)); return f
    return add
def render(name, out, only_takes=None):
    f, level, takes, how = SOUNDS[name]; NOW[0] = name; USED.clear(); kit.rng = np.random.default_rng(zlib.crc32(name.encode()))
    f.__globals__['rng'] = kit.rng
    for i in range(only_takes or takes): f.__globals__['TAKE'] = i; finish(f(), f'{out}/{name}_{i + 1}.wav', level, **how)
    return name, {k: sorted(v) for k, v in USED.items()}
def main(out, names=None, log=None):
    """Four at a time; what was used is added to used.json, from which SOURCES.md is written."""
    from multiprocessing import Pool
    os.makedirs(out, exist_ok=True); names = names or list(SOUNDS)
    for q in names:
        for f in glob.glob(f'{out}/{q}_[0-9]*.wav'): os.remove(f)
    with Pool(4) as P: got = P.starmap(render, [(q, out) for q in names], 1)
    if log:
        old = json.load(open(log)) if os.path.exists(log) else {}
        for q, u in got: old[q] = sorted(u)
        json.dump(old, open(log, 'w'), indent=0)

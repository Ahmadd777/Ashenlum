# The instruments everything Ashenlum plays is built from: noise, strings, breath, metal, a room.
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, stft, istft

SR = 44100
rng = np.random.default_rng(7)


def n(sec): return max(1, int(round(sec * SR)))
def t(sec): return np.arange(n(sec)) / SR
def noise(sec): return rng.standard_normal(n(sec))
def hz(midi): return 440.0 * 2 ** ((np.asarray(midi, float) - 69) / 12)


def curve(sec, points):
    """Straight lines through (time, value) pairs."""
    p = np.array(points, float)
    return np.interp(t(sec), p[:, 0], p[:, 1])


def slide(sec, points):
    """The same, but in octaves: for pitch."""
    p = np.array(points, float)
    return np.exp(np.interp(t(sec), p[:, 0], np.log(p[:, 1])))


def hit(sec, attack=0.002, decay=0.1, power=1.0):
    """A blow: up at once, then dying away."""
    x = t(sec)
    e = np.minimum(1, x / max(attack, 1e-4)) * np.exp(-np.maximum(0, x - attack) / decay * power)
    k = min(len(e), n(0.004))
    e[-k:] *= np.linspace(1, 0, k)
    return e


def swell(sec, up, down):
    x = t(sec)
    return np.sin(np.clip(x / up, 0, 1) * np.pi / 2) ** 2 * np.sin(np.clip((sec - x) / down, 0, 1) * np.pi / 2) ** 2


def band(x, lo=None, hi=None, order=2):
    if lo and hi: s = butter(order, [lo, hi], 'band', fs=SR, output='sos')
    elif lo: s = butter(order, lo, 'high', fs=SR, output='sos')
    else: s = butter(order, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)


def sweep(x, freq, octaves=0.8):
    """A band that moves: freq is one value per sample. This is air and blades."""
    f, tt, z = stft(x, SR, nperseg=1024, noverlap=768)
    c = np.interp(tt, np.arange(len(freq)) / SR, freq)
    d = np.log2(np.maximum(f, 20)[:, None] / c[None, :]) / octaves
    y = istft(z * np.exp(-d * d * 2), SR, nperseg=1024, noverlap=768)[1]
    return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)] * 2


def tone(freq, sec=None, harmonics=(1,), phase=0.0):
    """freq is a number or a curve."""
    f = np.full(n(sec), float(freq)) if np.isscalar(freq) else np.asarray(freq)
    p = 2 * np.pi * np.cumsum(f) / SR + phase
    y = np.zeros(len(f))
    for i, a in enumerate(harmonics, 1):
        if a: y += a * np.sin(p * i) * (f * i < SR * 0.45)
    return y


def saw(f, sec=None, partials=24, bright=1.0): return tone(f, sec, [(-1) ** i / (i + 1) ** bright for i in range(partials)])


def fm(freq, sec, ratio, depth):
    p = 2 * np.pi * np.cumsum(np.full(n(sec), float(freq)) if np.isscalar(freq) else freq) / SR
    return np.sin(p + depth * np.sin(p * ratio))


def metal(freq, sec, decay, ratios=(1, 2.76, 5.4, 8.93, 13.3), bright=0.7):
    """A struck bar or plate: partials that do not agree with each other."""
    y = np.zeros(n(sec))
    for i, r in enumerate(ratios):
        if freq * r < 17000: y += bright ** i * np.sin(2 * np.pi * freq * r * (1 + rng.uniform(-.002, .002)) * t(sec) + rng.uniform(0, 6)) * hit(sec, 0.001, decay / (1 + i * 0.55))
    return y


def pluck(freq, sec, bright=0.5, damp=0.996):
    """A string let go (Karplus-Strong), done a period at a time so it is quick."""
    period = max(2, int(round(SR / freq)))
    line = band(np.tile(rng.uniform(-1, 1, period), 3), None, 1500 + 9000 * bright)[period:2 * period]
    line = line - line.mean()
    out = np.empty(((n(sec) // period) + 1, period))
    for i in range(len(out)):
        out[i] = line
        line = damp * (0.5 * line + 0.5 * np.roll(line, 1))
    y = out.ravel()[:n(sec)]
    # The line is a whole number of samples; stretch it onto the true pitch.
    want = freq * period / SR
    y = np.interp(np.arange(n(sec)) * want, np.arange(len(y)), y)
    return y * np.minimum(1, (sec - t(sec)) / 0.03)


def voice(freq, vowel, breath=0.05):
    """A throat: a buzz through three resonances. Creatures, choirs, the King."""
    V = {'a': (730, 1090, 2440), 'o': (450, 800, 2600), 'u': (325, 700, 2530), 'e': (530, 1840, 2480), 'i': (300, 2200, 3000)}[vowel]
    s = saw(freq, None, 30, 0.9) + breath * rng.standard_normal(len(freq)) * 3
    return sum(g * band(s, c * 0.88, c * 1.12, 1) for c, g in zip(V, (1.0, 0.6, 0.3)))


def rough(x, rate, depth=0.6):
    """A growl is a sound switched on and off faster than you can count."""
    w = np.interp(np.arange(len(x)), np.arange(0, len(x) + SR // rate, SR // rate), rng.uniform(1 - depth, 1, len(range(0, len(x) + SR // rate, SR // rate))))
    return x * w


def drive(x, k=2.0): return np.tanh(x * k) / np.tanh(k)


def fit(x, length): return np.pad(x, (0, max(0, length - len(x))))[:length]


def mix(*parts):
    """(sound, gain, start in seconds)"""
    end = max(n(s) + len(x) for x, g, s in parts)
    y = np.zeros(end)
    for x, g, s in parts:
        i = int(round(s * SR)); y[i:i + len(x)] += g * x
    return y


_rooms = {}
def room(sec, dark=5000):
    """Impulse of a stone hall, left and right different."""
    if (sec, dark) not in _rooms:
        r = np.random.default_rng(3)
        w = r.standard_normal((n(sec), 2)) * np.exp(-6.9 * t(sec) / sec)[:, None]
        w = np.stack([band(band(w[:, i], 180), None, dark, 1) for i in (0, 1)], 1)
        w[:n(0.012)] *= np.linspace(0, 1, n(0.012))[:, None]
        _rooms[(sec, dark)] = w / np.sqrt((w ** 2).sum(0))
    return _rooms[(sec, dark)]


def hall(x, sec=1.2, wet=0.25, dark=5000):
    """Mono or stereo in, stereo out, with its tail."""
    s = np.stack([x, x], 1) if x.ndim == 1 else x
    ir = room(sec, dark)
    tail = np.stack([fftconvolve(s[:, i], ir[:, i]) for i in (0, 1)], 1)
    tail[:len(s)] = tail[:len(s)] * wet + s
    tail[len(s):] *= wet
    return tail


def loud(x):
    """Loudness of the loudest 0.4 s, in dB, roughly as an ear weighs it."""
    m = x if x.ndim == 1 else x.mean(1)
    w = band(m, 120, 9000, 1) + 0.6 * band(m, 1500, 9000, 1)
    k = n(0.4)
    p = np.convolve(np.pad(w ** 2, (0, k)), np.ones(k) / k, 'valid') if len(w) < k else fftconvolve(w ** 2, np.ones(k) / k, 'valid')
    return 10 * np.log10(max(p.max(), 1e-9))


def save(path, x, level=None, peak=0.89):
    """level: how loud it should be. The peak is folded softly instead of clipped."""
    x = x - x.mean(0)
    if level is not None: x = x * 10 ** ((level - loud(x)) / 20)
    top = np.abs(x).max()
    if top > peak:
        knee = peak * 0.6
        over = np.abs(x) > knee
        x = np.where(over, np.sign(x) * (knee + (peak - knee) * np.tanh((np.abs(x) - knee) / (peak - knee))), x)
    wavfile.write(path, SR, (x * 32767).astype(np.int16))
    return loud(x), np.abs(x).max()


# ── the dark set ──
# Measured in Souls games and in Resident Evil 7: a heavy blow has most of itself under 90 Hz and needs half a second or
# more to die; the sound of dying has nothing above 1000 Hz; a frightening room is a hum at 120 to 250 Hz with one far
# creak in it. So: low, long, dull, and few. High and short is what made the old set sound like toys.
VOWELS = {'a': (700, 1080, 2300), 'o': (420, 780, 2300), 'u': (310, 640, 2200), 'e': (480, 1700, 2300), 'h': (560, 1300, 2100), 'r': (360, 1050, 1550)}


def vary(x, by=0.06): return x * (1 + rng.uniform(-by, by))
def lazy(sec, rate, lo, hi):
    """A value that wanders."""
    k = max(4, int(sec * rate) + 3); return np.interp(t(sec), np.linspace(0, sec, k), rng.uniform(lo, hi, k))
def sub(f, sec, decay, drop=2.4, k=2.4):
    """Weight. Driven, so that small speakers have something to play too."""
    return drive(tone(slide(sec, [(0, f * drop), (.05, f * 1.1), (sec, f * .82)])) * hit(sec, .003, decay), k)
def thud(lo, hi, sec, decay, attack=.002): return band(noise(sec), lo, hi, 1) * hit(sec, attack, decay)
def grains(sec, count, lo, hi, width=.035, late=.33):
    return mix(*[(band(noise(width * 3), vary(lo, .4), vary(hi, .4), 1) * hit(width * 3, .001, vary(width, .5)), rng.uniform(.25, 1), abs(rng.exponential(sec * late)) % sec) for _ in range(count)])
def flesh(sec=.3, count=9): return mix((grains(sec, count, 160, 900, .022, .2), 1, 0), (sweep(noise(sec), slide(sec, [(0, 900), (sec, 170)]), .5) * hit(sec, .004, sec * .3), 1.1, 0))
def bone(f, sec=.16): return mix((metal(vary(f, .1), sec, .016, (1, 1.53, 2.31, 3.1), .7), 1, 0), (band(noise(.02), 900, 5000, 1) * hit(.02, .0004, .003), 1.2, 0))
def iron(f, sec, decay, bright=.62):
    """Heavy iron: pairs of notes so close that they beat against each other."""
    return metal(f, sec, decay, (1, 1.006, 1.48, 1.94, 1.95, 2.52, 3.37, 4.21), bright)
def creak(sec, rate, body=(210, 470, 820), wet=.6):
    """Wood or rope under load: it sticks and lets go, sticks and lets go. rate: (time, times a second) pairs."""
    r = curve(sec, rate) * np.maximum(.2, 1 + .35 * lazy(sec, 30, -1, 1)); p = np.floor(np.cumsum(r) / SR); y = np.zeros(n(sec)); y[1:] = np.diff(p) * rng.uniform(.5, 1, n(sec) - 1)
    return sum(band(y, c * .94, c * 1.06, 1) * g for c, g in zip(body, (1, .8, .5))) * 14 + band(y, 100, 3000, 1) * wet * 2
def throat(points, sec, say='or', grit=.7, breathy=.35, size=1.25, half=.6):
    """A large animal. The throat shakes too slowly to be a note, the mouth moves from one vowel to another."""
    f = slide(sec, points) * (1 + .05 * lazy(sec, 26, -1, 1)); s = saw(f, None, 44, .8) + half * saw(f * .5, None, 44, .7) * (1 + .3 * lazy(sec, 40, -1, 1))
    pulse = .35 + .65 * (np.cumsum(f) / SR % 1 < .45); s = s * (1 - grit * .5 + grit * .5 * lazy(sec, 55, -1, 1)) + breathy * noise(sec) * pulse * 2.2
    a, b = VOWELS[say[0]], VOWELS[say[-1]]; u = np.clip(t(sec) / sec * 1.3, 0, 1); y = sum(sweep(s, (x + (z - x) * u) / size, .34) * g for x, z, g in zip(a, b, (1, .55, .22)))
    return drive(y / (np.abs(y).max() + 1e-9) * 1.6, 1.6)
def breath(sec, up, down, say='h', size=1.2, rasp=.4):
    """Air through a mouth, in or out, with a little spit in it."""
    s = noise(sec) * (1 - rasp + rasp * lazy(sec, 70, 0, 1.6)); a, b = VOWELS[say[0]], VOWELS[say[-1]]; u = t(sec) / sec
    return sum(sweep(s, (x + (z - x) * u) / size, .4) * g for x, z, g in zip(a, b, (1, .7, .3))) * swell(sec, up, down)
def whoosh(sec, a, b, c, up, down, octv=.8): return sweep(noise(sec), slide(sec, [(0, a), (sec * .45, b), (sec, c)]), octv) * swell(sec, up, down)
def fire(sec, roar=1., snaps=14):
    y = band(noise(sec), 60, 420, 1) * lazy(sec, 9, .35, 1) * roar * 1.5 + band(noise(sec), 400, 1800, 1) * lazy(sec, 22, .0, .6) * roar * .4
    return fit(mix((y, 1, 0), *[(band(noise(.04), vary(700, .5), vary(3200, .4), 1) * hit(.04, .0005, vary(.005, .5)), rng.uniform(.4, 1.6), rng.uniform(0, sec - .05)) for _ in range(snaps)]), n(sec))
def men(notes, sec, up, down, say='o', width=.09, air=.06):
    """A choir of low voices far off, each a little out of tune."""
    y = np.zeros((n(sec), 2))
    for m in notes:
        for k in range(3):
            f = hz(m + rng.uniform(-width, width)) * (1 + .004 * np.sin(2 * np.pi * rng.uniform(4, 5.4) * t(sec) + rng.uniform(0, 6))); x = voice(f, say, air) * swell(sec, up * rng.uniform(.8, 1.2), down); pan = rng.uniform(.2, .8); y += np.stack([x * np.sqrt(1 - pan), x * np.sqrt(pan)], 1)
    return y / (len(notes) * 3) ** .5
def both(x): return x if x.ndim == 2 else np.stack([x, x], 1)
def lay(*parts): return mix2([(both(x), g, s) for x, g, s in parts])
def mix2(parts):
    y = np.zeros((max(n(s) + len(x) for x, g, s in parts), 2))
    for x, g, s in parts: i = int(round(s * SR)); y[i:i + len(x)] += g * x
    return y
def dull(y, cut=3200): return np.stack([band(both(y)[:, i], None, cut, 1) for i in (0, 1)], 1)

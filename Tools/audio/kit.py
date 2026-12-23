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

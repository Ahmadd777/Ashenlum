"""Ears for somebody who has none.
python3 -I compare.py <folder or wavs...> [--only Name,Name] [--pic out.png] [--old]     table, one line a sound (mean of its takes)
Columns: share of energy in % in <120, 120-500, 500-1k, 1-2.5k, >2.5k Hz; lead = silence before the sound (ms, first 2 % of peak);
att = from there to 80 % of the peak of a 2 ms envelope (ms); -10 = s from the loudest 20 ms until 10 dB under it for good;
crest = peak/rms over the loud part (dB); flat = spectral flatness 100-8000 Hz (0 a tone, 1 white noise); loud = kit.loud;
spk = loudness with a laptop speaker's 180 Hz high-pass in front; same = likeness of the takes, mean (max): correlation of log
spectrograms minus the common mean shape, 1 is the same file; peak."""
import sys, glob, os, re
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, stft, fftconvolve
SR = 44100
BANDS = ((0, 120), (120, 500), (500, 1000), (1000, 2500), (2500, 22050))
def read(p):
    sr, x = wavfile.read(p); x = x.astype(float) / (32768 if x.dtype == np.int16 else 1)
    return (x[:, None] if x.ndim == 1 else x)
def bp(x, lo, hi, o=1): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def loud(m, spk=False):
    if spk: m = sosfilt(butter(2, 180, 'high', fs=SR, output='sos'), m)
    w = bp(m, 120, 9000) + .6 * bp(m, 1500, 9000); k = int(.4 * SR); p = fftconvolve(w ** 2, np.ones(k) / k)
    return 10 * np.log10(max(p.max(), 1e-9))
def shares(m):
    F = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); s = F.sum() + 1e-12
    return [100 * F[(f >= a) & (f < b)].sum() / s for a, b in BANDS]
def env(m, ms):
    k = max(1, int(ms * SR / 1000)); c = np.cumsum(np.r_[0, m ** 2]); return np.sqrt(np.maximum(0, (c[k:] - c[:-k]) / k)) if len(m) > k else np.array([np.sqrt((m ** 2).mean())])
def measure(x):
    m = x.mean(1); a = np.abs(m); pk = a.max() + 1e-9; on = int(np.argmax(a > .02 * pk))
    e = env(m[on:], 2); att = np.argmax(e >= .8 * e.max()) / SR * 1000
    e = env(m, 20); p = e.argmax(); over = np.nonzero(e[p:] > e[p] * 10 ** -.5)[0]; d = over[-1] / SR if len(over) else 0
    body = m[on:min(len(m), on + int(max(.05, d + .05) * SR))]; crest = 20 * np.log10(pk / (np.sqrt((body ** 2).mean()) + 1e-9))
    F = np.abs(np.fft.rfft(m * np.hanning(len(m)), 1 << 15 if len(m) < 1 << 15 else None)) ** 2; f = np.fft.rfftfreq(max(len(m), 1 << 15) if len(m) < 1 << 15 else len(m), 1 / SR)
    edges = np.geomspace(100, 8000, 40); P = np.array([F[(f >= l) & (f < h)].mean() for l, h in zip(edges, edges[1:])]) + 1e-15
    return dict(sh=shares(m), lead=on / SR * 1000, att=att, d=d, crest=crest, flat=np.exp(np.log(P).mean()) / P.mean(), loud=loud(m), spk=loud(m, True), peak=np.abs(x).max(), sec=len(m) / SR)
def picture(m, rows=48):
    f, t, z = stft(m, SR, nperseg=2048, noverlap=2048 - 441); P = np.abs(z) ** 2; e = np.geomspace(50, 9000, rows + 1)
    return np.stack([P[(f >= l * .98) & (f <= max(h, l + 24))].mean(0) for l, h in zip(e, e[1:])])
def alike(xs):
    """Pairs of takes, lined up at their starts, first 0.5 s."""
    S = []
    for x in xs[:12]:
        S.append(np.pad(x.mean(1)[:SR // 2], (0, max(0, SR // 2 - len(x)))))
    S = [10 * np.log10(picture(s) + 1e-9) for s in S]; S = [np.maximum(s, s.max() - 50) for s in S]
    # the shape any short sound has (falls with time, falls with pitch) is taken away first
    S = [s - s.mean(0, keepdims=True) - s.mean(1, keepdims=True) + s.mean() for s in S]
    c = [np.corrcoef(a.ravel(), b.ravel())[0, 1] for i, a in enumerate(S) for b in S[i + 1:]]
    return (np.mean(c), max(c)) if c else (float('nan'),) * 2
def groups(paths, only=None):
    fs = []
    for p in paths: fs += sorted(glob.glob(p + '/*.wav')) if os.path.isdir(p) else [p]
    g = {}
    for f in fs:
        n = re.sub(r'_\d+$', '', os.path.basename(f)[:-4])
        if only and n not in only: continue
        g.setdefault(n, []).append(f)
    return g
HEAD = f'{"":20}{"n":>3}{"sec":>6} |{"<120":>5}{"-500":>5}{"-1k":>5}{"-2.5k":>6}{">2.5k":>6} |{"lead":>5}{"att":>6}{"-10":>6}{"crest":>6}{"flat":>6} |{"loud":>6}{"spk":>6}{"peak":>6} | same(max)'
def line(name, files):
    xs = [read(f) for f in files]; M = [measure(x) for x in xs]; a = lambda k: np.mean([m[k] for m in M]); s = np.mean([m['sh'] for m in M], 0); sim = alike(xs)
    return f'{name:20}{len(xs):3}{a("sec"):6.2f} |' + ''.join(f'{v:{w}.0f}' for v, w in zip(s, (5, 5, 5, 6, 6))) + f' |{max(m["lead"] for m in M):5.1f}{a("att"):6.1f}{a("d"):6.2f}{a("crest"):6.1f}{a("flat"):6.2f} |{a("loud"):6.1f}{a("spk"):6.1f}{max(m["peak"] for m in M):6.2f} | {sim[0]:.2f}({sim[1]:.2f})'
def draw(sets, out, sec=1.2, cols=6):
    """sets: [(title, [files])]; log frequency 50-9000 Hz, 60 dB deep, each to its own peak."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    items = [(t, f) for t, fs in sets for f in fs]; rows = -(-len(items) // cols)
    fig, ax = plt.subplots(rows, cols, figsize=(cols * 3, rows * 2.3), squeeze=False)
    for a in ax.flat: a.axis('off')
    for a, (t, f) in zip(ax.flat, items):
        m = read(f).mean(1); m = np.pad(m, (0, max(0, int(sec * SR) - len(m))))[:int(sec * SR)]; P = 10 * np.log10(picture(m, 72) + 1e-12)
        a.axis('on'); a.imshow(P, origin='lower', aspect='auto', cmap='magma', vmin=P.max() - 60, vmax=P.max(), extent=(0, sec, 0, 72)); a.set_title(t + ' ' + os.path.basename(f)[:-4], fontsize=8)
        y = [72 * np.log(v / 50) / np.log(180) for v in (120, 500, 1000, 2500)]; a.set_yticks(y); a.set_yticklabels(['120', '500', '1k', '2.5k'], fontsize=6); a.tick_params(axis='x', labelsize=6)
    fig.tight_layout(); fig.savefig(out, dpi=75); plt.close(fig)
if __name__ == '__main__':
    a = sys.argv[1:]; only = pic = None
    if '--only' in a: i = a.index('--only'); only = a[i + 1].split(','); del a[i:i + 2]
    if '--pic' in a: i = a.index('--pic'); pic = a[i + 1]; del a[i:i + 2]
    print(HEAD); sets = []
    for p in a:
        if len(a) > 1: print('--', p)
        for n, f in groups([p], only).items(): print(line(n, f)); sets.append(('', f[:3]))
    if pic: draw(sets, pic)

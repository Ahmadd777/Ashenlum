# Ears for somebody who has none: balance, loudness over time, wrong notes, clicks. py -3 Tools/audio/check.py <folder> <picture>
import sys, glob, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import stft
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
files = sorted(glob.glob(sys.argv[1] + '/*.wav'))
few = len(files) < 30
rows = -(-len(files) // (3 if few else 9))
fig, ax = plt.subplots(rows, 3 if few else 9, figsize=(18, rows * (2.6 if few else 1.6)))
for a in ax.flat: a.axis('off')
for a, p in zip(ax.flat, files):
    sr, x = wavfile.read(p); x = x.astype(float) / 32768; m = x.mean(1) if x.ndim > 1 else x
    N = 8192 if few else 1024
    f, tt, z = stft(m, sr, nperseg=N, noverlap=N // 2 if few else N * 3 // 4); P = np.abs(z) ** 2; e = P.sum(1); tot = e.sum()
    share = [100 * e[(f >= lo) & (f < hi)].sum() / tot for lo, hi in ((0, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 22050))]
    name = os.path.basename(p)[:-4]; line = f'{name:15} low/body/mid/high/air ' + '/'.join(f'{s:3.0f}' for s in share)
    if few:
        k = (f > 110) & (f < 2000); pc = np.round(12 * np.log2(f[k] / 440) + 69).astype(int) % 12
        ch = np.array([e[k][pc == i].sum() for i in range(12)]); top = np.argsort(-ch); names = 'C C# D D# E F F# G G# A A# B'.split()
        parts = [20 * np.log10(np.sqrt((c ** 2).mean()) + 1e-6) for c in np.array_split(m[:-4 * sr], 8)]
        line += '  notes ' + ' '.join(f'{names[i]}{100 * ch[i] / ch.sum():.0f}' for i in top[:9]) + '  level ' + ' '.join(f'{d:.0f}' for d in parts)
    j = np.abs(np.diff(m)).max(); line += f'  jump {j:.2f} end {np.abs(x[-50:]).max():.3f}'
    if few or j > .5 or np.abs(x[-50:]).max() > .01: print(line)
    top = np.searchsorted(f, 9000); a.imshow(10 * np.log10(P[1:top] + 1e-12), aspect='auto', origin='lower', vmin=10 * np.log10(P.max()) - 65, extent=(0, len(m) / sr, 0, 9), cmap='magma'); a.set_title(f'{name} {len(m) / sr:.1f}s', fontsize=8)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=70)

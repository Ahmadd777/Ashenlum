"""What is in the cloned libraries, as numbers: python3 -I catalogue.py <root> <part of path>...  (reads only)"""
import sys, os, glob, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); warnings.filterwarnings('ignore')
from multiprocessing import Pool
import numpy as np
from scipy.io import wavfile
def one(p):
    try: sr, x = wavfile.read(p)
    except Exception as e: return f'BAD {p} {str(e)[:60]}'
    x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x; pk = np.abs(x).max() + 1e-9; on = np.argmax(np.abs(x) > .05 * pk); m = x[on:on + 2 * sr] / pk
    F = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / sr); s = F.sum(); k = int(.02 * sr); e = np.add.reduceat(m ** 2, np.arange(0, len(m), k)); p0 = e.argmax(); o = np.nonzero(e[p0:] > e[p0] / 10)[0]
    return ' '.join(f'{100 * F[(f >= a) & (f < b)].sum() / s:3.0f}' for a, b in ((0, 120), (120, 500), (500, 1000), (1000, 2500), (2500, 30000))) + f' | len {len(x) / sr:5.1f} lead {on / sr * 1000:5.0f}ms att {p0 * 20:4} d10 {o[-1] * .02:.2f} {sr} | {p}'
if __name__ == '__main__':
    fs = [f for f in sorted(glob.glob(sys.argv[1] + '/**/*.wav', recursive=True)) if any(q in f for q in sys.argv[2:])]
    with Pool(3) as P:
        for l in P.imap(one, fs, 4): print(l.replace(sys.argv[1] + '/', ''))

"""Long files: python3 -I longlook.py out.png file...   balance, how much of the time something happens, and a picture of the whole."""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare import *
def load(p):
    if p.endswith('.wav'): return read(p)
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fs = sys.argv[2:]; fig, ax = plt.subplots(len(fs), 1, figsize=(15, 2.5 * len(fs)), squeeze=False); print(f'{"":34} sec | <120 -250 -500  -1k -2.5k >2.5k |  loud   spk  peak | quiet..loud (10/90 %), events over floor')
    for a, p in zip(ax[:, 0], fs):
        x = load(p); m = x.mean(1); F = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); T = F.sum(); sh = [100 * F[(f >= l) & (f < h)].sum() / T for l, h in ((0, 120), (120, 250), (250, 500), (500, 1000), (1000, 2500), (2500, 22050))]
        e = np.sqrt(np.add.reduceat(m ** 2, np.arange(0, len(m), SR // 4)) / (SR // 4)); d = 20 * np.log10(e[4:-16] + 1e-9); fl = np.percentile(d, 50); on = d > fl + 5; ev = [round((i + 4) / 4, 1) for i in range(1, len(on)) if on[i] and not on[i - 1]]
        nm = '/'.join(p.split('/')[-2:]); print(f'{nm:34}{len(m) / SR:5.1f} |' + ''.join(f'{v:{w}.0f}' for v, w in zip(sh, (5, 5, 5, 5, 6, 6))) + f' |{loud(m):6.1f}{loud(m, True):6.1f}{np.abs(x).max():6.2f} | {np.percentile(d, 10) - fl:.0f}..{np.percentile(d, 90) - fl:+.0f} dB  {ev[:14]}')
        ft, t, z = stft(m, SR, nperseg=4096, noverlap=0); P = np.abs(z) ** 2; ed = np.geomspace(35, 9000, 73); Q = 10 * np.log10(np.stack([P[(ft >= l * .97) & (ft <= max(h, l + 12))].mean(0) for l, h in zip(ed, ed[1:])]) + 1e-14)
        a.imshow(Q, origin='lower', aspect='auto', cmap='magma', vmin=Q.max() - 60, vmax=Q.max(), extent=(0, len(m) / SR, 0, 72)); a.set_title(nm, fontsize=8); y = [72 * np.log(v / 35) / np.log(9000 / 35) for v in (60, 120, 250, 500, 1000, 2500)]; a.set_yticks(y); a.set_yticklabels(['60', '120', '250', '500', '1k', '2.5k'], fontsize=6)
    fig.tight_layout(); fig.savefig(sys.argv[1], dpi=70)

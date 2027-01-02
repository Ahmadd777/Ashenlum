# the fall with the game's own camera: the real frames, the old passage taken out, the new one put in.   -> fall_new.gif
import sys; sys.dont_write_bytecode = True
from PIL import ImageSequence; from shaft import *
N, O_ = (np.asarray(Image.open(p).convert('RGBA')).astype(int) for p in (f'{ART}/Town/throats/Emberfall_Town.png', SRC)); F = [f.convert('RGB') for f in ImageSequence.Iterator(Image.open('/root/real2/Docs/Studio/Test/real_screens_2/fall.gif'))]
Y = [None] * 8 + [-184, -117, -47, 11, 70, 124, 167, 214, 252, 295, 324, 379, 421, 456, 496, 530, 570, 597, 651, 678, 732, 772, 803, 838, 870, 911, 947, 952, 965]; out = []
for i, f in enumerate(F):
    a = np.asarray(f).astype(int).copy(); y0 = Y[i] if i < len(Y) else None
    x0 = {8: 42, 9: 59}.get(i, 64)
    if y0 is not None:
        o, n = (np.zeros((360, 640, 4), int) for _ in '12'); t = max(0, -y0); b = min(360, H_ - y0); o[t:b], n[t:b] = O_[y0 + t:y0 + b, x0:x0 + 640], N[y0 + t:y0 + b, x0:x0 + 640]; same = np.abs(a - o[..., :3]).sum(2) < 34; d = ~same & (o[..., 3] > 0); hero = nd.binary_fill_holes(nd.binary_closing(d[:, 262:318], np.ones((3, 3)), 2)); lb, k = nd.label(hero, np.ones((3, 3))); hero = np.isin(lb, 1 + np.flatnonzero(nd.sum(hero, lb, range(1, k + 1)) > 30)); hud = d.copy(); d = nd.binary_opening(d, np.ones((3, 3))); d[:, 262:318] = hero; d[330:, 580:] = hud[330:, 580:]; d[:34, :130] = hud[:34, :130]; m = (o[..., 3] > 0) & ~d; a[m] = n[m][:, :3]; z = m & (n[..., 3] == 0); a[z] = (11, 12, 17)
    out.append(Image.fromarray(a.astype('u1')))
if __name__ == '__main__':
    out[0].save(f'{ART}/fall_new.gif', save_all=True, append_images=out[1:], duration=100, loop=0)
    s = Image.new('RGB', (640 * 4, 360 * 4)); [s.paste(out[k], (j % 4 * 640, j // 4 * 360)) for j, k in enumerate([8, 9, 11, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36])]; s.resize((1920, 1080)).save('/tmp/s/g.png'); out[20].resize((1280, 720), 0).save('/tmp/s/g1.png')

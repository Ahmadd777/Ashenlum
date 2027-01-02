# Splinters of the pan: what flies when she lands in it and when she brakes. Colours of pan.png.   python3 weigher_straw.py -> Weigher/WeigherStraw.png, .json
import sys, json, os; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); import numpy as np; from PIL import Image, ImageDraw
W, H, PX, PY = 144, 72, 72, 66; C = [(240, 192, 112), (192, 135, 72), (138, 85, 48), (238, 226, 198), (58, 31, 26)]
def burst(n, seed, side, speed, high, T):               # side 0: both ways, 1: ahead only. T: ages in ms
    r = np.random.default_rng(seed); B = [(r.uniform(-1, 1) if not side else r.uniform(.25, 1), r.uniform(.45, 1), r.uniform(0, 6.3), r.uniform(-14, 14), int(r.integers(4, 10)), C[int(r.choice([0, 1, 3, 3, 4]))], r.uniform(.7, 1.2)) for _ in range(n)]; o = []
    for t in T:
        im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); u = t / 1000
        for vx, vy, a, w, l, c, life in B:
            if t > T[-1] * life: continue
            x = PX + (n * .6 if vx > 0 else -n * .6) * (not side) + vx * speed * u * (1 - .5 * u); y = PY - high * vy * 4.2 * u + 420 * u * u
            if y > PY: y = PY; a = 0; w = 0
            k = np.cos(a + w * u) * l / 2, np.sin(a + w * u) * l / 2; d.line((x - k[0], y - k[1], x + k[0], y + k[1]), fill=c + (255,), width=2 if t < 200 and l > 6 else 1)
        o.append(np.array(im))
    return o
SETS = dict(straw_land=(burst(44, 3, 0, 250, 60, (30, 75, 130, 195, 270, 350)), (40, 50, 60, 70, 80, 90)), straw_hop=(burst(22, 8, 0, 190, 40, (30, 75, 130, 195, 270)), (40, 50, 60, 70, 80)), straw_skid=(burst(18, 5, 1, 210, 26, (25, 65, 115, 175, 245)), (35, 45, 55, 65, 75)))
if __name__ == '__main__':
    N, A, MS = [], [], []
    for n, (a, ms) in SETS.items():
        for i, z in enumerate(a): N.append(f'{n}_{i}'); A.append(z); MS.append(ms[i])
    S = np.zeros((2 * H, 8 * W, 4), 'u1')
    for i, z in enumerate(A): S[i // 8 * H:i // 8 * H + H, i % 8 * W:i % 8 * W + W] = z
    Image.fromarray(S).save(f'{HERE}/Weigher/WeigherStraw.png', optimize=True); json.dump(dict(cw=W, ch=H, cols=8, px=PX, py=PY, names=N, ms=MS), open(f'{HERE}/Weigher/WeigherStraw.json', 'w')); print(len(N), 'pictures')

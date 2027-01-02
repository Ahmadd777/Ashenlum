# The empty wicker huts get a door nailed shut instead of the red curtain: a curtain says "come in" (كريم, round 4). Run after town.py of this folder.   python3 boarded.py
import os, numpy as np
from PIL import Image
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/Town/'
RED, RD, DARK, INK, W1, W2, W3, W4, W5 = [(168, 90, 88), (135, 67, 74), (67, 40, 43), (27, 15, 22), (116, 80, 63), (140, 99, 72), (168, 125, 87), (198, 154, 102), (220, 174, 108)]
for n in ('house_wicker', 'market'):
    a = np.array(Image.open(T + n + '.png').convert('RGBA')); is_ = lambda c: (a[..., :3] == c).all(2) & (a[..., 3] > 0)
    r = is_(RED); ys, xs = np.where(r)
    if not len(ys): print(n, 'is boarded already'); continue
    keep = ys < 231 if n == 'house_wicker' else ys < 999; ys, xs = ys[keep], xs[keep]; foot = ys.max(); cx = (xs.min() + xs.max()) // 2
    def put(x, y, c): a[y, x] = (*c, 255)
    top = foot - 28
    for y in range(top, foot + 1):
        for x in range(cx - 18, cx + 19):
            d = ((x - cx) / 17.5) ** 2 + ((y - (foot - 11)) / 17.5) ** 2
            if d > 1: 
                if tuple(a[y, x, :3]) in (RED, RD): put(x, y, W2 if x > cx else W3)
                elif tuple(a[y, x, :3]) in (W4, W5) and foot - 21 <= y <= foot - 19: put(x, y, W2)
                continue
            i = (x - cx + 17) // 7; seam = (x - cx + 17) % 7 == 6
            put(x, y, DARK if d > .84 or seam else (W2, W1, W2, W1, W2)[i] if y > top + 4 + (i * 5) % 3 else DARK)
    for (x0, y0, x1, y1) in ((-17, -17, 16, -7), (-16, -3, 17, -14)):     # two boards across, nailed
        for k in range(x1 - x0 + 1):
            x = cx + x0 + k; y = foot + round(y0 + (y1 - y0) * k / (x1 - x0)); [put(x, y + j, c) for j, c in ((0, W4), (1, W3), (2, W3), (3, DARK)) if y + j <= foot]
        for x, y in ((cx + x0 + 2, foot + y0 + 1 + (y1 > y0) * 1 - (y1 < y0)), (cx + x1 - 2, foot + y1 + 1 - (y1 > y0) + (y1 < y0))): put(x, y, INK)
    Image.fromarray(a).save(T + n + '.png'); print(n, cx, foot)

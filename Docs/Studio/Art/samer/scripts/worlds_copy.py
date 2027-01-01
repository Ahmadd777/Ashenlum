# noise(), copied from Tools/art/pixel/worlds.py so that no project script is imported. size() sets the paper.
import numpy as np
from scipy import ndimage as nd
W, H = 640, 360
def size(w, h): global W, H, xx, yy; W, H = w, h; yy, xx = np.mgrid[0:H, 0:W]
def noise(k, o=2, seed=0, w=None, h=None):
    w, h = w or W, h or H; r = np.random.default_rng(seed + k * 7); a = np.zeros((h, w)); t = 0; g = 1.
    for _ in range(o): z = r.random((h // k + 3, w // k + 3)); a += g * nd.zoom(z, k, order=1)[:h, :w]; t += g; g *= .5; k = max(2, k // 2)
    a /= t; return (a - a.min()) / np.ptp(a)
size(640, 360)

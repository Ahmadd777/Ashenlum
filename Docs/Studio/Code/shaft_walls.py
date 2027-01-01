# The middle of the passage from the first area to the town was plain black for over half a second of falling.
# This lets the rock of the passage run on upward through it, dimmer and colder towards the top. Only black dots are painted over.
#   py -3 Docs/Studio/Code/shaft_walls.py   (starts from Samer's picture, so it can be run again)
import numpy as np
from PIL import Image
from scipy import ndimage as nd
SRC, OUT = 'Docs/Studio/Art/samer/Town/throats/Emberfall_Town.png', 'Assets/Sprites/Pixel/Places/Throats/Emberfall_Town.png'
a = np.asarray(Image.open(SRC).convert('RGBA')).copy(); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; r = np.random.default_rng(4)
def clumps(k): z = nd.zoom(r.random((H // k + 3, W // k + 3)), k, order=1)[:H, :W]; return (z - z.min()) / (z.max() - z.min())
# Rock from both sides of the opening, turned and shifted, so that no piece is seen twice at the same height.
left, right = a[866:990, 0:304, :3], a[866:990, 464:768, :3]; rows = []
for i in range(6):
    l, g = (left, right) if i % 2 else (right[:, ::-1], left[:, ::-1])
    if i % 3 == 1: l, g = l[::-1], g[::-1]
    full = np.concatenate([l, g, l[:, :160]], 1); rows.append(np.roll(full, int(r.integers(0, W)), 1))
rock = np.concatenate(rows)[:H - 250].astype(float); rock = np.concatenate([np.zeros((H - len(rock), W, 3)), rock])
# Four steps of light with ragged edges and no smooth run, as everywhere in the picture.
n = .6 * clumps(24) + .4 * clumps(8); t = (yy - 250) / 520. + .22 * (n - .5); step = np.digitize(t, (.08, .34, .62)); dim = np.array([.0, .62, .78, .92])[step]
cold = np.array([[.8, 1., 1.25], [.8, 1., 1.25], [.9, 1., 1.1], [1., 1., 1.]])[step]
k = np.clip((770 - yy) / 90., 0, 1)                      # it has to meet his own edge
mid = 384 + k * (7 * np.sin(yy / 37.) + 4 * np.sin(yy / 13.)); half = 65 + k * (5 * np.sin(yy / 51. + 1) - 3); e = np.abs(xx - mid) - half
new = rock * dim[..., None] * cold; new[e < 0] = np.array([[7, 6, 10], [14, 13, 19], [21, 13, 20], [27, 13, 18]])[step][e < 0]
rim = (e >= 0) & (e < 2); new[rim] = np.array([[7, 6, 10], [52, 56, 66], [88, 60, 58], [122, 74, 58]])[step][rim]
night = (a[..., 3] > 0) & (a[..., :3].max(2) <= 12) & (yy > 250) & (yy < 850) & (step > 0)
a[night, :3] = np.clip(new[night], 0, 255).astype('u1')
# Small lamps people left on their way up: something passes him, so he sees how fast he falls.
for x, y in ((mid[420, 0] - half[420, 0] - 9, 420), (mid[560, 0] + half[560, 0] + 9, 560), (mid[690, 0] - half[690, 0] - 9, 690)):
    d = np.hypot(xx - x, yy - y) + 8 * (n - .5)
    for q, c in ((30, (66, 38, 34)), (18, (104, 56, 36))): m = (d < q) & night & (e >= 0); a[m, :3] = np.maximum(a[m, :3], np.array(c, 'u1'))
    for bw, bh, c in ((4, 6, (24, 12, 14)), (3, 4, (232, 138, 60)), (1.5, 2.5, (255, 220, 140))): m = (np.abs(xx - x) < bw) & (np.abs(yy - y) < bh); a[m] = (*c, 255)
Image.fromarray(a).save(OUT)

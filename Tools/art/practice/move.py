# Makes a drawn bird move. It is drawn once, in five layers, and the layers are bent over a skeleton. Drawing it anew for every
# picture would let every wrinkle jump; bent like this the skin stays the same skin.
import sys, os, numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(HERE, '../../../Temp/art/scavenger')
W, H, GY, PX, PY = 1500, 1010, 930, 260, 330            # the sheet, and the room added left and above it for what stretches out

def layers():
    os.makedirs(TMP, exist_ok=True); f = os.path.join(TMP, 'layers.npz')
    if not os.path.exists(f):
        import scavenger; np.savez_compressed(f, *[np.asarray(l, 'f4') for l in scavenger.draw(True)])
    z = np.load(f); return [np.pad(z[k], ((PY, 40), (PX, 60), (0, 0))) for k in z.files]

def dense(J, n=700):                                    # a smooth line through the joints, with its lengths
    J = np.array(J, 'f8'); d = np.r_[0, np.cumsum(np.hypot(*np.diff(J, axis=0).T))]
    from scipy.interpolate import PchipInterpolator as I
    t = np.linspace(0, d[-1], n); return np.stack([I(d, J[:, 0])(t), I(d, J[:, 1])(t)], 1), d / d[-1]

def frame(C):
    T = np.gradient(C, axis=0); T = nd.gaussian_filter1d(T, 9, axis=0, mode='nearest'); T /= np.hypot(*T.T)[:, None]; return T, np.stack([-T[:, 1], T[:, 0]], 1)

# Wraps a picture that hangs on the line A round the line B. Both lines have the same joints.
def bend(img, A, B, reach=260):
    from scipy.spatial import cKDTree
    A, ta = dense(A); B, tb = dense(B); Ta, Na = frame(A); Tb, Nb = frame(B); h, w = img.shape[:2]
    y0, y1 = int(max(0, B[:, 1].min() - reach)), int(min(h, B[:, 1].max() + reach)); x0, x1 = int(max(0, B[:, 0].min() - reach)), int(min(w, B[:, 0].max() + reach))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype('f8'); p = np.stack([xx.ravel(), yy.ravel()], 1); i = cKDTree(B).query(p)[1]
    v = p - B[i]; n = (v * Nb[i]).sum(1); a = (v * Tb[i]).sum(1)
    s = np.interp(i / (len(B) - 1), tb, ta) * (len(A) - 1)          # the same joint on the other line
    L = lambda Q: np.stack([np.interp(s, np.arange(len(A)), Q[:, k]) for k in (0, 1)], 1); q = L(A) + n[:, None] * L(Na) + a[:, None] * L(Ta)
    out = np.zeros_like(img)
    for k in range(4): out[y0:y1, x0:x1, k] = nd.map_coordinates(img[..., k], [q[:, 1], q[:, 0]], order=1).reshape(yy.shape)
    return out

def rigid(img, pivot, ang, to, wave=None):              # turned round a point, which itself goes somewhere else. wave: the far end turns more
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype('f4'); dx, dy = xx - to[0], yy - to[1]
    a = ang if wave is None else ang + wave * np.clip(np.hypot(dx, dy) / 600, 0, 1.2) ** 1.5
    c, s = np.cos(a), np.sin(a); q = [pivot[1] - s * dx + c * dy, pivot[0] + c * dx + s * dy]
    return np.dstack([nd.map_coordinates(img[..., k], q, order=1) for k in range(4)])

def over(a, b): return b + a * (1 - b[..., 3:])         # premultiplied, b on top
O = lambda x, y: np.array([x + PX, y + PY], 'f8')
rot = lambda v, a: np.array([v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a)])
HUB = O(940, 440)                                       # the middle of the body: everything hangs on it
NECK = [O(*p) for p in [(752, 372), (690, 404), (636, 452), (596, 512), (578, 578), (570, 644), (546, 704), (500, 750), (446, 776), (394, 788), (345, 800)]]
BACK = [O(1330, 610), O(1050, 470), O(840, 385)]; HA = .10
BEAK = [NECK[-1] + rot((-d, 0), HA) for d in (90, 200, 330)]
LEGS = [dict(hip=O(980, 500), heel=O(1106, 668), foot=O(1150, 908)), dict(hip=O(906, 480), heel=O(948, 700), foot=O(850, 922))]

def leg(img, L, hip, foot, toes=0.):
    a, b = np.hypot(*(L['heel'] - L['hip'])), np.hypot(*(L['foot'] - L['heel'])); d = foot - hip; r = min(np.hypot(*d), (a + b) * .995); u = d / np.hypot(*d); foot = hip + u * r
    c = (a * a - b * b + r * r) / (2 * r); k = np.sqrt(max(0, a * a - c * c)); heel = hip + u * c + np.array([u[1], -u[0]]) * k          # the heel always points back
    if heel[0] < (hip + u * c)[0]: heel = hip + u * c - np.array([u[1], -u[0]]) * k
    cut = L['foot'][1] - 34; yy = np.arange(img.shape[0], dtype='f4')[:, None, None]; m = np.clip((yy - cut) / 10, 0, 1)
    far = L['hip'] + (L['hip'] - L['heel']) * .5; ext = L['foot'] + (L['foot'] - L['heel']) * .1; e2 = foot + (foot - heel) * .1
    shin = bend(img * (1 - m), [far, L['hip'], L['heel'], L['foot'], ext], [hip + (hip - heel) * .5, hip, heel, foot, e2], 150)
    return over(shin, rigid(img * m, L['foot'], toes, foot))

# One pose. hub: how far the body moved; tilt: its nose down or up; neck: a turn for each of the ten bones; near, far: where the feet are
def pose(P, hub=(0, 0), tilt=0., neck=None, head=0., jaw=0., wing=0., near=(0, 0), far=(0, 0), toes=(0., 0.), white=0.):
    farf, farl, body, nearl, wingl = P; hb = HUB + np.array(hub); T = lambda p: hb + rot(np.array(p) - HUB, tilt)
    back = [T(p) for p in BACK]; n = [T(NECK[0])]; ang = tilt; neck = np.zeros(10) if neck is None else np.array(neck)
    for i in range(10): ang += neck[i]; n.append(n[-1] + rot(NECK[i + 1] - NECK[i], ang))
    hd = ang + head; beak = [n[-1] + rot(b - NECK[-1], hd) for b in BEAK]
    if jaw > 0:                                         # what lies under the mouth line swings down round the joint of the jaw
        h, w = body.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype('f4'); v = np.stack([xx - O(330, 0)[0], yy - O(0, 806)[1]]); u = (v[0] * np.cos(HA) + v[1] * np.sin(HA)) / 1.12; q = (-v[0] * np.sin(HA) + v[1] * np.cos(HA)) / 1.12
        line = np.interp(u, [-240, -216, -178, -90, -50], [40, 32, 25, 24, 27]); m = (np.clip((q - line) / 1.6 + .5, 0, 1) * (u < -52) * (u > -262) * (q < 75))[..., None]
        J = O(330, 806) + rot((-58 * 1.12, 22 * 1.12), HA); low = rigid(body * m, J, -jaw, J); body = body * (1 - m)
        gap = Image.new('L', (w, h)); pt = lambda a, b: tuple(O(330, 806) + rot((a * 1.12, b * 1.12), HA)); far_ = J + rot(np.array(pt(-150, 27)) - J, -jaw); ImageDraw.Draw(gap).polygon([tuple(J + (8, -4)), pt(-150, 22), tuple(far_), tuple(J + (4, 12))], fill=255)
        g = nd.gaussian_filter(np.asarray(gap, 'f4') / 255, 2)[..., None]; body = over(over(np.concatenate([g * np.array([.05, .02, .02]), g], 2).astype('f4'), low), body)
    A = BACK + NECK + BEAK; B = back + n + beak
    out = rigid(farf, HUB, tilt, hb, wing * .5); out = over(out, leg(farl, LEGS[0], T(LEGS[0]['hip']), LEGS[0]['foot'] + np.array(far), toes[1]))
    out = over(out, bend(body, A, B)); out = over(out, leg(nearl, LEGS[1], T(LEGS[1]['hip']), LEGS[1]['foot'] + np.array(near), toes[0]))
    out = over(out, rigid(wingl, HUB, tilt, hb, wing))
    return out if white == 0 else np.concatenate([out[..., :3] * (1 - white) + out[..., 3:] * white, out[..., 3:]], 2)

def walk(t):                                            # a slow stalker: the foot is laid down, the body slides over it, the head stays still a moment and then follows
    def foot(p):
        p %= 1.
        if p < .64: return (-95 + 190 * p / .64, 0), 0.
        q = (p - .64) / .36; s = q * q * (3 - 2 * q); return (95 - 190 * s, -74 * np.sin(np.pi * q) ** .8), -.55 * np.sin(np.pi * min(1, q * 1.25))
    (n, a), (f, b) = foot(t), foot(t + .5); w = 2 * np.pi * t; bob = np.cos(2 * w)
    k = np.array([.020, .025, .02, 0, -.02, -.03, -.03, -.01, .02, .02]) * 1.6 * np.sin(2 * w + .6)
    return dict(hub=(0, -7 * bob), tilt=.018 * np.sin(2 * w + .8), neck=k, head=-k.sum() * .8, wing=.05 * np.sin(2 * w - .9), near=n, far=f, toes=(a, b))

UP = np.array([.10, .16, .20, .22, .20, .12, -.02, -.10, -.14, -.14])        # the neck climbs out of its creeping line
def mix(a, b, t): return {k: np.array(a.get(k, np.zeros_like(np.array(b[k], 'f8'))), 'f8') * (1 - t) + np.array(b[k], 'f8') * t for k in b}
REST = dict(hub=(0, 0), tilt=0., neck=np.zeros(10), head=0., jaw=0., wing=0., near=(0, 0), far=(0, 0))
WARN = dict(hub=(46, 16), tilt=.10, neck=UP * 2.1, head=-.62, jaw=.52, wing=-.30, near=(0, 0), far=(0, 0))
BITE = dict(hub=(-104, 26), tilt=-.10, neck=np.array([.10, .16, .20, .20, .14, .02, -.14, -.22, -.20, -.12]) * 1.25, head=.0, jaw=.10, wing=.16, near=(-80, 0), far=(-84, 0))
HURT = dict(hub=(34, -4), tilt=.14, neck=UP * .9, head=.35, jaw=.34, wing=.22, near=(0, 0), far=(0, 0))
def lie(wave=0.):                                       # dead: chest on the ground, the neck thrown out flat, both legs folded back
    want = [np.pi - np.arctan2(*(NECK[i + 1] - NECK[i])[::-1]) for i in range(10)]; want = [(a + np.pi) % (2 * np.pi) - np.pi for a in want]
    want = np.array(want) + np.array([-.50, -.34, -.16, 0, .05, -.05, 0, .06, .04, 0]); t = -.80
    return dict(hub=(0, 306), tilt=t, neck=np.diff(np.r_[t, want]), head=-want[-1] - .06, jaw=.16, wing=.10, near=(395, -14), far=(170, -4), toes=(-.5, -.3))
CLIPS = dict(idle=[dict(REST, hub=(0, 5 * np.sin(k * np.pi / 2)), wing=.03 * np.sin(k * np.pi / 2 - .8), neck=UP * .06 * np.sin(k * np.pi / 2 - .5)) for k in range(4)],
             walk=[walk(k / 8) for k in range(8)],
             warn=[mix(REST, WARN, t) for t in (.35, .75, 1., 1.04)],
             bite=[mix(WARN, BITE, .72), dict(BITE, jaw=.0), mix(REST, BITE, .55)], hurt=[HURT], dead=[lie()])

# For the game: looking to the right, cut close, and for each picture where the point 1.2 units over the floor between the feet lies in it.
PPU, UP_ = 93., 1.2
def export(P, to, k=.4):
    os.makedirs(to, exist_ok=True); rows = []
    for n, c in CLIPS.items():
        for i, p in enumerate(c):
            a = np.clip(pose(P, **p), 0, 1); im = Image.fromarray((np.dstack([a[..., :3] / np.maximum(a[..., 3:], 1e-4), a[..., 3]]).clip(0, 1) * 255).astype('u1'), 'RGBA').convert('RGBa')
            im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS).convert('RGBA'); im.save(os.path.join(TMP, f'{n}_{i}.png')); x = im.width - (980 + PX) * k; y = (GY + PY) * k - UP_ * PPU
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT); al = np.asarray(im)[..., 3] > 6; lab, m = nd.label(al); big = np.bincount(lab.ravel())[1:]; al = np.isin(lab, 1 + np.nonzero(big > 40)[0])
            ys, xs = np.nonzero(al); b = (xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3); c_ = im.crop(b); c_.save(os.path.join(to, f'{n}_{i}.png'))
            rows.append(f'{n}_{i} {(x - b[0]) / c_.width:.5f} {1 - (y - b[1]) / c_.height:.5f}')
    open(os.path.join(HERE, '../Scavenger.txt'), 'w').write('\n'.join(rows)); print(len(rows), 'pictures')

if __name__ == '__main__':
    P = layers()
    if len(sys.argv) > 1: export(P, sys.argv[1])
    names = list(CLIPS); k = .4; fs = [f'{n}_{i}.png' for n in names for i in range(len(CLIPS[n]))]; ims = [Image.open(os.path.join(TMP, f)) for f in fs]; w, h = ims[0].size; c = 5
    sh = Image.new('RGB', (w * c, h * -(-len(ims) // c)), (74, 74, 78)); [sh.paste(im, (j % c * w, j // c * h), im) for j, im in enumerate(ims)]
    for j in range(-(-len(ims) // c)): ImageDraw.Draw(sh).line([(0, j * h + (GY + PY) * k), (w * c, j * h + (GY + PY) * k)], fill=(20, 20, 24), width=2)
    sh.save(os.path.join(TMP, 'sheet.png')); print(sh.size, len(ims))

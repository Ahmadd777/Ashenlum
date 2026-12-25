# The proof room: The First Hearth of Emberfall, x 44.2-84.2, y 1.2-23.7 (the view of Temp/tour/Emberfall_1.png). Same collision, new picture.
import sys; sys.path.insert(0, 'Tools/art/pixel')
from stage import *
import json
from PIL import ImageFont
B = Image.open; W, H, F = 640, 360, 299; X = lambda u: (u - 44.2) * 16; HX = int(X(63))
def back():
    a = np.zeros((H, W, 3), 'f4')
    for i in range(3):                                   # sky, far, mid of the region, as they stand today
        p = np.asarray(B(f'Assets/Sprites/Pixel/World/Emberfall/back_open_{i}.png').convert('RGBA')).astype('f4'); dx = (168, 170, 60)[i]; q = np.roll(p, -dx, 1)[46:46 + H, :W]; q = nd.median_filter(q, (11, 3, 1)) if i == 1 else q; k = q[..., 3:] / 255; a = a * (1 - k) + q[..., :3] * k
    yy, xx = np.mgrid[0:H, 0:W]; g = np.clip(1 - np.hypot(xx - 302, (yy - 104) * 1.1) / 300, 0, 1); g = np.round(g * 6) / 6; return a * (.66 + .30 * g)[..., None] * np.array([.97, 1., 1.03])     # the sky is brightest behind the great arch and lets the fire be the brightest thing
def room():
    s = Stage(W, H, 5); wall = s.box(0, 0, W, F); yy, xx = s.yy, s.xx
    n = s.noise(38, 3, 2); broken = yy < -16 + 215 * np.clip((xx - 336) / 236, 0, 1) ** .85 + np.round(30 * (n - .5) / 7) * 7; wall &= ~broken; bays = ((150, 236), (252, 352), (368, 454), (470, 556))
    for k, (a, b) in enumerate(bays): hole, d, _ = s.arch(a, b, (176, 150, 176, 184)[k], 1.15); wall &= ~(hole | s.box(a, (176, 150, 176, 184)[k], b, F))
    wall &= xx < 566; s.bricks(wall, 'wall', .27, seed=4)
    for k, (a, b) in enumerate(bays): s.ring(a, b, (176, 150, 176, 184)[k], keep=wall | (s.k < 0) & ~broken, base=.40)
    low = s.box(150, F - 30, 236, F) | s.box(368, F - 26, 454, F) & (yy > F - 26 + np.where(np.abs(xx - 411) < 24, 0, 12 * s.noise(9, 1, 3))); s.bricks(low, 'wall', .24, 13, 6, .4, 9); s.add(low & ~np.roll(low, 1, 0), .20)      # a wall as high as his chest closes two of the bays
    for x, y, t in ((143, 168, 1), (244, 142, 1), (360, 142, 1), (462, 168, 1), (562, 214, 0)): s.column(x, y, F - 3, 15, base=.40, top=bool(t))
    s.mourner(193, F - 30, 62, 1); s.mourner(411, F - 26, 62, -1)
    for x, y0, y1 in ((208, 0, 74), (338, 0, 52), (428, 0, 96)): s.chain(x, y0, y1); s.cage(x, y1 + 4, full=x != 338)
    ban = s.poly([(352, 172), (369, 172), (369, 232), (365, 224), (361, 240), (357, 226), (352, 234)]); s.put(ban, 'cloth', np.where(xx < 357, .56, np.where(xx < 364, .44, .30))); s.add(ban & (yy < 175), .14); s.put(s.box(349, 170, 373, 172), 'iron', .5)
    left = s.box(0, 0, 141, 123); left &= ~((yy > 104 + 14 * s.noise(13, 2, 6)) | (xx > 134 + 6 * s.noise(9, 1, 6))); s.mass(left, .20)
    side = s.box(0, 118, 40, F); hole, d, _ = s.arch(-46, 34, 196, 1.15); side &= ~(hole | s.box(-46, 196, 34, F)); s.bricks(side, 'wall', .22, seed=8); s.ring(-46, 34, 196, base=.32); s.column(40, 190, F - 3, 13, base=.32)
    s.floor(0, W, F, drop=90); s.rubble(566, F - 1, 9, 40, 'wall', 2); s.rubble(462, F - 2, 5, 18, 'wall', 5); s.rubble(108, F - 1, 6, 22, 'wall', 7)
    for x, w in ((566, 34), (300, 40), (128, 20), (420, 22)): ash = (yy < F + 3) & (yy > F - 5 * np.clip(1 - ((xx - x) / w) ** 2, 0, 1) + 1) & (np.abs(xx - x) < w); s.put(ash, 'slab', .60)
    tree = [(612, 306), (604, 262), (609, 214), (598, 168), (603, 120), (590, 78)]; s.limb(tree, 11, 3, 'root', .30, .0, 3, 6)
    for pts, a in (([(606, 208), (582, 186), (560, 182), (536, 164)], 4), ([(600, 160), (622, 138), (630, 110)], 4), ([(602, 128), (578, 108), (570, 84), (548, 70)], 3), ([(612, 292), (586, 300), (560, 302)], 5), ([(612, 290), (640, 304)], 6)): s.limb(pts, a, 1, 'root', .30, .0, 5, a + len(pts))
    q = s.k == NAMES.index('root'); s.add(q & ~np.roll(q, 2, 1), .24); s.add(q & ~np.roll(q, -3, 1), -.14); s.add(q & (s.noise(5, 1, 7) > .8), -.08)
    for x, h in ((84, 5), (90, 9), (96, 7), (101, 4), (107, 6)): c = s.box(x, F - 5 - h, x + 3, F - 4); s.put(c, 'slab', .80); s.add(c & (xx == x + 2), -.2); s.put(s.box(x + 1, F - 7 - h, x + 2, F - 5 - h), 'iron', .3)
    s.put(s.box(78, F - 5, 114, F - 1), 'slab', .42); s.add(s.box(78, F - 5, 114, F - 4), .22)
    sun = pool(s, 330, 118, 250, 1.) ; can = pool(s, 96, F - 16, 78, 1.1); fire = pool(s, HX, F - 26, 205, 1.12); near = pool(s, HX, F - 16, 92); edge = np.minimum(np.clip(np.minimum(xx, W - xx) / 130, 0, 1), np.clip((yy + 60) / 150, 0, 1)); light = .52 + .24 * edge + .62 * can + .42 * sun * (yy < F - 20) + .92 * fire ** 1.25 + .55 * near; light = np.round(light * 9) / 9
    return s, light, np.maximum(fire * 1.25, can)
def front():
    s = Stage(W, H, 9); s.limb([(-10, 10), (60, 4), (150, 14), (235, -8)], 22, 5, twigs=8, seed=1); s.limb([(-14, 40), (2, 150), (-6, 250), (6, 372)], 20, 14, twigs=5, seed=2); s.limb([(650, -8), (560, 8), (490, 0), (440, -12)], 22, 3, twigs=10, seed=4); s.limb([(654, 30), (640, 130), (650, 240), (640, 372)], 12, 17, twigs=5, seed=5)
    for x, a, b in ((40, 74, 22), (-4, 60, 40), (600, 70, 22), (650, 46, 40), (330, 130, 7)): m = (((s.xx - x) / a) ** 2 + ((s.yy - 366) / b) ** 2 + .5 * (s.noise(9, 2, 4) - .5)) < 1; s.put(m, 'front', .30); s.add(m & ~np.roll(m, 1, 0), .22)
    r = s.r
    for x in list(range(8, 130, 5)) + list(range(510, 640, 5)):        # dead grass in clumps, bent by one wind
        h = r.uniform(6, 30) * (.4 + s.noise(40, 1, 2)[0, x]); y = 352 - 16 * np.exp(-((x - (10 if x < 300 else 640)) / 60.) ** 2); s.put(s.line([(x, y), (x + 2, y - h * .5), (x + 7, y - h)]), 'front', .38)
    return s.done(np.ones((H, W)))
def fig(path, rect=None): a = B(path).convert('RGBA'); return a.crop(rect) if rect else a
def paste(im, a, x, y): im.paste(a, (int(x), int(y)), a)
def shade(im, x, y, w, k=.42):                           # the black oval under whoever stands there
    a = np.asarray(im).astype('f4').copy(); yy, xx = np.mgrid[0:H, 0:W]; m = ((xx - x) / w) ** 2 + ((yy - y) / 2.6) ** 2 < 1; a[m] *= k; return Image.fromarray(a.astype('u1'))
def small(a, k, n=20):                                   # stands in until the figures are drawn at their own size
    w, h = max(1, round(a.width * k)), max(1, round(a.height * k)); q = a.convert('RGBa').resize((w, h), Image.BOX).convert('RGBA'); al = np.asarray(q)[..., 3] > 120; c = np.asarray(q.convert('RGB').quantize(n, dither=0).convert('RGB')); return Image.fromarray(np.dstack([c, al * 255]).astype('u1'))
def cut(im): b = im.getbbox(); return im.crop(b)
def flame(im, x, y, k=0):                                # the fire in the bowl, in flat pieces
    p = 'Assets/Sprites/Pixel/Things/One/fire_%d.png' % k; q = cut(fig(p)); paste(im, q, x - q.width // 2, y - q.height); return q.size
if __name__ == '__main__':
    import small as sm
    k = float(sys.argv[1]) if len(sys.argv) > 1 else .72; a = back(); s, l, w = room(); c, on = s.done(l, w); a[on] = c[on]; im = Image.fromarray(np.clip(a, 0, 255).astype('u1')); im.save('Temp/shots/hr_room.png')
    one = 'Assets/Sprites/Pixel/Things/One/'; he = small(cut(fig(one + 'hearth_9.png')), k, 9); print('fire', flame(im, HX, F - 8)); paste(im, he, HX - he.width // 2, F + 2 - he.height)
    def stand(im, name, x, turn=False):
        q = sm.rgba(*sm.FIG[name]); q = q.transpose(Image.FLIP_LEFT_RIGHT) if turn else q; im = shade(im, x, F + 1, q.width * .42, .36); paste(im, q, x - q.width // 2, F + 2 - q.height); return im
    im = stand(im, 'Idle', 404); im = stand(im, 'Kiwi', 516, True)
    fc, fo = front(); b = np.asarray(im).copy(); b[fo] = fc[fo]; Image.fromarray(b).save('Temp/shots/hr_640.png'); Image.fromarray(b).resize((1920, 1080), 0).save('Temp/shots/hr.png')
    old = Image.open('Temp/tour/Emberfall_1.png').convert('RGB').resize((1280, 720), 0); new = Image.fromarray(b).resize((1280, 720), 0); f = ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', 40); o = Image.new('RGB', (1280, 1580), (8, 8, 12)); d = ImageDraw.Draw(o)
    for i, (t, q) in enumerate((('BEFORE', old), ('AFTER', new))): d.text((24, i * 790 + 10), t, font=f, fill=(222, 208, 168)); o.paste(q, (0, i * 790 + 66))
    o.save('Temp/shots/before_after.png')

# The way out of a region: what one sees of the next one, the haze he walks into, and the stone raven that watches the border.   py -3 doors.py
#   -> Assets/Resources/Door/View<Region>.png (the end of the room is 24 units from the left), Haze, Rise, Eye, Watcher<Region>, WatcherLow<Region>. Hung up by DoorSign.cs.
from things import *
OUTD = 'Assets/Resources/Door'; NAMES = 'Emberfall Start Right Mire CinderWorks Spires DimArchive MirrorLake Ascent Finish'.split(); VW, VH, EDGE = 608, 256, 384
AT = dict(Emberfall=(1, 40), Start=(300, 60), Right=(120, 60), Mire=(60, 70), CinderWorks=(200, 70), Spires=(100, 70), DimArchive=(60, 60), MirrorLake=(40, 70), Ascent=(100, 60), Finish=(0, 60))
def curtain(seed, steps, x0, dx, amp=16):                # flat steps of light with ragged edges
    r = np.random.default_rng(seed); n = noise(VH, VW, 22, r) * .7 + noise(VH, VW, 6, r) * .3; x = np.arange(VW)[None] + (n - .5) * 2 * amp + (np.arange(VH)[:, None] - VH / 2) * .12; o = np.zeros((VH, VW))
    for i, a in enumerate(steps): o = np.where(x < x0 + dx * (i + 1), np.maximum(o, a), o)
    return o
def view(name):
    b = json.load(open(f'Tools/art/pixel/world_{name}.json'))['back']; o = Image.new('RGBA', (VW, VH)); dx, dy = AT[name]
    for k, s in enumerate(q for q in b if q['set'] == 'open'):
        p = Image.open(f"Assets/Sprites/Pixel/World/{name}/{s['name']}.png").convert('RGBA'); x = -((dx * (k + 1)) % p.width)
        while x < VW: o.alpha_composite(p.crop((0, dy + 60, p.width, dy + 60 + VH)), (max(x, 0), 0), (max(0, -x), 0)); x += p.width
    a = np.asarray(o).astype('f4'); fog = np.array(themes.of(name)['fog'], 'f4'); lo = np.clip((np.arange(VH) - VH + 70) / 70, 0, 1)[:, None, None]; lo = np.round(lo * 4) / 4 * .55; c = a[..., :3] * (1 - lo) + fog * lo; c = c * .86 + 255 * .14 * (fog / 255) ** .5
    al = curtain(5, (.98, .72, .46, .22), EDGE - 48, 26); yy, xx = np.mgrid[0:VH, 0:VW]                        # shafts of light that reach into the room
    for x, w, k in ((330, 26, .20), (392, 15, .16), (440, 34, .13)): q = xx - yy * .62 - x + 60; al = np.where((q > 0) & (q < w) & (al < .5) & (xx < 590 - yy * .1), np.maximum(al, al * .5 + k), al)
    q = al < .22; c[q] = np.minimum(255, fog * 1.15 + 20); return np.dstack([np.clip(np.round(c), 0, 255), np.round(al * 255)]).astype('u1')
def watcher(k):                                          # it leans over the way and looks at whoever comes
    d = Dots(int(118 * k), int(152 * k)); P = lambda *p: [(x * k, y * k) for x, y in p]; F = lambda pts, e, **m: d.flat(P(*pts), 'stone', e * k, **m); B = lambda a, b, r, q, **m: d.bone(*P(a, b), r * k, q * k, 'stone', **m)
    F([(20, 152), (25, 136), (91, 136), (96, 152)], 4, amb=.16); F([(28, 136), (31, 126), (85, 126), (88, 136)], 3, amb=.24)
    F([(40, 96), (52, 104), (40, 128), (22, 146), (14, 146), (26, 118)], 4, amb=0, add=-.08); B((58, 58), (54, 100), 19, 15, amb=.06)
    for q in (52, 68): B((q, 108), (q + 1, 122), 3.4, 2.6, amb=.04); [B((q + 1, 122), (q + 1 + j, 127), 2., 1.4, amb=.14) for j in (-7, 1, 8)]
    d.tube(P((56, 60), (61, 46), (70, 36), (78, 32)), [19 * k, 15 * k, 12 * k, 10 * k], 'stone', amb=.08)
    for i in range(6): a = v2(66 - i * 5.4, 22 + i * 6.6); F([tuple(a), tuple(a + v2(-19 + i, -7 + i * 2.4)), tuple(a + v2(3, 9))], 1.6, amb=.12, add=-.03 * i)
    for i in range(9):                                   # the wing: a cloak of long stone feathers
        u = i / 8; o = v2(48 + 16 * u, 50 + 7 * u); e = v2(24 + 38 * u, 138 - 26 * u); m = (o + e) / 2 + v2(-9 + 7 * u, -2); w = 6.4 - 1.4 * u; F([tuple(o), tuple(m - v2(w, 0)), tuple(e - v2(w * .7, 7)), tuple(e), tuple(e + v2(w * .8, -9)), tuple(m + v2(w, 0)), tuple(o + v2(6, 3))], 2.2, amb=.13, add=-.02 * i, shade=.2); d.crease(P(tuple(o), tuple(m), tuple(e)), .7, -.2)
    for i in range(5): u = i / 4; o = v2(43 + 20 * u, 46 + 5 * u); F([tuple(o - v2(4, 0)), tuple(o + v2(-7 + 2 * u, 20)), tuple(o + v2(-1, 27)), tuple(o + v2(5, 18)), tuple(o + v2(6, 2))], 2., amb=.2, add=-.03 * i)
    B((76, 31), (84, 33), 10.5, 9, amb=.12); F([(88, 26), (99, 30), (108, 40), (110, 54), (104, 58), (101, 48), (92, 43), (86, 42)], 3, amb=.16); d.crease(P((88, 39), (98, 42), (104, 52)), .8, -.3); F([(70, 21), (84, 21), (94, 28), (92, 31), (80, 28), (70, 27)], 2, amb=.26); B((85, 32), (85, 32), 2.6, 2.6, amb=0, add=-.5)
    for a in (((60, 66), (66, 78), (61, 88), (67, 99)), ((33, 140), (40, 146), (38, 152)), ((78, 24), (73, 32), (76, 40))): d.crease(P(*a), .8, -.32)
    return d.done()
def lit(T): q = np.array(T['rock'], 'f4'); return np.clip(q[1:7] * 1.22 + 8, 0, 255).astype('u1')
if __name__ == '__main__':
    os.makedirs(OUTD, exist_ok=True); save = lambda a, n: Image.fromarray(a).save(f'{OUTD}/{n}.png', optimize=True); big, low = watcher(1.), watcher(.66)
    for n in NAMES: T = themes.of(n); save(view(n), 'View' + n); save(tint(big, stone=lit(T)), 'Watcher' + n); save(tint(low, stone=lit(T)), 'WatcherLow' + n); print(n, flush=True)
    white = lambda al: np.dstack([np.full((*al.shape, 3), 255), np.round(al * 255)]).astype('u1'); save(white(curtain(9, (.62, .42, .2), EDGE - 130, 34)), 'Haze')
    r = np.random.default_rng(4); n = noise(160, 128, 14, r); y = np.arange(160)[:, None] + (n - .5) * 26; save(white(np.select([y > 128, y > 92, y > 54, y > 18], [.7, .46, .26, .12], 0)), 'Rise')
    yy, xx = np.mgrid[0:25, 0:25] - 12; q = np.hypot(xx, yy); save(white(np.select([(abs(xx) < 1.5) & (abs(yy) < 3.4), q < 3.6, q < 7.4, q < 11.6], [1., .8, .34, .14], 0)), 'Eye')
    o = Image.new('RGB', (VW * 3 + 20, 4 * (VH + 6) + 160), (60, 60, 70)); [o.paste(Image.open(f'{OUTD}/View{n}.png'), ((i % 3) * (VW + 6), i // 3 * (VH + 6)), Image.open(f'{OUTD}/View{n}.png')) for i, n in enumerate(NAMES)]; [o.paste(Image.open(f'{OUTD}/Watcher{n}.png'), (i * 124, 4 * (VH + 6)), Image.open(f'{OUTD}/Watcher{n}.png')) for i, n in enumerate(NAMES)]; o.save('Temp/shots/doors.png')

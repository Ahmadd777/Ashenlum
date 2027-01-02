from burnhit import *
ROOT = '/root/ash'; A = f'{ROOT}/Docs/Studio/Art/dima'
def items(n, png, js): I = Image.open(png).convert('RGBA'); return {i['name']: (I.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])), i.get('px', .5), i.get('py', .5)) for i in json.load(open(js))['items']}
PX = f'{ROOT}/Assets/Resources/Pixel/'; JS = f'{ROOT}/Tools/art/pixel/'; HERO = items('', PX + 'Hero.png', JS + 'Hero.json'); HOT = items('', PX + 'HeroHot.png', JS + 'HeroHot.json'); HIT = items('', PX + 'Hit.png', JS + 'Hit.json')
SJ = json.load(open(A + '/Scavenger.json')); SI = Image.open(A + '/Scavenger.png').convert('RGBA'); foe = lambda n: (lambda i: SI.crop((i % 6 * 76, i // 6 * 56, i % 6 * 76 + 76, i // 6 * 56 + 56)))(SJ['names'].index(n)).transpose(0)
def at(v, it, x, y): im, px, py = it; v.paste(im, (round(x - im.width * px), round(y - im.height * (1 - py))), im)      # py from below
def on(v, a, mark, x, y): q = Image.fromarray(a); v.paste(q, (x - mark[0], y - mark[1]), q)
F = np.array(Image.open('/root/tg/tongue/br_000.png').convert('RGB').resize((640, 360), 0)); TONG = F[283:302, 364:430].copy(); tm = np.min([np.abs(TONG.astype(int) - np.array(C[c][:3])).sum(2) for c in 'royW'], 0) < 24; tm[:, :1] = 0
TONGUE = np.zeros(TONG.shape[:2] + (4,), 'u1'); TONGUE[tm, :3] = TONG[tm]; TONGUE[tm, 3] = 255
q_ = F[245:306, 446:487]; F[245:306, 285:446] = np.concatenate([q_, q_[:, ::-1]] * 2, 1)[:, :161]; FOREST = Image.fromarray(F)
K = Image.open('/root/real4/Docs/Studio/Test/real_screens_4/k_3.png').convert('RGB').resize((640, 360), 0); k = np.array(K); k[225:242, 448:520] = k[225:242, 448:520]; TOWN = Image.fromarray(k)
WH = lambda im: (lambda a: (a.__setitem__((a[..., 3] > 0, slice(0, 3)), 253), Image.fromarray(a))[1])(np.array(im))
def shot(bg, kind, step, flash=False, hero=3, age=0, x=340, y=305, hurt=True):       # kind: 0 plain, 1 burning blade, 2 tongue; step: picture of the burst; age: ms since the blow
    v = bg.copy(); gap = 46 if kind < 2 else 88; fx = x + gap + (6 if age > 120 else 0); im = foe('hurt_0' if hurt and age > 80 else 'idle_0'); im = WH(im) if flash else im; v.paste(im, (fx - (76 - 26), y - 53), im)
    H_ = HERO if kind == 0 else {**HERO, **HOT}; at(v, H_[f'strike_{hero}'], x, y - H_[f'strike_{hero}'][0].height * 0 - 11)
    if kind == 2 and age < 130: q = Image.fromarray(TONGUE); v.paste(q, (x + 30, y - 22), q)
    hx_, hy_ = fx - 12, y - 16
    if kind and 90 < age < 1000: a = (age - 90) // 80; n = f'onfoe_{a % 4}' if age < 760 else f'onfoe_end_{min((age - 760) // 80, 1)}' if age < 920 else None; n and (on(v, O[n], (15, 19), fx - 5, y - 15), kind == 1 and on(v, O[n if 'end' in n else f'onfoe_{(a + 2) % 4}'], (15, 19), fx + 9, y - 19))
    if kind == 0 and step < 4: im, px, py = HIT[f'hit_{step}']; v.paste(im, (round(hx_ - im.width * px), round(hy_ - im.height * (1 - py))), im)
    if kind == 1 and step < 6: on(v, B[f'burst_{step}'], (20, 30), hx_, hy_)
    if kind == 2 and step < 4: on(v, T[f'burst_small_{step}'], (9, 13), hx_, hy_)
    return v
SC = ((FOREST, 340, 305, (300, 236, 460, 316)), (TOWN, 428, 241, (388, 172, 548, 252)))
def look():
    o = Image.new('RGB', (1446, 1520), (14, 12, 16))
    for r, (bg, x, y, b) in enumerate(SC):
        for c in range(3): o.paste(shot(bg, c, 1, age=60, x=x, y=y).crop((b[0] - 230, b[1] - 130, b[0] + 250, b[1] + 100)), (c * 483, r * 760)); o.paste(shot(bg, c, 1, age=60, x=x, y=y).crop(b).resize((480, 240), 0), (c * 483, r * 760 + 233)); o.paste(shot(bg, c, 3, age=200, hero=5, x=x, y=y).crop(b).resize((480, 240), 0), (c * 483, r * 760 + 476))
    o.save(f'{D}/look.png')
    for n, S, k in (('burst', B, 4), ('burst_small', T, 6), ('onfoe', O, 6)):
        a = Image.fromarray(np.concatenate(list(S.values()), 1)); w, h = a.size; o = Image.new('RGB', (w, h * 2), (162, 163, 139)); o.paste((206, 120, 50), (0, h, w, h * 2)); o.paste(a, (0, 0), a); o.paste(a, (0, h), a); o.resize((w * k, h * 2 * k), 0).save(f'{D}/{n}_look.png')
def film():
    fr = []
    for t in range(0, 1400, 20):
        o = Image.new('RGB', (966, 486), (14, 12, 16))
        for r, (bg, x, y, b) in enumerate(SC):
            for c in range(3):
                u = t - 160; e = u - (80 if c < 2 else 30)          # the blow falls at 160 ms; the picture stands still for the pause
                if u < 0: v = shot(bg, 0 if c == 0 else 1, 99, hero=0 if t < 80 else 1, x=x, y=y) if c < 2 else shot(bg, 2, 99, hero=0 if t < 80 else 1, age=999, x=x, y=y, hurt=False)
                else: v = shot(bg, c, 0 if e < 0 else 1 + e // 50, flash=u < 80, hero=2 if e < 0 else min(3 + e // 60, 6), age=max(0, u), x=x, y=y)
                o.paste(v.crop(b).resize((320, 160), 0) if 0 else v.crop(b).resize((320, 240), 0) if 0 else v.crop(b).resize((320, 160), 0), (c * 323, r * 243 + 40))
        fr.append(o)
    fr[0].save(f'{D}/burnhit.gif', save_all=True, append_images=fr[1:], duration=20, loop=0); return fr
if __name__ == '__main__': look(); fr = film(); o = Image.new('RGB', (1932, 1944)); [o.paste(fr[i], (k % 2 * 966, k // 2 * 486)) for k, i in enumerate((6, 9, 13, 15, 19, 30, 46, 52))]; o.save('/tmp/bf.png')

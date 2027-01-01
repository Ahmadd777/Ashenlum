from view import *; from PIL import ImageDraw, ImageFont
import colorsys
V = [('Emberfall: at the hearth', ember, dict(eye=(64, 12.75), hero=(61.5, 5))), ('Emberfall: the bough', ember, dict(eye=(111, 5), hero=(121, -1))), ('Town: top of the lift', town3, dict(eye=(79.6, 39.8), hero=(78.6, 36))), ('upper fire', town3, dict(eye=(63.6, 39.85), hero=(64.2, 36))), ('long deck', town3, dict(eye=(96, 37.85), hero=(95, 34))), ('pot house', town3, dict(eye=(113, 40.35), hero=(112, 36.5))), ('hall fire', town3, dict(eye=(109, 64.85), hero=(108, 61))), ('last hall', town3, dict(eye=(182, 64.85), hero=(181, 61)))]
def spot(f, q): e = q['eye']; p = next(p for p in story('Emberfall' if f is ember else 'Town') if 'king_light' in p['file']); c, k, n = p['centre'], p['follow'], p['anchor']; return tuple(round(v) for v in (320 + 16 * (c[0] + k[0] * (e[0] - n[0]) - e[0]), 180 - 16 * (c[1] + k[1] * (e[1] - n[1]) - e[1])))
def measure(f, q):
    a = np.asarray(f(True, **q)).astype(float); b = np.asarray(f(True, **q, light=False)).astype(float); x, y = spot(f, q); yy, xx = np.mgrid[:360, :640]; r = np.hypot(xx - x, yy - y); near = (r < 9); far = (r > 14) & (r < 60) & ~(a != b).any(2); L = lambda p: p @ [.299, .587, .114] / 2.55; S = lambda p: (p.max(-1) - p.min(-1)) / 2.55
    seen = (a != b).any(2); sheet = b[(r < 26)]; return dict(at=(x, y), light=round(L(a[near]).max()), colour=round(S(a[near]).max()), round_it_light=round(L(a[far]).max()), round_it_colour=round(S(a[far]).max()), sky=round(float(np.median(L(a[far])))), dots_seen=int(seen[near].sum()))
def hands(n, ex):                                        # a real screenshot of the game with the old sky: the light goes only where sky is
    i = Image.open(f'{ROOT}/Temp/hands/{n}.png').convert('RGB').crop((0, 240, 1280, 960)).resize((640, 360), 0); v = i.convert('RGBA'); q = dict(next(p for p in story('Emberfall') if 'king_light' in p['file'])); put_story(v, q, (ex, 12.75)); a = np.asarray(i).astype(float); sky = (a @ [.299, .587, .114]) > 88; o = np.asarray(v.convert('RGB')).copy(); o[~sky] = a[~sky]; return Image.fromarray(o)
if __name__ == '__main__':
    ims = []
    for n, f, q in V: print(n, measure(f, q)); ims.append((n, f(True, **q)))
    for n, f, q in V[:2]: ims.append((n + ', OLD sky', f(False, **q)))
    ims += [('REAL screenshot 004, old sky, eye 60: still behind the arch', hands('004', 60)), ('REAL screenshot 005, old sky, eye about 157', hands('005', 157))]
    F = ImageFont.load_default(20); o = Image.new('RGB', (3 * 1292, 4 * 732), (10, 10, 14)); ph = Image.new('RGB', (4 * 326, 3 * 186), (10, 10, 14))
    for k, (n, i) in enumerate(ims):
        b = i.resize((1280, 720), 0); d = ImageDraw.Draw(b); d.rectangle([8, 684, 24 + d.textlength(n, F), 712], fill=(10, 10, 14)); d.text((16, 686), n, fill=(230, 225, 200), font=F); o.paste(b, (k % 3 * 1292, k // 3 * 732)); ph.paste(i.resize((320, 180), Image.LANCZOS), (k % 4 * 326, k // 4 * 186))
    o.save(f'{STORY}look_light.png', optimize=True); ph.save(f'{STORY}look_light_phone.png', optimize=True)

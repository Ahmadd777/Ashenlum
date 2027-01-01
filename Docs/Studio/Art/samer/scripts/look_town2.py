# before_after_town.png (four views), look_first_step.png, and the check of every new picture against the old one.   python3 look_town2.py
import glob; from view import *; import view; from PIL import ImageDraw, ImageFont
F = ImageFont.load_default(20); THROAT = {1: f'{ART}/Town/throats/', 0: f'{ROOT}/Assets/Sprites/Pixel/Places/Throats/'}
def tag(i, n): i = i.resize((i.width * 2, i.height * 2), 0); d = ImageDraw.Draw(i); d.rectangle([8, 8, 24 + d.textlength(n, F), 36], fill=(10, 10, 14)); d.text((16, 10), n, fill=(230, 225, 200), font=F); return i
def shaft(new, eye, hero):                               # the end of the passage lies over the top of the branch
    v = town3(new, eye, hero).convert('RGBA'); t = load(THROAT[new] + 'Emberfall_Town.png'); a = np.asarray(t).copy(); a[round((129 - 72) * D):] = 0; at(v, Image.fromarray(a), eye, 16.5 - 24, 98 - 31); return v.convert('RGB')
def before(**q):
    old = view.story; view.story = lambda sc: [] if sc == 'Town' else old(sc)
    try: return town3(False, **q)
    finally: view.story = old
def grid_(rows, out, W_=1292): o = Image.new('RGB', (len(rows[0]) * W_ - 12, len(rows) * 732 - 12), (10, 10, 14)); [o.paste(i, (x * W_, y * 732)) for y, r in enumerate(rows) for x, i in enumerate(r)]; o.save(out, optimize=True)
def check():
    bad = 0; n = 0
    for f in sorted(glob.glob(f'{ART}/Town/*.png')):
        b = os.path.basename(f); o = f'{ROOT}/Assets/Sprites/Pixel/Places/Town/{b}'; i = np.asarray(load(f)); a = i[..., 3]; half = int(((a > 0) & (a < 255)).sum()); n += 1
        if not os.path.exists(o): o = f'/tmp/tr/Assets/Sprites/Pixel/Places/Town/{b}'
        q = np.asarray(load(o)); size = q.shape == i.shape; d = int(((q[..., 3] > 0) != (a > 0)).sum()) if size else -1; c = len(np.unique(i[a > 0], axis=0))
        if half or not size: bad += 1; print('BAD', b, half, size)
        if b.startswith(('branch', 'strip', 'pan', 'gate', 'wheel', 'flare', 'door', 'knot', 'hook', 'iron', 'jar', 'way')): print(b, i.shape[1::-1], 'outline differs in', d, 'dots,', c, 'colours')
    print(n, 'pictures,', bad, 'bad'); B = lambda k: np.asarray(load(f'{ART}/Town/branch_{k}.png')).astype(int); s = lambda a, b: round(float((a != b).any(-1).mean()), 2)
    print('seams (part of the dots that change): 0|1', s(B(0)[:, -1], B(1)[:, 0]), ' end|0', s(B('end')[:, -1], B(0)[:, 0]), ' 2|far', s(B(2)[:, -1], B('far')[:, 0]), ' inside', s(B(0)[:, 500], B(0)[:, 501]))
if __name__ == '__main__':
    V = [('first screen', dict(eye=(17, 12.5), hero=(16, 8.4))), ('top of the lift', dict(eye=(79.6, 39.8), hero=(78.6, 36))), ('hall', dict(eye=(117, 64.85), hero=(108.5, 61))), ('scales', dict(eye=(152, 60.85), hero=(146, 57)))]
    grid_([[tag(before(**q), 'before: ' + n) for n, q in V], [tag(town3(True, **q), 'after: ' + n) for n, q in V]], f'{ART}/before_after_town.png')
    grid_([[tag(ember(True, (111, 5), (121, -1)), 'Emberfall'), tag(shaft(1, (16.5, 65), (16.5, 61)), 'the end of the shaft'), tag(town3(True, (17, 12.5), (16, 8.4)), 'the first screen of the town')]], f'{ART}/look_first_step.png'); check()

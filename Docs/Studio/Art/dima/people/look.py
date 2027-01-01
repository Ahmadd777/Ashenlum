# in the places themselves, beside the hero; the black strip; the rounds.     python3 look.py
from folk import *; sys.path.insert(0, f'{ROOT}/Docs/Studio/Art/samer/scripts'); import view
def cell(n, m, d=HERE): j = json.load(open(f'{d}/{n}.json')); i = j['names'].index(m); c, w, h = j['cols'], j['cw'], j['ch']; return Image.open(f'{d}/{n}.png').convert('RGBA').crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)), j['px'], j['py']
def spot(eye, x, y): return round((x - eye[0]) * 16) + 320, round((eye[1] - y) * 16) + 180
def stand(v, n, m, eye, x, y, flip=False): im, px, py = cell(n, m); im = im.transpose(0) if flip else im; px = im.width - px if flip else px; X, Y = spot(eye, x, y); v.paste(im, (X - px, Y - 13 - py), im)
def hall(m, hx=64.7): eye = (70, 11.5); v = view.ember(True, eye, (hx, 5)); stand(v, 'OldBird', m, eye, 66.5, 5); return v, eye
def boy(m): eye = (40, 15); v = view.town(True, eye, (35.2, 13)); stand(v, 'Boy', m, eye, 38, 13); return v, eye
def market(a, b, hx): eye = (66, 15); v = view.town(True, eye, (hx, 14.5)); stand(v, 'Baker', a, eye, 59.6, 14.5); stand(v, 'RopeMan', b, eye, 74, 14.5); return v, eye
def wash(m): eye = (62, 38); v = view.town(True, eye, (61.8, 36)); stand(v, 'Washer', m, eye, 58.4, 36); return v, eye
def near(ve, x, y, k=4, w=80, h=72): v, e = ve; X, Y = spot(e, x, y); return big(v.crop((X - w // 2, Y - h + 24, X + w // 2, Y + 24)), k)
if __name__ == '__main__':
    N = [near(hall('frozen'), 65.6, 5), near(boy('sit'), 37, 13), near(market('offer', 'hold', 62.4), 61, 14.5), near(market('offer', 'hold', 71.4), 73, 14.5), near(wash('wring'), 60, 36)]
    M = [near(hall('up'), 66.4, 5), near(boy('coat'), 37, 13), near(market('look', 'pull', 62.4), 61, 14.5), near(market('look', 'pull', 71.4), 73, 14.5), near(wash('hold'), 60, 36)]
    F = [f[0].crop((120, 75, 520, 300)) for f in (hall('warm'), boy('tall'), market('offer', 'hold', 66), wash('hold'))]
    o = Image.new('RGB', (1600 + 16, 288 * 2 + 8 + 225 + 4 + 450), (20, 18, 24))
    for r, L in enumerate((N, M)): [o.paste(q, (i * 324, r * 292)) for i, q in enumerate(L)]
    [o.paste(q, (i * 405, 584)) for i, q in enumerate(F)]; o.paste(big(F[0], 2), (0, 813)); o.paste(big(F[2], 2), (805, 813)); o.save(f'{HERE}/look.png')
    # black on fog: friends, hero, foes
    D = os.path.join(HERE, '..'); L = [hero(), *[cell(*q)[0] for q in (('OldBird', 'frozen'), ('OldBird', 'up'), ('Boy', 'sit'), ('Boy', 'tall'), ('Baker', 'offer'), ('RopeMan', 'hold'), ('Washer', 'wring'))], cell('Scavenger', 'walk_0', D)[0], cell('Pegion', 'fly_0', D)[0]]; low = [0, 0, 0, 1, 0, 0, 1, 0, 0, 0]
    L = [q.crop(q.getbbox()) for q in L]; sub = {3: 24 + 0, 6: 24}; o = Image.new('RGB', (sum(q.width + 8 for q in L) + 8, 82), (150, 147, 123)); x = 8
    for i, q in enumerate(L):
        if i == 3: j = cell('Boy', 'sit'); b = j[0].getbbox(); dn = b[3] - (j[2] + 13)
        elif i == 6: j = cell('RopeMan', 'hold'); b = j[0].getbbox(); dn = b[3] - (j[2] + 13)
        else: dn = 0
        s = Image.new('RGBA', q.size, (16, 14, 20, 255)); s.putalpha(q.getchannel('A')); paste(o, s, x, 50 - q.height + dn); x += q.width + 8
    big(o, 4).save(f'{HERE}/silhouettes.png')
    # rounds
    R = [Image.open(f'{HERE}/looks/oldbird_{n}.png') for n in (1, 2, 3, 4, 5, 7)]; R = [q.resize((q.width // (10 if i == 0 else 8) * 4, q.height // (10 if i == 0 else 8) * 4), 0) for i, q in enumerate(R)]
    for n in range(1, 6): P = [Image.open(f'{HERE}/looks/{k}_{n}.png') for k in ('boy', 'baker', 'ropeman', 'washer')]; P = [q.resize((q.width // 7 * 4, q.height // 7 * 4), 0) for q in P]; q = Image.new('RGB', (sum(i.width for i in P), max(i.height for i in P)), (200, 150, 110)); x = 0; [(q.paste(i, (sum(k.width for k in P[:a]), 0))) for a, i in enumerate(P)]; R.append(q)
    W = max(q.width for q in R[6:]); H = sum(max(R[i].height, R[i + 1].height) + 6 for i in (0, 2, 4)) + sum(q.height + 6 for q in R[6:]); o = Image.new('RGB', (max(W, R[1].width * 2 + 20), H), (150, 147, 123)); y = 0
    for i in (0, 2, 4): o.paste(R[i], (0, y)); o.paste(R[i + 1], (R[1].width + 20, y)); y += max(R[i].height, R[i + 1].height) + 6
    for q in R[6:]: o.paste(q, (0, y)); y += q.height + 6
    o.save(f'{HERE}/rounds.png')

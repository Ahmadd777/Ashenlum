# the kiwi moving, before and after, beside the others, and its rounds. Place: the market deck of the town as it stands today (y 14.5); the long dark deck is not built yet
import sys; sys.dont_write_bytecode = True
sys.path += [HERE_ := __file__.rsplit('/', 1)[0], HERE_ + '/people', HERE_ + '/../samer/scripts']
from film import *; import view
K = {c['clip']: c for c in json.load(open(f'{HERE}/Clips_kiwi.json'))['items']}
fr, J = cells(NEW, 'Kiwi'); EYE_ = (66, 17); FL = 14.5; spot = lambda x: (round((x - EYE_[0]) * 16) + 320, round((EYE_[1] - FL) * 16) + 180)
def deck(hx): return view.town(True, EYE_, (hx, FL)).convert('RGB')
def put(b, c, j, x, y, up=9, flip=False): q = c.transpose(0) if flip else c; px = q.width - 1 - j['px'] if flip else j['px']; b.paste(q, (round(x) - px, y - up - j['py']), q)
def seq(clip, n=1): c = K[clip]; t = c['at'] + [c['end']]; return [(f, t[i + 1] - t[i]) for i, f in enumerate(c['frames'])] * n
def film(name, bg, box, s, xs, k=3):
    y = spot(0)[1]; out = []
    for (f, _), x in zip(s, xs): b = bg.copy(); put(b, fr[f], J, x, y); out.append(big(b.crop(box), k).quantize(128, dither=0))
    out[0].save(f'{HERE}/{name}.gif', save_all=True, append_images=out[1:], duration=[t * 10 for _, t in s], loop=0, disposal=1)
if __name__ == '__main__':
    x0, y = spot(58.5); bg = deck(64); X = lambda u: spot(u)[0]
    wa = seq('Kiwi/PrepareAttack/Prepare'); ru = seq('Kiwi/Attack/attack'); sk = seq('Kiwi/Skid'); xr = [x0 + 13 * i for i in range(len(ru))]; e = xr[-1]
    film('kiwi_run', bg, (x0 - 40, y - 80, x0 + 250, y + 24), wa + ru + sk, [x0] * len(wa) + xr + [e + 9, e + 14] + [e + 14] * (len(sk) - 2))
    film('kiwi_warn', bg, (x0 - 30, y - 64, x0 + 130, y + 24), [('walk_0', 50)] + wa, [x0] * 9, 4)
    film('kiwi_peck', bg, (x0 - 30, y - 64, x0 + 130, y + 24), seq('Kiwi/Peck'), [x0] * 9, 4)
    w = seq('Kiwi/Walk/Walk', 4); film('kiwi_walk', bg, (x0 - 40, y - 64, x0 + 160, y + 24), w, [x0 + 4 * i for i in range(len(w))], 4)
    o = Image.new('RGB', (2 * 170 + 4, 3 * 84), (11, 10, 16)); of, oj = cells(OLD, 'Kiwi')
    for r, (a, b_) in enumerate((('walk_0', 'walk_0'), ('warn_2', 'warn_2'), ('stab_1', 'run_0'))):
        for c, (f, j, n) in enumerate(((of, oj, a), (fr, J, b_))): b = bg.copy(); put(b, f[n], j, X(61), y); b = b.crop((X(61) - 50, y - 62, X(61) + 120, y + 20)); ImageDraw.Draw(b).text((3, 1), ('before ', 'now ')[c] + n, fill=(240, 230, 200)); o.paste(b, (c * 174, r * 84))
    big(o, 4).save(f'{HERE}/kiwi_before_after.png')
    sh = Image.new('RGB', (370, 66), (196, 168, 140)); xx = 30
    for n, f, up in (('Kiwi', 'walk_0', 9), ('Kiwi', 'run_0', 9), ('Kiwi', 'warn_2', 9), ('Scavenger', 'walk_0', 13), ('Pegion', 'fly_0', 24)):
        c, j = cells(NEW, n); m = c[f].copy(); q = Image.new('RGBA', m.size, (20, 19, 26, 255)); q.putalpha(m.getchannel('A')); put(sh, q, j, xx, 60, up); xx += 62 if n == 'Kiwi' else 76
    h = hero(); q = Image.new('RGBA', h.size, (20, 19, 26, 255)); q.putalpha(h.getchannel('A')); sh.paste(q, (336, 61 - h.height), q); big(sh, 4).save(f'{HERE}/looks/kiwi_silhouettes.png')
    b = bg.copy(); put(b, fr['run_0'], J, X(60.5), y); big(b, 2).save(f'{HERE}/looks/kiwi_screen.png')
    L = [Image.open(f'{HERE}/looks/kiwi_{n}.png').convert('RGB') for n in ('thumbs', 1, 2, 3, 4, 5, 6, 8)]; L = [q.resize((800, round(q.height * 800 / q.width)), 0) if q.height < 1.3 * q.width else q.resize((round(q.width * 900 / q.height), 900), 0) for q in L]; rows = [L[i:i + 2] for i in range(0, 8, 2)]; o = Image.new('RGB', (1610, sum(max(q.height for q in r) + 10 for r in rows)), (20, 18, 24)); Y = 0
    for r in rows: [o.paste(q, (i * 810, Y)) for i, q in enumerate(r)]; Y += max(q.height for q in r) + 10
    o.save(f'{HERE}/kiwi_rounds.png')

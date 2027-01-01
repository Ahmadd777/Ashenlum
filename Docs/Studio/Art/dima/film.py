# the moving pictures, the comparison and the row of rounds. Times are those of Clips.json
from kit import *
CL = {c['clip']: c for c in json.load(open(f'{ROOT}/Tools/art/pixel/sheets/foes/Clips.json'))['items']}; CL.update({c['clip']: c for c in json.load(open(f'{HERE}/Clips_walk.json'))['items']})
def cells(base, n): j = json.load(open(f'{base[0]}/{n}.json')); im = Image.open(f'{base[1]}/{n}.png').convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; return {m: im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)) for i, m in enumerate(j['names'])}, j
NEW = (HERE, HERE); OLD = (f'{ROOT}/Tools/art/pixel/sheets/foes', f'{ROOT}/Assets/Sprites/Pixel/Foes')
def play(clip, loop): c = CL[clip]; t = c['at'] + [c['end']]; return [(f, t[i + 1] - t[i]) for i, f in enumerate(c['frames'])]
def gif(name, seq, size, floor, path, sc, sx, sy, k=4, hx=None):   # path: where the foot point (or the middle) is at picture i
    fr, j = cells(NEW, name[0]); ims = []; hh = hero().transpose(Image.FLIP_LEFT_RIGHT); w, h = size
    for i, (f, _) in enumerate(seq): b = scene(sc, (sx, sy, sx + w, sy + h)); hx is not None and paste(b, hh, hx, floor - hh.height); x, y = path(i); paste(b, fr[f], round(x) - j['px'], round(y) - j['py']); ims.append(big(b, k).quantize(200, dither=0))
    ims[0].save(f'{HERE}/{name[1]}.gif', save_all=True, append_images=ims[1:], duration=[t * 10 for _, t in seq], loop=0, disposal=1)
if __name__ == '__main__':
    F = 104; up = F - 14                                 # the floor of the picture lies at dot 104; the middle of the Scavenger is 14 dots over it
    gif(('Scavenger', 'scavenger_walk'), play('Scavenger/Walk', 1) * 2 + play('Scavenger/Walk', 1)[:6], (200, 120), F, lambda i: (40 + 3 * i, up), 1, 90, 305 - F)
    gif(('Scavenger', 'scavenger_warn'), play('Scavenger/Prepare', 0) + [('idle_0', 60)], (170, 120), F, lambda i: (54, up), 1, 90, 305 - F, hx=92)
    gif(('Scavenger', 'scavenger_bite'), play('Scavenger/Prepare', 0) + play('Scavenger/Bite', 0), (170, 120), F, lambda i: (54, up), 4, 20, 303 - F, hx=92)
    gif(('Scavenger', 'scavenger_hurt_dead'), [('idle_0', 40), ('hurt_0', 25), ('idle_0', 30), ('hurt_0', 30), ('dead_0', 140)], (170, 120), F, lambda i: (54, up), 1, 90, 305 - F, hx=124)
    gif(('Pegion', 'pegion_fly'), play('Pegion/Fly', 1), (150, 130), 118, lambda i: (72, 58), 1, 90, 305 - 118, hx=120)
    d = play('Pegion/Prepare', 0) + play('Pegion/Attack', 0); gif(('Pegion', 'pegion_dive'), play('Pegion/Fly', 1) + d, (200, 150), 138, lambda i: (52, 46) if i < 10 else (52 + 20 * (i - 9), 46 + 14 * (i - 9)), 1, 90, 305 - 138, hx=160)
    # before and after, the same place, the same hero, six times
    W_ = 142; H_ = 118; o = Image.new('RGB', (W_ * 3 + 4, H_ * 3 + 4), (11, 10, 16)); fl = H_ - 14
    for c, base in enumerate((OLD, (f'{HERE}/round2',) * 2, NEW)):
        for r, (sc, sx, fy, n, f) in enumerate(((1, 90, 305, 'Scavenger', 'walk_0'), (1, 90, 305, 'Pegion', 'fly_0'), (4, 20, 302, 'Scavenger', 'warn_2'))):
            fr, j = cells(base, n); b = scene(sc, (sx, fy - fl, sx + W_, fy - fl + H_)); hh = hero(); paste(b, hh, 4, fl - hh.height)
            paste(b, fr[f], (92 if n == 'Scavenger' else 96) - j['px'], (fl - 14 if n == 'Scavenger' else 56) - j['py']); ImageDraw.Draw(b).text((3, 1), ('before', 'round two', 'now')[c], fill=(20, 18, 24) if r < 2 else (200, 196, 180)); o.paste(b, (c * (W_ + 2), r * (H_ + 2)))
    big(o, 5).save(f'{HERE}/before_after.png')
    # the rounds in their order
    th = Image.open(HERE + '/looks/thumbs.png')
    S_ = [Image.open(f'{HERE}/looks/scav_{n}.png') for n in range(1, 11)]; P_ = [Image.open(f'{HERE}/looks/peg_{n}.png') for n in (1, 2, 3, 4, 7)]
    cut = lambda i, k: (lambda d: d.crop((0, d.height - 66, 112, d.height - 0)) if k == 7 else d.crop((16, 0, 96, 80)))(i.resize((i.width // k, i.height // k), 0))
    r2 = (f'{HERE}/round2',) * 2; N2 = [cells(r2, 'Scavenger')[0][n] for n in ('walk_0', 'walk_7', 'warn_2', 'bite_0')] + [cells(r2, 'Pegion')[0]['warn_0']] + [cells(NEW, 'Scavenger')[0][n] for n in ('walk_0', 'walk_1', 'walk_7', 'warn_2', 'bite_0')] + [cells(NEW, 'Pegion')[0][n] for n in ('fly_0', 'fly_3', 'warn_0', 'dive_0', 'dive_1')]; rows = [[cut(i, 7) for i in S_[:5]], [cut(i, 7) for i in S_[5:]], [cut(i, 8) for i in P_]]; W2 = 112 * 5; o = Image.new('RGB', (W2, 134 + 66 * 2 + 80 + 8 + 246), (150, 147, 123)); o.paste(th.resize((360, 200), 0).crop((0, 0, 360, 190)).resize((360, 190), 0).crop((0, 30, 360, 164)), (100, 0)); y = 136
    for r in rows:
        for i, q in enumerate(r): o.paste(q, (i * q.width, y))
        y += r[0].height + 2
    for i, q in enumerate(N2): paste(o, q, 8 + i % 5 * 112, y + i // 5 * 80)
    big(o, 3).save(f'{HERE}/rounds.png')

# The eye that opens in her shadow when a Fall is an answer.    python3 foes/weigher_eye.py   -> foes/Weigher/WeigherEye.png,.json     NOT Unity
# It lies on the FRONT of the pan, under the shadow strip and under his feet: there nothing ever stands before it. Cell 128 x 40, its middle 64, 4 = the shadow's middle on the edge of the pan.
# Her own eye, large: amber, black pupil, heavy brow. All looks are drawn for LEFT as well as right (no flip needed): the light lies always on the same side.
import os, json, numpy as np
from PIL import Image
F_ = os.path.dirname(os.path.abspath(__file__)); W, H, PX, PY = 128, 40, 64, 4; yy, xx = np.mgrid[0:H, 0:W] + .5; xx -= PX; yy -= PY
C = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for k, v in dict(k='0e070b', d='2a1518', o='c4561e', O='ff9a3c', y='ffd76a', Y='ffe9a0', w='fff6dc').items()}
def eye(o, look=0., a=30., pup=1., hot=1., tail=0, glint=1, rise=0.):          # o: how far open 0-1.15, look: -1 .. 1, pup: size of the pupil. tail: -1/1 smeared that way BACK. rise: pupil so many dots up, under the brow
    z = np.zeros((H, W, 4), 'u1'); cy = 18.; x = xx; u = np.clip(np.abs(x) / a, 0, 1.4)
    if tail: u = np.where(x * tail > 0, np.clip(np.abs(x) / (a + 30), 0, 1.4), np.clip(np.abs(x) / (a - 4), 0, 1.4))
    up = 11. * o * (1 - u ** 2.4); lo = 9.5 * o * (1 - u ** 1.9); cut = 8.2 * o - 2.6 * o * look * x / a                # the brow: heavy, flat, and down on the side it looks to. It cuts the eye off above, as hers does
    if rise: cut = cut + 1.5; lo = lo * .9                # she looks up: the brow lifts a little, and more of the bright part lies under the pupil
    y = yy - cy; ins = (y > -np.minimum(up, cut)) & (y < lo) & (u < 1)
    def s(m, k):
        for _ in range(k): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
        return m
    if o < .06: ins = (np.abs(y - 1) < .6) & (np.abs(x) < a - 3); z[s(ins, 2)] = C['d']; z[s(ins, 1)] = C['k']; return z
    z[s(ins, 4)] = C['d']; z[s(ins, 3)] = C['k']
    if not tail: z[(np.abs(x) < a + 1) & (y < -cut + 1) & (y > -cut - 5. * min(1, .5 + o / 2) * (1 - .35 * u))] = C['k']
    z[ins] = C['O'] if hot else C['o']; core = ins & ~s(~ins, 1); z[core] = C['y'] if hot else C['O']; c = look * 17
    if hot: z[core & (np.hypot((x - c) / 1.5, y + rise) < 9.5)] = C['Y']
    z[core & (np.hypot(x - c, (y - .5 + rise)) < 6. * pup)] = C['k']
    if glint and o > .7: z[core & (np.abs(x - c + 2 + 2 * pup) < 1.1) & (np.abs(y + 2 + pup + (rise - 2 if rise else 0)) < 1.1)] = C['w']
    return z
L = dict(left=-.75, right=.75, far_left=-1.12, far_right=1.12)
def pictures():
    P = {}; M = {}
    def clip(n, *q): M[n] = [(f'{n}_{i}', ms) for i, (ms, _) in enumerate(q)]; P.update({f'{n}_{i}': z for i, (_, z) in enumerate(q)})
    clip('open', (35, eye(.05)), (35, eye(.34, pup=.6)), (35, eye(.8, pup=.8)), (45, eye(1.15, pup=.5)))         # .15: a line, and wide at last
    clip('ahead', (0, eye(.95)))
    for n, k in L.items(): clip(n, (0, eye(1., k, pup=1.)))
    for n, k in (('left', -1), ('right', 1)):
        clip('go_' + n, (30, eye(1.15, k * 1.15, pup=.7)), (30, eye(.62, k * .9, 30, .9, tail=-k)), (30, eye(.5, k * .9, 30, .9, tail=-k)), (30, eye(.72, k * .6, 30, .9)))      # she tears herself off him: wide, then narrow and long, and there
    clip('there', (50, eye(1.15, pup=.5)), (0, eye(.95)))                                                        # it has arrived, then as ahead
    clip('still', (0, eye(.8, pup=.5)))                                                                       # the shadow lies still: narrow, the pupil a point
    clip('gone', (17, eye(.3, pup=.7)), (17, eye(.05)))                                                         # she lands on it
    clip('fooled', (70, eye(1.15, pup=.45)), (60, eye(.8, pup=.9, hot=0)), (80, eye(.5, pup=1.1, hot=0)), (90, eye(.24, pup=1.1, hot=0)), (100, eye(.05)))     # .40, slow: it stares, goes dull, and the lid is heavy
    clip('up', (0, eye(1.05, rise=5.)))                                                                       # .15-.30 of a step answer: straight up at HIM. She does not know his side yet. Last in the sheet: nothing else moved
    return P, M
def out():
    P, M = pictures(); n = list(P); c = 8; S = Image.new('RGBA', (1024, 2 ** int(np.ceil(np.log2(-(-len(n) // c) * H)))))
    for i, k in enumerate(n): S.paste(Image.fromarray(P[k]), (i % c * W, i // c * H))
    S.save(F_ + '/Weigher/WeigherEye.png', optimize=True); json.dump(dict(cw=W, ch=H, cols=c, px=PX, py=PY, names=n, clips={k: dict(frames=[a for a, _ in v], time=[b for _, b in v]) for k, v in M.items()}), open(F_ + '/Weigher/WeigherEye.json', 'w')); print(S.size, len(n))
if __name__ == '__main__': out()

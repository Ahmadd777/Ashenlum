# Ten birds in pure black, 150 dots high. No light, no line, no eye that is drawn: either the shape says who it is, or nothing does.
# Upper row: five one keeps away from. Lower row: five one would like to help. py -3 silhouettes.py out.png
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from brush import spline, even, rng
U = 600; K = 2                                    # every bird stands in a box 600 high, ground at 590

class Sil:
    def __init__(s, w): s.w = w; s.im = Image.new('L', (w * K, (U + 20) * K), 0); s.d = ImageDraw.Draw(s.im)
    def T(s, pts):                                # a limb: (x, y, radius)
        p, _ = even(spline(np.asarray(pts, 'f4'), 24), 1.5)
        for x, y, r in p: s.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=255)
    def P(s, pts, smooth=False, ink=255): p = spline(np.asarray(pts, 'f4'), 16, True) if smooth else pts; s.d.polygon([(float(x) * K, float(y) * K) for x, y in p], fill=ink)
    def F(s, x, y, a, L, W, bend=0., tip=1.6, r=None, notch=.3):       # a feather: narrow root, widest late, a notch here and there
        t = np.linspace(0, 1, 26); an = a + bend * (t - .3); cx = x + np.cumsum(np.cos(an)) * L / 26; cy = y + np.cumsum(np.sin(an)) * L / 26; w = W * .5 * np.minimum(1, .35 + t * 2.2) * np.clip(1 - np.clip((t - .62) / .38, 0, 1) ** tip, 0, 1)
        up = np.stack([cx - np.sin(an) * w, cy + np.cos(an) * w], -1); dn = np.stack([cx + np.sin(an) * w * .7, cy - np.cos(an) * w * .7], -1)
        if r is not None and r.random() < notch: i = int(r.integers(10, 21)); up[i] = [cx[i], cy[i]]
        s.P(np.vstack([up, dn[::-1]]))
    def G(s, line, n, L, W, a, seed, wob=.07, miss=.06, bend=(0, .08), tip=1.6):
        r = rng(seed); c, _ = even(spline(np.asarray(line, 'f4'), 16), 1.); f = lambda v, q: np.interp(q, np.linspace(0, 1, len(v)), v) if isinstance(v, (tuple, list)) else v
        for q in np.linspace(0, 1, n):
            if r.random() < miss: continue
            p = c[int(q * (len(c) - 1))]; s.F(p[0] + r.normal(0, 2), p[1] + r.normal(0, 2), f(a, q) + r.normal(0, wob), f(L, q) * r.choice([.7, .92, 1, 1.15]), f(W, q) * r.uniform(.8, 1.2), r.normal(*bend), tip, r)
    def L(s, hip, heel, foot, t=1., toe=62, face=-1, back=30, thigh=1.):
        h, a, f = np.array(hip), np.array(heel), np.array(foot); s.T([(*h, 26 * t * thigh), (*(h * .5 + a * .5), 14 * t * thigh), (*a, 7 * t)]); s.T([(*a, 8.5 * t), (*(a * .5 + f * .5), 5.5 * t), (*f, 6.5 * t)])
        for q, l in ((.0, 1.), (.16, .82), (-.12, .7)): e = f + np.array([face * toe * l, 6 + q * 14]); m = (f + e) / 2 + np.array([0, -5 * t]); s.T([(*f, 6 * t), (*m, 5.5 * t), (*e, 4 * t)]); s.T([(*e, 3.6 * t), (e[0] + face * 9 * t, e[1] + 1, 2.4 * t), (e[0] + face * 17 * t, e[1] + 7 * t, .6)])
        s.T([(*f, 5 * t), (f[0] - face * back * .6, f[1] + 3, 4 * t), (f[0] - face * back, f[1] + 7, .8)])

# ---- one keeps away from these ----
def spear():       # stands bent double, the neck drawn back like a spring, a beak like a nail. It has already seen you
    s = Sil(760); s.T([(330, 250, 40), (420, 262, 62), (520, 300, 48), (600, 350, 18)]); s.T([(330, 250, 34), (262, 282, 24), (246, 338, 19), (290, 372, 18), (300, 420, 17), (250, 446, 18), (196, 440, 19)]); s.T([(200, 438, 23), (168, 436, 19), (140, 440, 11)]); s.P([(172, 424), (20, 462), (168, 456)])
    s.G([(222, 424), (236, 430)], 3, 90, 7, (-.35, -.05), 1, wob=.05, miss=0); s.G([(380, 210), (470, 250), (560, 320)], 9, (190, 150), 34, (.85, .62), 2); s.G([(290, 270), (330, 300)], 7, 74, 12, (1.7, 1.2), 3); s.L((420, 300), (520, 430), (400, 584), 1.1, 80); s.L((480, 310), (610, 440), (560, 586), 1., 74); return s

def gate():        # nothing on it moves. What hangs down to the ground is not a cloak
    s = Sil(660); s.T([(250, 130, 62), (340, 110, 92), (450, 160, 86), (480, 260, 70)]); s.T([(330, 180, 110), (360, 280, 116), (360, 380, 60)]); s.T([(226, 118, 48), (190, 134, 46)]); s.P([(150, 116), (232, 150), (226, 214), (176, 262), (138, 306), (140, 270), (122, 240), (126, 168)], True); s.T([(140, 262, 10), (134, 290, 5), (142, 310, 1)])
    for i, x in enumerate([330, 366, 402, 470, 504, 538, 566]): s.F(x, 280 + (i % 3) * 8, 1.56, 312 + (i % 2) * 6, 25, 0, 5)
    s.G([(500, 130), (560, 250), (560, 330)], 9, 120, 40, (1.1, 1.5), 4); s.G([(210, 220), (240, 330), (300, 400)], 11, 100, 20, (1.9, 1.5), 5); s.L((290, 380), (322, 480), (230, 584), 1.9, 80, thigh=1.1); return s

def stamper():     # thin as a gallows, one leg up. What it stamps on does not get up again
    s = Sil(660); s.T([(300, 214, 34), (352, 240, 52), (420, 272, 42), (480, 300, 14)]); s.T([(300, 216, 28), (262, 160, 17), (258, 104, 15), (250, 74, 17)]); s.T([(250, 70, 22), (226, 70, 16)]); s.P([(236, 56), (206, 64), (184, 86), (186, 108), (206, 90), (236, 86)])
    s.G([(262, 56), (272, 76), (274, 110)], 8, (130, 96), 11, (-.75, .35), 1, wob=.12, miss=.1, tip=5); s.G([(420, 262), (470, 294)], 4, (300, 230), 15, (.62, .45), 2, wob=.03, miss=0, tip=4); s.G([(330, 220), (430, 262)], 8, 130, 28, (.8, .5), 3)
    s.T([(400, 290, 30), (404, 350, 20), (420, 410, 8)]); s.L((400, 300), (420, 424), (390, 586), .95, 56); s.T([(330, 280, 28), (270, 316, 17), (214, 330, 8)]); s.T([(214, 330, 8.5), (170, 392, 6), (130, 452, 7)])
    for a, l in ((2.6, 52), (2.2, 46), (1.6, 36), (.2, 30)): e = np.array([130, 452]) + np.array([np.cos(a), np.sin(a)]) * l; s.T([(130, 452, 6), (*e, 4)]); s.T([(*e, 3.4), (e[0] - 4, e[1] + 10, 2), (e[0] + 4, e[1] + 20, .5)])
    return s

def hanging():     # it hangs from the ceiling and looks like a coat somebody forgot, until the head turns up
    s = Sil(420); s.T([(0, 14, 9), (150, 20, 11), (300, 12, 9), (420, 20, 10)])
    for x in (186, 238): s.T([(x, 14, 7), (x + 2, 60, 6), (x + 8, 104, 16)]); [s.T([(x + q, 8, 5), (x + q - 2, 24, 5), (x + q - 6, 36, 1)]) for q in (-14, 0, 14)]
    s.T([(214, 100, 34), (216, 200, 62), (214, 320, 58), (206, 420, 30)]); s.G([(150, 130), (160, 230), (176, 330)], 9, (240, 190), 40, (1.52, 1.42), 1, wob=.04); s.G([(282, 120), (276, 230), (258, 330)], 9, (280, 200), 40, (1.62, 1.76), 2, wob=.04); s.G([(190, 380), (236, 390)], 5, 170, 26, (1.7, 1.4), 3)
    s.T([(206, 420, 24), (190, 470, 17), (150, 506, 16), (112, 486, 17)]); s.T([(114, 482, 24), (96, 462, 20)]); s.P([(118, 458), (92, 420), (62, 396), (46, 398), (56, 414), (72, 444), (84, 476)]); return s

def fingers():     # wings up, every feather a finger. A threat is a shape that suddenly gets twice as big
    s = Sil(900); s.T([(430, 330, 46), (470, 390, 62), (540, 450, 40), (600, 490, 14)]); s.T([(430, 330, 34), (384, 310, 24), (340, 330, 19), (306, 356, 19)]); s.T([(304, 352, 25), (276, 356, 19)]); s.P([(288, 334), (240, 342), (206, 366), (200, 398), (222, 382), (284, 378)]); s.P([(284, 382), (232, 402), (214, 420), (286, 394)])
    s.T([(440, 330, 32), (380, 240, 22), (300, 200, 15), (236, 150, 9)]); s.G([(240, 150), (300, 200), (380, 244), (430, 320)], 13, (190, 150), 30, (-2.6, -1.35, .9, 1.35), 1, wob=.05, miss=.05, tip=2.4); s.T([(470, 340, 32), (540, 236, 22), (630, 190, 15), (700, 130, 9)]); s.G([(704, 126), (630, 190), (540, 240), (490, 330)], 13, (210, 160), 31, (-.7, -.1, 1.1, 1.5), 2, wob=.05, miss=.05, tip=2.4)
    s.G([(360, 306), (396, 286), (430, 300)], 9, 62, 12, (-2.3, -.9), 3, tip=4, wob=.2); s.G([(560, 450), (600, 486)], 5, 140, 26, (.55, .3), 4); s.L((450, 420), (500, 500), (400, 586), 1.1, 70); s.L((500, 430), (570, 500), (520, 588), 1.05, 66); return s

# ---- one would like to help these ----
def cold():        # it has pulled in everything it has and stands on one leg; the head is sunk so deep that only the beak looks out
    s = Sil(430); s.P([(250, 196), (176, 214), (118, 276), (92, 370), (112, 456), (176, 514), (258, 520), (322, 462), (344, 366), (322, 262)], True); s.P([(150, 236), (88, 268), (76, 282), (138, 282)]); r = rng(3)
    s.G([(240, 200), (306, 246), (340, 350), (322, 456)], 15, (34, 60), 15, (-.5, .3, .9, 1.2), 1, wob=.25, tip=1.2); s.G([(104, 380), (124, 460), (190, 508), (270, 512)], 13, (46, 70), 17, (2.1, 1.5), 2, wob=.2, tip=1.2); s.G([(306, 400), (326, 440)], 3, 170, 24, (1.05, .85), 4, miss=0); s.L((232, 500), (240, 548), (228, 588), .62, 44, thigh=.5); return s

def asleep():      # very old, the beak lies on the breast, and it would fall if the leg were not locked
    s = Sil(470); s.T([(236, 150, 52), (262, 230, 76), (300, 320, 58), (340, 400, 20)]); s.T([(232, 150, 44), (190, 122, 34), (152, 134, 26)]); s.T([(150, 132, 31), (134, 152, 25)]); s.P([(112, 142), (160, 168), (172, 262), (164, 336), (152, 340), (136, 262)], False)
    s.G([(300, 150), (340, 250), (350, 330)], 8, (210, 160), 38, (1.35, 1.25), 1); s.G([(200, 190), (214, 290), (260, 360)], 9, 70, 14, (1.8, 1.4), 2); s.G([(168, 104), (190, 98)], 4, 36, 5, (-.9, -.2), 3, tip=4); s.L((270, 360), (296, 470), (280, 586), .95, 60); s.T([(300, 360, 24), (330, 410, 12), (262, 430, 6), (240, 436, 5)]); return s

def brood():       # it has not left them, whatever came
    s = Sil(720); s.T([(330, 330, 66), (430, 360, 82), (520, 430, 46)]); s.T([(330, 330, 44), (272, 306, 27), (236, 332, 20), (214, 372, 20)]); s.T([(212, 372, 27), (194, 384, 20)]); s.P([(190, 364), (140, 416), (150, 420), (204, 402)])
    s.G([(300, 330), (380, 320), (480, 350), (560, 440)], 17, (250, 262, 230, 170), 46, (2.02, 1.66, 1.30, .72), 1, wob=.04, miss=.03); s.G([(300, 320), (420, 300), (520, 370)], 12, 130, 40, (2.0, 1.4, .8), 2); s.G([(250, 300), (300, 280)], 5, 44, 11, (-1.0, .2), 6, wob=.3)
    for x, y, q, k in ((150, 556, 1, 1.), (206, 566, -1, .8), (596, 562, -1, .9)):       # three heads look out from under the feathers, none like the other
        s.T([(x, y, 20 * k), (x + 24 * q, y + 20, 30 * k)]); s.P([(x - 14 * q * k, y - 12 * k), (x - 40 * q * k, y - (18 if q > 0 else -6)), (x - 12 * q * k, y + 8 * k)]); s.G([(x - 6, y - 14 * k), (x + 12, y - 12 * k)], 3, 18, 5, (-1.9, -1.0), int(x), miss=0)
    return s

def seeker():      # blind, round, no wings, feels the ground in front of it with a beak that is too long
    s = Sil(660); s.P([(300, 250), (228, 320), (220, 420), (290, 490), (420, 500), (510, 440), (520, 340), (440, 262)], True); s.T([(262, 336, 48), (214, 352, 34), (186, 372, 30)]); s.T([(176, 384, 14), (120, 470, 8), (70, 582, 4)]); s.G([(320, 262), (460, 284), (516, 380), (500, 450)], 16, 74, 15, (.3, .8, 1.5, 1.8), 1, wob=.15, tip=2.); s.G([(240, 420), (300, 480), (400, 494)], 9, 52, 14, (1.9, 1.4), 2, wob=.15)
    s.L((350, 480), (392, 520), (316, 586), 1.15, 66, thigh=.9); s.L((420, 480), (478, 520), (452, 588), 1.1, 60, thigh=.9); return s

def plucked():     # almost nothing left of it but it still holds its head up
    s = Sil(520); s.T([(236, 250, 48), (282, 300, 62), (350, 360, 46), (404, 402, 15)]); s.T([(236, 250, 36), (206, 190, 20), (208, 130, 17), (200, 104, 20)]); s.T([(198, 98, 28), (178, 100, 21)]); s.P([(166, 84), (122, 104), (166, 114)]); s.G([(270, 262), (330, 310)], 3, (150, 110), 24, (1.0, .75), 1, miss=0); s.G([(392, 392), (404, 402)], 2, 130, 18, (.75, .5), 2, miss=0); s.G([(218, 230), (250, 236), (270, 252)], 6, 40, 9, (-2.6, -.6), 3, wob=.3)
    s.G([(196, 74), (206, 76)], 2, 40, 5, (-1.2, -.6), 5, tip=4, miss=0); s.T([(262, 270, 20), (300, 330, 14), (346, 330, 7)]); s.L((296, 340), (336, 450), (280, 586), .85, 56); s.L((340, 370), (392, 460), (370, 588), .8, 52); return s

BAD = [spear, gate, stamper, hanging, fingers]; GOOD = [cold, asleep, brood, seeker, plucked]

def cut(f, h=150):
    m = np.asarray(f().im); ys, xs = np.where(m > 0); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; return np.asarray(Image.fromarray(m).resize((max(1, round(m.shape[1] * h / m.shape[0])), h), Image.LANCZOS), 'f4') / 255

if __name__ == '__main__':
    rows = [[cut(f) for f in r] for r in (BAD, GOOD)]; W = max(sum(b.shape[1] for b in r) for r in rows) + 6 * 44; sheet = np.ones((2 * 150 + 3 * 40, W), 'f4')
    for j, r in enumerate(rows):
        gap = (W - sum(b.shape[1] for b in r)) / 6; x = gap
        for b in r: y = 40 + j * 190; sheet[y:y + 150, int(x):int(x) + b.shape[1]] *= 1 - b; x += b.shape[1] + gap
    Image.fromarray((sheet * 255).astype('u1')).save(sys.argv[1] if len(sys.argv) > 1 else 'silhouettes.png')

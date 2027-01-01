# Three outlines each, black, beside the hero. Choose before drawing.
from kit import *
I = '14121a'
def P(): return Pic(120, 90, 50, 80)
def legs(p, a=(-6, 0), b=(8, 0), h=(0, 20)):
    for f in (a, b): k = ((h[0] + f[0]) / 2 - 4, 11); p.tube([h, k], 7, 4, I); p.tube([k, (f[0], 1)], 3, 2.4, I); p.blob([(f[0] - 4, 0, 1), (f[0], 2.5), (f[0] + 8, 0, 1), (f[0], -.6, 1)], I)
def s1():   # the shroud eater: it wears the cloth of the one it ate last, and a dead wing hangs out of it
    p = P(); legs(p); p.blob([(-27, 0, 1), (-22, 14), (-10, 34), (6, 43), (16, 38), (20, 28), (14, 18), (4, 12), (-2, 15, 1), (-6, 8, 1), (-11, 13, 1), (-15, 3, 1), (-19, 8, 1)], I)
    p.tube([(14, 32), (24, 33), (31, 24)], 13, 7, I); p.blob([(27, 27), (34, 27), (42, 20), (47, 10), (46, 7, 1), (42, 11), (34, 15), (28, 18)], I); p.tube([(4, 20), (8, 12), (6, 5)], 2, 1.5, I); return p
def s2():   # the pall bearer: a small coffin is tied on its back
    p = P(); legs(p); p.blob([(-24, 10, 1), (-14, 26), (4, 34), (16, 28), (16, 18), (4, 13), (-10, 14)], I); t = at((-4, 36), 18); p.blob([t(q) for q in ((-20, -5), (-20, 5), (6, 8), (18, 4), (18, -4), (6, -8))], I, sharp=True)
    p.tube([(12, 26), (24, 26), (30, 16)], 9, 5, I); p.blob([(27, 20), (34, 19), (46, 9), (44, 7, 1), (30, 11)], I); return p
def s3():   # the bald prior: a wet mantle of feathers, a long crooked neck
    p = P(); legs(p, h=(0, 24)); p.blob([(-16, 4, 1), (-15, 26), (-6, 42), (8, 44), (15, 34), (10, 18), (4, 10, 1), (0, 15, 1), (-5, 6, 1), (-10, 12, 1)], I)
    p.tube([(8, 38), (26, 44), (22, 26), (30, 18)], 8, 5, I); p.blob([(26, 23), (34, 21), (46, 10), (30, 13)], I); return p
def Q(): return Pic(120, 90, 60, 45)
def wing(p, o, a, L, n=6, w=5., fan=70):
    t = at(o, a); p.tube([t((0, 0)), t((L * .3, 5)), t((L * .62, 3))], 6, 4, I)
    for i in range(n): k = i / (n - 1); r = L * (.62 - .5 * k); e = at(t((r, 2)), a - fan * k); p.blob([e((0, -2)), e((0, 2)), e((L * (.5 - .12 * k), 0, 1))], I)
    p.blob([t((0, -4)), t((0, 3)), t((L * .6, 3)), t((L * .55, -9)), t((L * .2, -14))], I)
def p1():   # the nailed dove: torn off a church door, the nail still in it
    p = Q(); wing(p, (-2, 3), 118, 40); wing(p, (2, 4), 68, 36); p.blob([(-26, -2, 1), (-10, 4), (4, 7), (11, 3), (8, -5), (-4, -7), (-16, -4)], I); p.blob([(6, 5), (12, 8), (17, 5), (25, -1, 1), (14, -1), (8, 0)], I); p.tube([(-5, 3), (13, -12)], 3, 1, I); return p
def p2():   # the toller: a handbell in its claws
    p = Q(); wing(p, (-2, 6), 150, 36); wing(p, (3, 7), 40, 34); p.blob([(-20, 2, 1), (-6, 9), (8, 10), (12, 4), (4, -3), (-8, -2)], I); p.blob([(9, 9), (15, 12), (19, 8), (24, 5, 1), (12, 3)], I); p.tube([(0, 0), (0, -9)], 3, 3, I); p.blob([(-4, -8), (4, -8), (6, -18), (9, -21, 1), (-9, -21, 1), (-6, -18)], I); return p
def p3():   # the hanged one: a rope on its neck, and wings like a coat
    p = Q(); wing(p, (-2, 0), 205, 36, fan=-60); wing(p, (4, 2), 110, 38); p.blob([(-14, -14, 1), (-8, 0), (2, 6), (8, 0), (2, -8)], I); p.tube([(4, 2), (12, 10)], 5, 3, I); p.blob([(10, 13), (17, 12), (22, 4, 1), (12, 7)], I); p.tube([(8, 4), (4, -12), (8, -24)], 1.6, 1.6, I); return p
if __name__ == '__main__':
    o = Image.new('RGB', (360, 200), (150, 147, 123)); h = hero()
    for r, f in enumerate(((s1, s2, s3), (p1, p2, p3))):
        for i, g in enumerate(f): paste(o, image(g()), i * 120, r * 95 + 4)
    paste(o, h, 0, 54); big(o, 4).save(HERE + '/looks/thumbs.png')

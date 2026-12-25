# One of those he can wake: small, sunk into itself, the head under the edge of the wing, and the frost has grown over it and into the ledge.
from bones import *
W, H = 620, 560

def draw():
    P = Paint(W, H, 57); r = rng(8)
    c = Clay(W, H, 25); c.tube([(300, 250, 92), (330, 330, 120), (350, 400, 96)], 'frost', k=20, flow='around'); c.tube([(262, 250, 60, 10), (206, 286, 46, 20), (196, 344, 34, 26)], 'frost', k=20); c.tube([(192, 330, 25, 34), (176, 372, 14, 36), (178, 410, 3, 36)], 'iron', k=6); c.bump(.6, 20, 3); c.light(amb=.10); c.painted(); c.lines(); P.clay(c, .62)
    w = Clay(W, H, 9); w.blob([(230, 220), (320, 150), (420, 210), (480, 330), (520, 470), (380, 480), (260, 440), (220, 330)], 80, 110, 'frost'); w.light(amb=.08, ao=.3); P.take(w.lit, 7)
    its = []                                       # the frost holds it: from under the body down into the ledge, thick and thin, no two alike
    for x in np.cumsum(r.uniform(6, 34, 18)) + 190:
        if x < 520: its.append(([(x, 380), (x + r.normal(0, 3), 460), (x + r.normal(0, 5), 526)], r.uniform(1.4, 9), r.uniform(.25, .6)))
    P.hairs(its, 'frost', .85)
    group(P, [(380, 330), (460, 380)], 7, (190, 160), 30, (1.05, .74), 31, wob=.04, mat='frost', **{**FLIGHT, 'gain': (.42, .5)}); K = lambda g: {**COVERT, 'gain': g, 'mat': 'frost'}
    for j, (ln, n, l, an, g) in enumerate([([(250, 400), (330, 420), (430, 400)], 12, 90, (1.7, 1.0), .45), ([(236, 340), (330, 350), (440, 340)], 13, 92, (1.8, 1.0), .6), ([(232, 280), (330, 280), (430, 280)], 13, 88, (1.9, .95), .72), ([(250, 222), (330, 210), (410, 230)], 12, 80, (2.0, .9), .85), ([(290, 176), (340, 166), (384, 184)], 8, 62, (2.0, .8), .9)]): group(P, ln, n, l, 30, an, 40 + j, wob=.1, **K(g))
    fuzz(P, [(250, 186), (330, 150), (430, 206)], 34, 10, 4, ang=-1.3, spread=.3, width=.9, tone=.9, mat='frost', jit=3)
    return P.finish(tear=1.)

if __name__ == '__main__':
    import sys; save(scene(draw(), W, H, 520), sys.argv[1] if len(sys.argv) > 1 else 'frozen.png')

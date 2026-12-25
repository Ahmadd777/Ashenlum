# Five stuffs, same light from the upper left. Each has to be named without its colour, so the difference lies in the edge, in how the light breaks and in how it wears out.
from bones import *
W, H = 420, 560

def stone():       # breaks in planes: hard edges between flat faces, chips along the edges, nothing round
    c = Clay(W, H, 3); c.blob([(70, 460), (54, 300), (96, 176), (190, 96), (300, 128), (366, 250), (372, 400), (330, 474), (180, 490)], 90, 60, 'stone', smooth=False); ids, e, p = plates(c.h, c.w, 74, 9, .10); r = rng(4); t = r.normal(0, 1, (len(p), 2)); yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4')
    c.z = np.where(c.body, c.z + (t[ids, 0] * (xx - p[ids, 0]) + t[ids, 1] * (yy - p[ids, 1])).astype('f4') * .34, c.z); ids, e, p = plates(c.h, c.w, 19, 11, .2); t = r.normal(0, 1, (len(p), 2)) * (r.random((len(p), 1)) < .3); c.z = np.where(c.body, c.z + (t[ids, 0] * (xx - p[ids, 0]) + t[ids, 1] * (yy - p[ids, 1])).astype('f4') * .16, c.z)
    c.groove([(214, 110), (232, 190), (206, 262), (240, 350), (226, 430)], 4, 16, shade=.8, ends=(.6, 0)); c.groove([(210, 262), (150, 300), (118, 366)], 2.4, 9, shade=.6, ends=(0, 0)); c.bump(.5, 4, 5); c.light(amb=.06); c.painted(brush=.07, long=10); c.lines(); P = Paint(W, H, 3); P.clay(c); return P.finish(tear=.5)

def cloth():       # hangs from two nails: every fold runs out from a nail, narrow and deep there, wide and soft below. The hem is threads
    c = Clay(W, H, 5); c.blob([(66, 92), (120, 124), (210, 142), (300, 118), (354, 82), (364, 240), (344, 400), (358, 470), (296, 450), (252, 502), (196, 458), (128, 490), (90, 440), (76, 300)], 14, 16, 'cloth'); yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4'); h = 0; ws = 0
    for x, y, sd, a0 in ((66, 86, 3, 0.), (354, 76, 8, np.pi)):
        dx, dy = xx / SS - x, yy / SS - y; rr = np.hypot(dx, dy) + 1; th = np.arctan2(dy, dx); n = noise(1, 900, 34, sd, 2)[0]; n2 = noise(1, 900, 90, sd + 1, 1)[0]; q = np.clip((th + .4) / 4 * 899 + 5 * noise(c.h, c.w, 80 * SS, sd + 2, 1), 0, 899); f = np.interp(q, np.arange(900), 1 - 1.5 * np.abs(n)) * 15 + np.interp(q, np.arange(900), n2) * 16; w = 1 / (rr / 100 + .25) ** 2.2; h = h + w * f * np.clip(rr / 150, .12, 1.25) * SS; ws = ws + w
    c.z = np.where(c.body, c.z + nd.gaussian_filter(h / ws, 1.6 * SS), c.z); c.bump(.16, 2.2, 6, sx=.5, sy=2.4); c.light(amb=.10, ao=.9); c.painted(brush=.07, long=40, thick=1.6, mix=.55); c.lines(dark=.5)
    n = noise(c.h, c.w, 24 * SS, 4, 3); c.z = np.where((n > 1.45) & (yy > 300 * SS), EMPTY, c.z); P = Paint(W, H, 5); P.lit = nd.gaussian_filter(c.lit, 3); r = rng(6)
    P.hairs([([(x, 440 + r.uniform(-10, 26)), (x + r.normal(0, 4), 474), (x + r.normal(0, 9), 470 + r.uniform(8, 66))], r.uniform(.8, 2.2), r.uniform(.12, .40)) for x in np.sort(r.uniform(86, 354, 52))], 'cloth', .95); P.clay(c)
    for x, y in ((66, 92), (354, 82)): P.stroke([(x - 9, y - 12), (x + 4, y + 5)], 8, .16, 1., 'iron', dry=0, ends=(1, .4)); P.stroke([(x - 11, y - 13), (x - 5, y - 9)], 4, .6, 1., 'iron', dry=0, ends=(.6, .4))
    return P.finish(tear=.9)

def bone():        # a raven's skull, with the measures taken from a real one: beak .52 of the length, socket .29, braincase .36 high, lower jaw nearly straight
    L, x0, y0 = 366., 26, 330; X = lambda q: [(x0 + p[0] * L, y0 - p[1] * L, *[v * L for v in p[2:3]], *p[3:]) for p in q]; D = lambda x, y: X([(x, y)])[0]; c = Clay(W, H, 7)
    c.tube(X([(.50, -.13, .030), (.30, -.130, .030), (.12, -.115, .022), (.02, -.09, .006)]), 'bone', k=4); c.tube(X([(.50, -.13, .030), (.66, -.12, .034), (.76, -.07, .030)]), 'bone', k=6); c.tube(X([(.50, -.03, .013, 6), (.64, -.045, .012, 8), (.76, -.02, .016, 6)]), 'bone', k=4)
    c.tube(X([(.80, .075, .172), (.70, .10, .150), (.60, .075, .120), (.52, .05, .105)]), 'bone', k=20); c.tube(X([(.53, .045, .112), (.40, .05, .100), (.24, .035, .078), (.10, -.005, .044), (.03, -.05, .018), (.005, -.09, .003)]), 'bone', k=12, p=1.6)
    pit(c, *D(.635, .055), .125 * L, .118 * L, 62, .1); pit(c, *D(.40, .045), .080 * L, .030 * L, 26, -.12); pit(c, *D(.79, -.05), .035 * L, .030 * L, 18, 0)
    c.tube(X([(.52, .155, .016, 20), (.61, .198, .020, 26), (.71, .186, .016, 22)]), 'bone', k=8); c.groove(X([(.50, -.052), (.34, -.060), (.18, -.070), (.05, -.085)]), 2.6, 12, shade=.9, ends=(.2, 0)); c.groove(X([(.505, .15), (.49, .07), (.50, -.02)]), 1.6, 5, shade=.5)
    for q, w, d in [([(.74, .22), (.80, .16), (.82, .08), (.88, .04)], 1.1, 4), ([(.80, .16), (.87, .15)], .9, 3), ([(.30, .10), (.22, .07), (.13, .035)], 1.0, 3), ([(.60, -.12), (.68, -.115)], .9, 3)]: c.groove(X(q), w, d, shade=.7, ends=(.1, .1))
    c.bump(1.1, 40, 2); c.bump(.22, 3.4, 4); c.light(amb=.07); c.painted(brush=.09, long=36); c.lines(); P = Paint(W, H, 7); P.clay(c); return P.finish(tear=.5)

def rust():        # eaten plate: here still smooth, there it lifts off in scabs, and at the edge it is gone. One rivet holds, one hangs, one is a hole
    c = Clay(W, H, 9); c.blob([(84, 130), (330, 96), (350, 150), (338, 300), (352, 452), (250, 470), (96, 462), (78, 300)], 24, 12, 'rust', smooth=False); r = rng(4); bad = step(-.35, .75, noise(c.h, c.w, 74 * SS, 21, 2))
    for cell, sd, amp, th in ((70, 9, 13, .5), (30, 12, 9, .55), (12, 15, 3, .7)): ids, e, p = plates(c.h, c.w, cell, sd, .6); q = r.random(len(p)); c.z = np.where(c.body, c.z - amp * bad * (q[ids] > th) * step(0, 2.2, e), c.z)
    yy, xx = np.mgrid[0:c.h, 0:c.w].astype('f4') / SS; rim_ = np.minimum(np.minimum(xx - 84, 346 - xx), np.minimum(yy - 112, 462 - yy)); hole = (noise(c.h, c.w, 24 * SS, 4, 4) + bad * .7 - np.clip(rim_, 0, 60) / 60 * .9 > 1.15) & c.body; c.z = np.where(hole, EMPTY, c.z)
    for x, y in ((136, 176), (298, 148)): c.tube([(x, y, 16, 16), (x + 1, y + 1, 16, 16)], 'rust', k=3)
    pit(c, 130, 416, 13, 13, 40); c.groove([(136, 200), (142, 270), (138, 340)], 5, 5, shade=.4, ends=(1, 0)); c.bump(.7, 16, 7); c.bump(.16, 2.6, 8); c.light(amb=.07); c.painted(brush=.08, long=8); c.lines(); P = Paint(W, H, 9); P.clay(c); return P.finish(tear=1.4)

def feather():     # one long feather of a big bird: shaft far to one side, the vane parts where it was hurt, down at the root
    P = Paint(W, H, 11); yy, xx = np.mgrid[0:P.h, 0:P.w].astype('f4'); P.lit = np.clip(.80 - (yy / P.h) * .36 + (P.w / 2 - xx) / P.w * .5, .16, .95)
    fuzz(P, [(312, 96), (298, 156)], 70, 44, 3, ang=1.5, spread=.9, tone=.8, jit=5, width=1.); P.feather(322, 50, 1.80, 470, 92, bend=.10, seed=5, **{**FLIGHT, 'split': 5, 'bare': .12, 'shaft': .5, 'streak': .06, 'fray': .03, 'shade': .4, 'lose': 0.}); return P.finish(tear=.6)

if __name__ == '__main__':
    import sys; from concurrent.futures import ProcessPoolExecutor as Ex
    with Ex(5) as ex: ims = [f.result() for f in [ex.submit(q) for q in (stone, cloth, bone, rust, feather)]]
    bg = ash(W * 5, H + 20, lo=.17, hi=.22, light=(.1, .1))
    for i, im in enumerate(ims): lay(bg, im, i * W, 10)
    save(bg, sys.argv[1] if len(sys.argv) > 1 else 'stuffs.png')

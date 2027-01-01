"""The Weigher. What she is made of: dry wicker under a great weight, the irons on her belt, a bill as long as he is tall, and under everything a voice like a bass string.
Her four warnings are four different THINGS, so that an ear needs no practice: wicker that sinks and groans (she goes up) / a bill dragged over wicker, rising (the sweep) /
clacks that come closer together (pecks) / irons that jump on the belt (she hops over to him). Lengths: Docs/Studio/Design/02_foes.md, d."""
from sfx import *

def wicker(sec, rate, k=1., lo=180, hi=3000): # a hundred dry canes that give way one after another
    r = curve(sec, rate) * (1 + .5 * lazy(sec, 14, -1, 1)); ph = np.cumsum(r) / SR; p = ph % 1; c = np.floor(ph).astype(int); am = kit.rng.uniform(.25, 1, c.max() + 2)[c] ** 1.5
    x = fit(rec('guirolong', .42 * k, sec, R(.1, .3), lo, hi, start=None), n(sec)); x = x / (x.std() + 1e-9); q = chunk('guiro', sec, .5 * k, lo, hi); x = x + .6 * q / (q.std() + 1e-9) + .5 * band(noise(sec), 300, 3000, 1)
    y = x * (.06 + np.exp(-p * 9)) * am; y = .8 * moving(y, 310 * k, 120) + moving(y, 640 * k, 200) + .8 * moving(y, 1350 * k, 420); return y / (np.abs(y).max() + 1e-9)
def irons(k=1., gap=.045, count=3): # the belt: small weights that touch
    return mix(*[(mix((die(blow('scrap', .95 * k * R(.9, 1.1), .5), .09), 1, 0), (die(blow('tin', .62 * k * R(.92, 1.08), .5), .11), .6, .001), (die(blow('iron', .5 * k, .3), .06), .4, 0)), R(.6, 1) * .85 ** i, i * gap * R(.8, 1.2)) for i in range(count)])
def low(sec, rate, which=1): # her voice: one bass string, pulled or let go
    y = fit(bend(rec('bassbow', 1., min(5., sec * 2.2 + .5), .35, 40, 1600, which), curve(sec, rate)), n(sec)); return y / (np.abs(y).max() + 1e-9)
def chest(sec, f0, f1, size=1.75): # and the breath round it
    y = say(sec, [(0, f0), (sec, f1)], [(0, 'h'), (sec * .3, 'o'), (sec, 'u')], size, .9, .5, .05, .3, bright=1.1); return y / (np.abs(y).max() + 1e-9)
def big_bill(k=1.): return mix((die(blow('slit', .62 * k, .2), .035), 1, 0), (die(blow('block', .3 * k, .14), .025), .6, 0), (die(blow('boxhard', .75 * k, .14), .04), .6, 0), (die(blow('clave', .33 * k, .1), .018), .3, 0))
def wing(k=1., s=.42): return mix((air(s, [(0, 110 * k), (s * .3, 430 * k), (s, 90 * k)], 1.) * swell(s, .04, s * .8), 1, 0), (air(s, [(0, 260 * k), (s * .3, 900 * k), (s, 220 * k)], .8) * swell(s, .03, s * .7), .6, 0), (die(blow('hide', .62 * k, .5), .1), .6, .01), (cloth(s, 180, 1900, 60, .15), .6, 0))

@sound(-20, 1, .3, 2.2, 4600)
def WeigherTurn(): # 1.5 s after "Next.": one foot, the other foot, and the wicker takes her. His pan goes up
    foot = lambda k: mix((die(blow('hide', .6 * k, .5), .12), 1, 0), (die(blow('boxlow', .8 * k, .3), .08), .7, 0), (wicker(.35, [(0, 60), (.35, 12)]) * swell(.35, .01, .28), .6, .01))
    return mix((foot(1.), .8, 0), (irons(.9), .35, .05), (foot(.85), 1, .42), (irons(.8, count=4), .5, .47), (wicker(1.1, [(0, 50), (1.1, 7)], .85) * swell(1.1, .05, .8), .7, .46), (low(.9, [(0, .8), (.9, .6)]) * swell(.9, .2, .6), .3, .4))
@sound(-18, 4, .12, 1.4, 4200)
def WeigherSquat(): # .50: I GO UP. Everything sinks: the wicker, the string, the breath. Lowest of the four
    s = .50; k = R(.95, 1.05); return mix((wicker(s, [(0, 26), (s, 58)], .78 * k, 170, 2000) * grow(s, .28, 1.3), 1.7, 0), (band(low(s, [(0, 2.1 * k), (s, 1.25 * k)], 2), 90) * grow(s, .3, 1.3), 1., 0), (chest(s, 128 * k, 76 * k, 1.5) * grow(s, .2, 1.4), .8, 0), (die(blow('hide', .7, .3), .05), .2, 0))
@sound(-18, 4, .1, 1.3, 4200)
def WeigherSquatShort(): # .25: the same for every later fall of a string
    s = .25; k = R(.98, 1.08); return mix((wicker(s, [(0, 40), (s, 75)], .8 * k, 170, 2000) * grow(s, .3, 1.2), 1.7, 0), (band(low(s, [(0, 2.2 * k), (s, 1.4 * k)], 2), 90) * grow(s, .35, 1.2), 1., 0), (chest(s, 136 * k, 84 * k, 1.5) * grow(s, .3, 1.2), .8, 0))
@sound(-16, 3, .26, 2., 4800)
def WeigherLeave(): # the pan lets her go: canes snap back, two beats of something the size of a door, irons going away upward
    k = R(.94, 1.06); up = bend(wicker(.5, [(0, 90), (.5, 14)]), np.linspace(1, 1.5, n(.5))); return mix((die(blow('boxlow', .8 * k, .3), .08), .9, 0), (die(blow('hide', .7 * k, .5), .12), .8, 0), (up * swell(len(up) / SR, .005, .3)[:len(up)], .7, 0), (wing(1. * k), 1, .01), (wing(.9 * k, .36), .6, .24), (irons(1.1, .06, 4), .2, .06))
@sound(-17, 3, .2, 2.4, 4200)
def WeigherShadow(): # .70: above him. Nothing, then air that is being pushed down, and her irons shiver in it
    s = .70; k = R(.95, 1.05); g = grow(s, .06, 2., .02); return mix((air(s, [(0, 210 * k), (s, 520 * k)], .7) * g, 1, 0), (air(s, [(0, 620 * k), (s, 1300 * k)], .35) * g, .6, 0), (chunk('chain', s, .5, 300, 2600) * lazy(s, 26, .1, 1) * g, .45, 0), (low(s, [(0, .7), (s, 1.15 * k)]) * g, .45, 0))
@sound(-15, 3, .1, 1.3, 5200)
def WeigherFall():  # .17, and the landing cuts it
    s = .20; k = R(.94, 1.06); return mix((air(s, [(0, 1500 * k), (s, 420)], .6) * swell(s, .012, .03), 1, 0), (air(s, [(0, 420), (s, 160)], 1.) * swell(s, .01, .03), 1, 0), (cloth(s, 240, 2400, 110, .1), .6, 0), (low(s, [(0, 1.9), (s, 1.1)], 3) * swell(s, .01, .04), .35, 0))
@sound(-10, 4, .3, 2.4, 5200, snap=1.1)
def WeigherLand():  # the heaviest thing before the King: a body, a whole basket, four irons, and the rope takes it
    k = R(.88, 1.02); dry = mix((blow('hide', .6 * k, .8), 1.2, 0), (blow('boxhard', .5 * k, .5), .9, 0), (blow('boxlow', .7 * k, .5), .8, 0), (blow('crack', .36 * k, .25, lo=160), .5, 0), (blow('slit', .42 * k, .3), .7, 0))
    return mix((drive(dry / 2.2, 2.6), 1, 0), (sub(44 * k, 1.5, .36), .28, 0), (die(blow('big', .78 * k, 1.8), .6), .6, .003), (wicker(.9, [(0, 150), (.25, 60), (.9, 9)], .8) * hit(.9, .004, .26), 1., .006), (irons(.72 * k, .05, 5), .55, .012), (debris(.7, 18, 'guirohit', 180, 2600, .3, (.4, 1.1)), .45, .03), (rope(1.1, [(0, 50), (1.1, 6)], .24, 90, 1300) * hit(1.1, .03, .4), .35, .05))
@sound(-20, 3, .12, 1.3, 4800)
def WeigherStuck(): # the bill is in the wicker and she pulls: three tugs in .85 s, asked for again as long as it holds
    def tug(k): s = .2; return mix((wicker(s, [(0, 30), (s, 110)], k) * swell(s, .1, .05), 1, 0), (low(s, [(0, 1.1), (s, 1.6)], 3) * swell(s, .08, .06), .5, 0), (chest(s, 120, 86, 1.5) * swell(s, .03, .1), .3, .05), (die(blow('box', .9 * k, .2), .05), .4, .17))
    return mix((tug(1.), .8, 0), (tug(1.12), 1, R(.25, .29)), (tug(.94), .9, R(.55, .6)), (irons(1., .05, 3), .18, .2), (irons(1.1, .05, 2), .15, .5))
@sound(-19, 3, .16, 1.5, 5000)
def WeigherFree():  # it comes out with a crack
    k = R(.94, 1.06); return mix((die(blow('crack', .6 * k, .2, lo=200), .04), .7, 0), (big_bill(.9 * k), .7, .002), (wicker(.3, [(0, 130), (.3, 14)]) * hit(.3, .004, .1), .8, .004), (debris(.35, 7, 'guirohit', 250, 2600), .3, .03), (air(.3, [(0, 220), (.3, 520)], .8) * swell(.3, .03, .2), .4, .02))
@sound(-17, 4, .08, 1.2, 5600)
def WeigherDraw():  # .50: THE SWEEP. The bill is dragged back over the canes, faster and higher, dry and near. Brightest of the four
    s = .50; k = R(.95, 1.05); g = grow(s, .3, 1.1); x = bend(fit(rec('guirolong', .42, 1.4, .1, 220, 4500, start=None), n(1.4)), slide(s, [(0, .8 * k), (s, 2.1 * k)])); x = fit(x, n(s)); return mix((moving(x, slide(s, [(0, 420 * k), (s, 1450 * k)]), 600) / .35 * g, 1.1, 0), (moving(x, slide(s, [(0, 900 * k), (s, 2400 * k)]), 900) * g, .6, 0), (chunk('brick', s, .35, 180, 1200) * lazy(s, 30, .2, 1) * g, 1., 0), (dry(s, (34, 110), .7) * g, .2, 0), (die(blow('slit', .5, .15), .03), .3, 0))
@sound(-17, 4, .08, 1.2, 5600)
def WeigherDrawShort(): # .26: every later sweep of a string
    s = .26; k = R(1., 1.1); g = grow(s, .4, 1.); x = bend(fit(rec('guirolong', .42, 1.2, .1, 220, 4500, start=None), n(1.2)), slide(s, [(0, 1.1 * k), (s, 2.3 * k)])); x = fit(x, n(s)); return mix((moving(x, slide(s, [(0, 600 * k), (s, 1600 * k)]), 600) / .35 * g, 1.1, 0), (moving(x, slide(s, [(0, 1200 * k), (s, 2600 * k)]), 900) * g, .6, 0), (chunk('brick', s, .38, 200, 1300) * lazy(s, 30, .2, 1) * g, 1., 0), (dry(s, (60, 120), .7) * g, .2, 0))
@sound(-15, 4, .16, 1.5, 5200)
def WeigherSweep(): # .24 along the floor, all of her behind it
    k = R(.92, 1.08); s = .32; return mix((air(s, [(0, 420), (.07, 1250 * k), (s, 260)], .7) * swell(s, .016, .24), 1, 0), (air(s, [(0, 130), (.08, 380), (s, 110)], 1.) * swell(s, .014, .26), 1.1, 0), (wicker(s, [(0, 190), (s, 70)], 1.15) * swell(s, .01, .2), .7, 0), (die(blow('hide', .8 * k, .4), .09), .6, 0), (chest(s, 128, 74, 1.5) * swell(s, .02, .22), .3, .01), (irons(1., .05, 3), .15, .08))
@sound(-17, 4, .08, 1.2, 5400)
def WeigherPeckTell(): # .38: clack .. clack . clack clack. Count it
    k = R(.95, 1.05); q = (0, .145, .245, .315, .355); return mix(*[(big_bill((.92 + .05 * i) * k), .45 + .14 * i, a) for i, a in enumerate(q)], (low(.37, [(0, 1.), (.37, 1.5)], 3) * grow(.37, .2, 1.3), .3, 0))
@sound(-15, 5, .14, 1.3, 5400, snap=1.1)
def WeigherPeck():  # .11: the bill and the canes, short enough that three stay three
    k = R(.9, 1.1); return mix((big_bill(.82 * k), 1, 0), (die(blow('hide', .85 * k, .3), .06), .9, 0), (wicker(.16, [(0, 170), (.16, 60)]) * hit(.16, .003, .045), .7, .002), (air(.14, [(0, 800 * k), (.14, 260)], .8) * swell(.14, .006, .11), .6, 0))
@sound(-17, 4, .12, 1.5, 6000)
def WeigherHopTell(): # .40: SHE COMES OVER. The belt jumps twice, the second time harder, and a short breath in
    k = R(.95, 1.05); s = .40; return mix((irons(.95 * k, .035, 2), .6, 0), (irons(1.05 * k, .028, 3), .75, .17), (irons(1.16 * k, .02, 4), 1., .29), (air(s, [(0, 300), (s, 800 * k)], .7) * grow(s, .2, 1.3), .35, 0))[:n(s + .03)] * np.minimum(1, (n(s + .03) - np.arange(n(s + .03))) / n(.05))
@sound(-15, 3, .24, 1.9, 5200, snap=1.9)
def WeigherHopLand(): # lighter than the fall: feet, not a body
    k = R(.92, 1.06); return mix((drive(mix((blow('hide', .72 * k, .5), 1.1, 0), (blow('boxlow', .85 * k, .35), .8, 0), (blow('boxhard', .7 * k, .3), .6, .018)) / 2, 2.2), 1, 0), (wicker(.6, [(0, 120), (.6, 10)], .9) * hit(.6, .004, .16), .7, .004), (irons(.85, .045, 3), .35, .02), (sub(54, .7, .18), .18, 0))
@sound(-16, 4, .16, 1.5, 5200)
def WeigherHurt():  # not a scream: the string is struck, and canes crack
    k = R(.9, 1.1); s = R(.34, .42); return mix((low(s, [(0, 2.3 * k), (.05, 2.7 * k), (s, 1.3 * k)], int(rng.integers(1, 5))) * swell(s, .006, s * .7), 1, 0), (chest(s, 176 * k, 92 * k, 1.45) * swell(s, .008, s * .7), .7, 0), (wicker(.25, [(0, 140), (.25, 20)]) * hit(.25, .003, .07), .5, 0), (irons(1., .04, 3), .25, .02))
@sound(-15, 3, .26, 1.9, 5600, snap=1.1)
def WeigherIron():  # an iron he knocked into her: iron first, then flesh, then the breath
    k = R(.9, 1.06); return mix((irons(.7 * k, .03, 2), .8, 0), (die(blow('scrap', .6 * k, .8), .16), .7, 0), (strike(wet(k) + body(k), .8, k, 2.3, .2), .8, .006), (low(.4, [(0, 2.2), (.4, 1.1)], 2) * swell(.4, .01, .3), .4, .03))
@sound(-14, 2, .34, 2.8, 4800)
def WeigherPart():  # 1.2 s in which nothing hurts: a strand of the rope goes, the scales drop a hand's width, she answers
    k = R(.95, 1.05); return mix((die(blow('crack', .42 * k, .3, lo=150), .07), .9, 0), (die(blow('basspizz', .5 * k, 1., which=3), .3), .8, 0), (rope(.9, [(0, 90), (.3, 24), (.9, 9)], .26, 100, 1800) * swell(.9, .005, .7), .8, .01), (die(blow('hide', .55, .7), .2), .9, .2), (irons(.75, .06, 5), .5, .22), (wicker(.8, [(0, 90), (.8, 8)], .8) * swell(.8, .01, .6), .6, .2), (low(1.1, [(0, .9), (.25, 1.5 * k), (1.1, .75)], 2) * swell(1.1, .12, .7), 1., .34), (chest(1., 84, 62, 1.9) * swell(1., .15, .6), .5, .38))
@sound(-18, 4, .34, 2.6, 5200)
def IronOff():      # the belt, one iron at a time: a hook, a hand's width of nothing, and it lies down in the wicker. The pan goes up a little
    k = R(.96, 1.04); return mix((die(blow('tin', 1. * k, .2), .03), .4, 0), (die(blow('scrap', 1.2 * k, .2), .03), .25, .02), (die(blow('scrap', .58 * k, .9), .17), .9, .13), (die(blow('iron', .32 * k, .6), .12), .6, .13), (die(blow('hide', .75 * k, .4), .1), .9, .13), (die(blow('boxlow', .9 * k, .3), .07), .6, .132), (wicker(.45, [(0, 70), (.45, 10)]) * swell(.45, .01, .35), .5, .15))
@sound(-22, 1, .4, 3.4, 3600)
def WeigherEnd():   # she is lighter than he is. 2.6 s: canes that carry nothing any more, one slow pair of wings, the string very soft and no longer low
    s = 2.9; return mix((wicker(1.5, [(0, 34), (1.5, 5)], 1.25) * swell(1.5, .1, 1.2), .5, 0), (low(s, [(0, .98), (s, 1.02)], 4) * swell(s, .7, 1.7), .6, .1), (rec('bassup', .75, s, .3, 150, 1300, 3) * swell(s, 1., 1.6), .5, .25), (breath(1.3, .5, .7, 'hu', 1.5, .3), .5, .1), *[(wing(.8, .6), .5 - .1 * i, .5 + .8 * i) for i in range(3)])
@sound(-27, 4, .3, 2.4, 3800)
def PanCreak():     # the scales move and nobody fights: rope over a beam, wicker under it
    s = R(.9, 1.2); return mix((rope(s, [(0, R(6, 9)), (s * .45, R(16, 24)), (s, 5)], R(.18, .24), 90, 1500) * swell(s, s * .35, s * .5), 1, 0), (wicker(s, [(0, 8), (s * .5, 22), (s, 6)], .8) * swell(s, s * .4, s * .5), .5, .04))
@sound(-20, 3, .24, 2., 4800)
def PanRise():      # she landed, and his pan is torn upward with him on it
    k = R(.94, 1.06); s = .42; return mix((bend(chunk('ratchet', .9, .5, 200, 3200), slide(s, [(0, 1.5 * k), (s, .7)])) * swell(s, .01, .25)[:n(s)], .6, 0), (air(s, [(0, 180), (.12, 620 * k), (s, 240)], .9) * swell(s, .015, .33), 1, 0), (rope(s, [(0, 90), (s, 20)], .3) * swell(s, .01, .3), .6, 0), (die(blow('boxlow', .9, .3), .08), .5, .30), (wicker(.3, [(0, 80), (.3, 14)]) * swell(.3, .005, .24), .4, .31))
@sound(-20, 8, .16, 1.5, 4400)
def VoiceWeigher(): # "Next." A tired woman the size of a house
    return syll(R(.17, .25), R(84, 112), 'nmhmb', 'eoau', 'moun', 1.32, .7, .35, .04, .25, 1.15, 'bassbow', (1.0, 1.3), .7, drop=(.76, .92))

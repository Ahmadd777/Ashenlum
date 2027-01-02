"""The Weigher. What she is made of: dry wicker under a great weight, the irons on her belt, a bill as long as he is tall, and under everything a voice like a bass string.
Her four warnings are four different THINGS, so that an ear needs no practice: wicker that sinks and groans (she goes up) / a bill dragged over wicker, rising (the sweep) /
clacks that come closer together (pecks) / irons that jump on the belt (she hops over to him). Lengths: Docs/Studio/Design/02_foes.md, d."""
from sfx import *

def wicker(sec, rate, k=1., lo=180, hi=3000): # a hundred dry canes that give way one after another
    r = curve(sec, rate) * (1 + .5 * lazy(sec, 14, -1, 1)); ph = np.cumsum(r) / SR; p = ph % 1; c = np.floor(ph).astype(int); am = kit.rng.uniform(.25, 1, c.max() + 2)[c] ** 1.5
    x = fit(rec('guirolong', .42 * k, sec, R(.1, .3), lo, hi, start=None), n(sec)); x = x / (x.std() + 1e-9); q = chunk('guiro', sec, .5 * k, lo, hi); x = x + .6 * q / (q.std() + 1e-9) + .5 * band(noise(sec), 300, 3000, 1)
    y = x * (.06 + np.exp(-p * 9)) * am; y = .8 * moving(y, 310 * k, 120) + moving(y, 640 * k, 200) + .8 * moving(y, 1350 * k, 420); return y / (np.abs(y).max() + 1e-9)
def irons(k=1., gap=.045, count=3): # the belt: small weights that touch. Held by leather, so they knock and do NOT ring: the ring belongs to WeigherCount alone
    return mix(*[(mix((die(blow('scrap', .95 * k * R(.9, 1.1), .2, hi=620), .028), 1, 0), (die(blow('boxlow', 1.5 * k, .15), .03), .7, .001), (die(blow('slit', .5 * k, .12, hi=900), .02), .5, 0), (die(blow('hidesoft', 1.5 * k, .15), .03), .5, .003)), R(.6, 1) * .85 ** i, i * gap * R(.8, 1.2)) for i in range(count)])
def clang(f, a=1.): # an iron that hangs free: a brake drum on its rope, one tone (recorded at 679), bowed iron (1053) as its long breath, and the knuckle of another iron that starts it
    y = rec('plate', f / 679., 1.8, which=2); b = rec('ironbow', f / 1053., 1.9, .5, start=None, which=0) * np.exp(-t(1.9) / .42)[:n(1.9)] * np.minimum(1, t(1.9) / .004)
    return mix((y * np.exp(-np.arange(len(y)) / SR / .9), 1., 0), (b, .42, .001), (die(blow('iron', R(1.1, 1.3), .1, lo=900), .012), .30, 0), (die(blow('scrap', .8, .1, hi=900), .02), .35, 0)) * a
TAP = .14           # seconds between the two taps of count2. The picture has .054; that melts into one, see HANDOFF.md
def low(sec, rate, which=1): # her voice: one bass string, pulled or let go
    y = fit(bend(rec('bassbow', 1., min(5., sec * 2.2 + .5), .35, 40, 1600, which), curve(sec, rate)), n(sec)); return y / (np.abs(y).max() + 1e-9)
def chest(sec, f0, f1, size=1.75): # and the breath round it
    y = say(sec, [(0, f0), (sec, f1)], [(0, 'h'), (sec * .3, 'o'), (sec, 'u')], size, .9, .5, .05, .3, bright=1.1); return y / (np.abs(y).max() + 1e-9)
def big_bill(k=1.): return mix((die(blow('slit', .62 * k, .2), .035), 1, 0), (die(blow('block', .3 * k, .14), .025), .6, 0), (die(blow('boxhard', .75 * k, .14), .04), .6, 0), (die(blow('clave', .33 * k, .1), .018), .3, 0))
def wing(k=1., s=.42): return mix((air(s, [(0, 110 * k), (s * .3, 430 * k), (s, 90 * k)], 1.) * swell(s, .04, s * .8), 1, 0), (air(s, [(0, 260 * k), (s * .3, 900 * k), (s, 220 * k)], .8) * swell(s, .03, s * .7), .6, 0), (die(blow('hide', .62 * k, .5), .1), .6, .01), (cloth(s, 180, 1900, 60, .15), .6, 0))

@sound(-20, 1, .3, 2.2, 4600)
def WeigherTurn(): # back_turn, .60: one foot, the other at .36, and the wicker takes her. His pan goes up
    foot = lambda k: mix((die(blow('hide', .6 * k, .5), .12), 1, 0), (die(blow('boxlow', .8 * k, .3), .08), .7, 0), (wicker(.35, [(0, 60), (.35, 12)]) * swell(.35, .01, .28), .6, .01))
    return mix((foot(1.), .7, .02), (irons(.9), .35, .07), (foot(.85), 1, .36), (irons(.8, count=4), .5, .41), (wicker(1.1, [(0, 50), (1.1, 7)], .85) * swell(1.1, .05, .8), .7, .40), (low(.9, [(0, .8), (.9, .6)]) * swell(.9, .2, .6), .3, .36))
@sound(-18, 4, .12, 1.4, 4200)
def WeigherSquat(): # .50: I GO UP. Everything sinks: the wicker, the string, the breath. Lowest of the four
    s = .50; k = R(.95, 1.05); return mix((moving(wicker(s, [(0, 26), (s, 58)], .78 * k, 170, 2000), slide(s, [(0, 760 * k), (s, 250 * k)]), 420) * grow(s, .28, 1.3), 2.6, 0), (band(low(s, [(0, 2.1 * k), (s, 1.25 * k)], 2), 90) * grow(s, .3, 1.3), 1., 0), (chest(s, 128 * k, 76 * k, 1.5) * grow(s, .2, 1.4), .8, 0), (die(blow('hide', .7, .3), .05), .2, 0))
@sound(-18, 4, .1, 1.3, 4200)
def WeigherSquatShort(): # .25: the same for every later fall of a string
    s = .25; k = R(.98, 1.08); return mix((moving(wicker(s, [(0, 40), (s, 75)], .8 * k, 170, 2000), slide(s, [(0, 760 * k), (s, 260 * k)]), 420) * grow(s, .3, 1.2), 2.6, 0), (band(low(s, [(0, 2.2 * k), (s, 1.4 * k)], 2), 90) * grow(s, .35, 1.2), 1., 0), (chest(s, 136 * k, 84 * k, 1.5) * grow(s, .3, 1.2), .8, 0))
@sound(-16, 3, .12, 1.1, 4800)
def WeigherLeave(): # clip leave, .42: the pan lets her go: canes snap back, two beats of something the size of a door, the second already far up. Over at .36: in part 3 her shadow speaks .30 after it
    k = R(.94, 1.06); up = bend(wicker(.3, [(0, 90), (.3, 20)]), np.linspace(1, 1.5, n(.3))); y = mix((die(blow('boxlow', .8 * k, .3), .07), .9, 0), (die(blow('hide', .7 * k, .4), .09), .8, 0), (up * swell(len(up) / SR, .005, .2)[:len(up)], .7, 0), (wing(1. * k, .26), 1, .01), (wing(.95 * k, .2), .55, .17), (irons(1.1, .05, 3), .15, .05)); return die(y, .05, .27)[:n(.45)]
@sound(-17, 3, .2, 2.4, 4200)
def WeigherShadow(): # .70 (part 1): above him. Nothing, then air that is being pushed down, and her irons shiver in it. It ends where she falls
    return _shadow(.70)
@sound(-17, 3, .2, 2.4, 4200)
def WeigherShadowShort(): # .53 and .51 s out of sight in parts 2 and 3
    return _shadow(.52)
def _shadow(s):
    k = R(.95, 1.05); g = grow(s, *((.06, 2.) if s > .6 else (.16, 1.4)), .02); return mix((air(s, [(0, 210 * k), (s, 520 * k)], .7) * g, 1, 0), (air(s, [(0, 620 * k), (s, 1300 * k)], .35) * g, .6, 0), (chunk('chain', s, .5, 300, 2600) * lazy(s, 26, .1, 1) * g, .45, 0), (low(s, [(0, .7), (s, 1.15 * k)]) * g, .45, 0))
@sound(-15, 3, .1, 1.3, 5200)
def WeigherFall():  # .17, and the landing cuts it
    s = .20; k = R(.94, 1.06); return mix((air(s, [(0, 1500 * k), (s, 420)], .6) * swell(s, .012, .03), 1, 0), (air(s, [(0, 420), (s, 160)], 1.) * swell(s, .01, .03), 1, 0), (cloth(s, 240, 2400, 110, .1), .6, 0), (low(s, [(0, 1.9), (s, 1.1)], 3) * swell(s, .01, .04), .35, 0))
@sound(-10, 4, .2, 1.8, 5200, snap=1.1)
def WeigherLand():  # the heaviest thing before the King: a body, a whole basket, straw, and the rope takes it. In .15 s the next thing has to be heard: the weight stays under it, the noise does not
    k = R(.88, 1.02); dry = mix((blow('hide', .6 * k, .8), 1.2, 0), (blow('boxhard', .5 * k, .5), .9, 0), (blow('boxlow', .7 * k, .5), .8, 0), (blow('crack', .36 * k, .25, lo=160), .5, 0), (blow('slit', .42 * k, .3), .7, 0))
    return mix((drive(die(dry, .1, .03) / 2.2, 2.6), 1, 0), (sub(44 * k, 1.2, .3), .28, 0), (band(die(blow('big', .78 * k, 1.5), .35), None, 260), .6, .003), (wicker(.5, [(0, 150), (.2, 60), (.5, 12)], .8) * hit(.5, .004, .1), 1., .006), (irons(.72 * k, .05, 4), .4, .012), (debris(.3, 14, 'guirohit', 180, 2600, .3, (.4, 1.1)), .45, .02), (rope(.9, [(0, 50), (.9, 6)], .24, 90, 700) * hit(.9, .03, .25), .3, .05))
def tug(k, s=.14): return mix((wicker(s, [(0, 34), (s, 130)], k) * swell(s, s * .55, .03), 1, 0), (low(s, [(0, 1.1), (s, 1.6)], 3) * swell(s, s * .5, .04), .5, 0), (chest(s, 120, 86, 1.5) * swell(s, .02, .06), .3, .02), (die(blow('box', .9 * k, .15), .035), .4, s - .02))
@sound(-20, 3, .1, 1.1, 4800)
def WeigherStuck(): # clip stuck, .55: the bill is in the wicker and she pulls, three times, each stronger
    return mix((tug(1.), .6, .03), (tug(1.06), .8, .165), (tug(.94, .16), 1, .31), (irons(1., .05, 2), .15, .2), (irons(1.1, .05, 2), .15, .36))
@sound(-20, 3, .12, 1.2, 4800)
def WeigherStuckLong(): # clip stuck_long, 1.225: three tugs, and then she has to get her breath: he has time
    a = .30; return mix((tug(1., .17), .6, .04), (tug(1.06, .18), .8, .21), (tug(.94, .2), 1, .395), (irons(1.1, .05, 2), .15, .45), (chest(a, 104, 70, 1.7) * swell(a, .05, .2), .55, .68), (chest(.2, 74, 96, 1.7) * swell(.2, .1, .08), .25, 1.0))
@sound(-19, 3, .16, 1.5, 5000)
def WeigherFree():  # it comes out with a crack
    k = R(.94, 1.06); return mix((die(blow('crack', .6 * k, .2, lo=200), .04), .7, 0), (big_bill(.9 * k), .7, .002), (wicker(.3, [(0, 130), (.3, 14)]) * hit(.3, .004, .1), .8, .004), (debris(.35, 7, 'guirohit', 250, 2600), .3, .03), (air(.3, [(0, 220), (.3, 520)], .8) * swell(.3, .03, .2), .4, .02))
@sound(-17, 4, .08, 1.2, 5600)
def WeigherDraw():  # .50: THE SWEEP. The bill is dragged back over the canes, faster and higher, dry and near. Brightest of the four
    s = .50; k = R(.95, 1.05); g = grow(s, .3, 1.1); x = bend(fit(rec('guirolong', .42, 1.4, .1, 220, 4500, start=None), n(1.4)), slide(s, [(0, .8 * k), (s, 2.1 * k)])); x = fit(x, n(s)); return mix((moving(x, slide(s, [(0, 420 * k), (s, 1450 * k)]), 600) / .35 * g, 1.1, 0), (moving(x, slide(s, [(0, 900 * k), (s, 2400 * k)]), 900) * g, .6, 0), (chunk('brick', s, .35, 180, 1200) * lazy(s, 30, .2, 1) * g, 1., 0), (dry(s, (34, 110), .7) * g, .2, 0), (die(blow('slit', .5, .15), .03), .3, 0))
@sound(-17, 4, .08, 1.2, 5600)
def WeigherDrawShort(): # .26: every later sweep of a string
    s = .26; k = R(1., 1.1); g = grow(s, .4, 1.); x = bend(fit(rec('guirolong', .42, 1.2, .1, 220, 4500, start=None), n(1.2)), slide(s, [(0, 1.1 * k), (s, 2.3 * k)])); x = fit(x, n(s)); return mix((moving(x, slide(s, [(0, 600 * k), (s, 1600 * k)]), 600) / .35 * g, 1.1, 0), (moving(x, slide(s, [(0, 1200 * k), (s, 2600 * k)]), 900) * g, .6, 0), (chunk('brick', s, .38, 200, 1300) * lazy(s, 30, .2, 1) * g, 1., 0), (dry(s, (60, 120), .7) * g, .2, 0))
@sound(-15, 4, .07, .8, 5200)
def WeigherSweep(): # .24 along the floor, all of her behind it, and the straw brakes her. Over at .32: the next warning begins at .33
    k = R(.92, 1.08); s = .27; return mix((air(s, [(0, 420), (.06, 1250 * k), (s, 260)], .7) * swell(s, .014, .2), 1, 0), (air(s, [(0, 130), (.07, 380), (s, 110)], 1.) * swell(s, .012, .2), 1.1, 0), (wicker(s, [(0, 190), (s, 70)], 1.15) * swell(s, .01, .16), .7, 0), (die(blow('hide', .8 * k, .3), .06), .6, 0), (chest(.22, 128, 74, 1.5) * swell(.22, .02, .14), .3, .01), (chunk('sand', .09, .4, 300, 2600) * hit(.09, .008, .03), .45, .235))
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
@sound(-15, 3, .14, 1.3, 4200, snap=1.1)
def WeigherIron():  # an iron he knocked into her: dead iron on flesh, then the breath. It does not ring, flesh holds it
    k = R(.9, 1.06); return mix((die(blow('scrap', .6 * k, .3, hi=800), .05), 1., 0), (irons(.7 * k, .03, 2), .6, 0), (strike(wet(k) + body(k), .8, k, 2.3, .2), .9, .004), (low(.4, [(0, 2.2), (.4, 1.1)], 2) * swell(.4, .01, .3), .4, .03))
@sound(-14, 2, .22, 2.2, 4800)
def WeigherPart():  # clip cry, 1.20: a strand of the rope goes, at .23 she answers, and stamps at .70 and .94
    k = R(.95, 1.05); st = lambda q: mix((die(blow('hide', .58 * q, .6), .12), 1, 0), (die(blow('boxlow', .8 * q, .3), .07), .7, 0), (wicker(.25, [(0, 130), (.25, 16)], .85) * hit(.25, .004, .08), .6, .004), (irons(.8 * q, .03, 3), .4, .01))
    return mix((die(blow('crack', .42 * k, .3, lo=150), .07), .8, 0), (die(blow('basspizz', .5 * k, 1., which=3), .2), .7, 0), (rope(.5, [(0, 90), (.2, 24), (.5, 9)], .26, 100, 1800) * swell(.5, .005, .4), .7, .01), (low(.9, [(0, .9), (.15, 1.5 * k), (.9, .75)], 2) * swell(.9, .05, .6), 1.1, .21), (chest(.8, 92, 62, 1.9) * swell(.8, .06, .5), .6, .22), (st(1.), .8, .70), (st(.92), 1, .94))
@sound(-20, 4, .16, 1.5, 3600)
def IronOff():      # dead, .6 1.2 1.8 2.4: her bill lifts one iron off its hook and throws it. Leather, a knock, and it turns once in the air (.45 s)
    k = R(.95, 1.05); fly = lambda a: air(.2, [(0, 190 * a), (.09, 430 * a), (.2, 170 * a)], .9) * swell(.2, .08, .1)
    return mix((die(blow('boxlow', 1.3 * k, .2), .03), .7, 0), (die(blow('scrap', .8 * k, .2, hi=600), .03), .8, .004), (die(blow('clave', .33 * k, .1), .015), .25, 0), (cloth(.14, 220, 1600, 60, .2), .5, .01), (fly(k), .55, .05), (fly(.9 * k), .5, .25))
@sound(-22, 1, .4, 3.4, 3600)
def WeigherEnd():   # she is lighter than he is. 2.6 s: canes that carry nothing any more, one slow pair of wings, the string very soft and no longer low
    s = 2.9; return mix((wicker(1.5, [(0, 34), (1.5, 5)], 1.25) * swell(1.5, .1, 1.2), .5, 0), (low(s, [(0, .98), (s, 1.02)], 4) * swell(s, .7, 1.7), .6, .1), (rec('bassup', .75, s, .3, 150, 1300, 3) * swell(s, 1., 1.6), .5, .25), (breath(1.3, .5, .7, 'hu', 1.5, .3), .5, .1), *[(wing(.8, .6), .5 - .1 * i, .5 + .8 * i) for i in range(3)])
# ── her mind ──
@sound(-12, 3, .22, 2.2, 7000)
def WeigherCount():    # count1: one iron, one clang. The only clean tone in the whole fight, 880 Hz: "one"
    return clang(880., R(.97, 1.))
@sound(-11, 3, .22, 2.2, 7600)
def WeigherCountTwo(): # count2: the same iron, and a second one a fourth higher, 1175 Hz, harder: "two. I know you"
    return two(TAP)
def two(gap): # the first is stopped short before the second falls (12 dB), or both melt into one
    a = clang(880.); u = t(len(a) / SR)[:len(a)]; g = 10 ** (np.interp(u, (0, .012, gap - .004, gap + .02, .3), (0, 0, -12, -12, -7)) / 20); return mix((a[:len(g)] * g, .9, 0), (clang(1174.7), 1.05, gap))
@sound(-12, 3, .12, 1.8, 7000)
def WeigherEye():      # an answer, from the frame she leaves: 0 to .30 a lid of wicker opens in the shadow under him, at .30 the same iron, and .12 s of something sliding off. Count two goes up, A to D; this comes back to the A, 880 Hz, dry and near, with a foot of weight under it. Weight and slide are kept small: louder they made it .81 like her peck
    k = R(.96, 1.04); s = .30; g = grow(s, .2, 1.3); lid = mix((wicker(s, [(0, 16), (s, 62)], .8 * k, 200, 2400) * g, .8, 0), (moving(rope(s, [(0, 24), (s, 90)], .3 * k, 140, 2200), slide(s, [(0, 380), (s, 900 * k)]), 260) * g, 1.1, 0), (air(s, [(0, 300), (s, 1000 * k)], .5) * g, .9, 0))[:n(s)]
    lid = lid / np.abs(lid).max() * np.clip((s - t(s)) / .008, 0, 1); slid = air(.2, [(0, 760 * k), (.12, 360), (.2, 200)], .7) * swell(.2, .02, .14); return mix((lid, .40, 0), (clang(880.), 1., s), (band(die(blow('hide', .8 * k, .3), .07), None, 130), .25, s), (slid / np.abs(slid).max(), .05, s + .03))
def net_rope(s, a, b, k=1.): return rope(s, [(0, a), (s, b)], .24 * k, 90, 1500)
# not in the game (كريم took the net rule out), wavs in unused/. Was @sound(-17.5, 3, .1, 1.3, 3400)
def NetTremble():      # from her leaving to her landing, 1.29 (parts 2, 3: speed 1.15, 1.17): the whole net under him begins to shiver, faster and harder. Ropes and a slack string, no iron
    s = 1.29; k = R(.95, 1.05); u = t(s)[:n(s)]; ph = np.cumsum(np.interp(u, (0, s), (7 * k, 19 * k))) / SR; sh = .25 + .75 * (.5 - .5 * np.cos(2 * np.pi * ph)) ** 1.5; g = grow(s, .16, 1.2)[:n(s)]
    return mix(((moving(net_rope(s, 26, 90, k), slide(s, [(0, 320), (s, 1000 * k)]), 300)[:n(s)] * 2.2 + net_rope(s, 18, 60, .8 * k)[:n(s)] * .6) * sh * g, 1., 0), (low(s, [(0, .8), (s, 1.5 * k)], 3)[:n(s)] * sh * g, .7, 0), (chunk('cabasa', s, .4, 200, 1800)[:n(s)] * sh * g, .35, 0))
# not in the game (كريم took the net rule out), wavs in unused/. Was @sound(-12, 3, .16, 1.6, 4200, snap=1.1)
def NetStruck():       # the pan hits the net: a deep slap, every rope pulled tight at once, and it throws him up: the ropes climb for .3 s
    k = R(.94, 1.05); s = .36; up = mix((moving(net_rope(s, 150, 40, k), slide(s, [(0, 240), (s, 900 * k)]), 260) * swell(s, .03, .22), 1.3, 0), (air(s, [(0, 200), (.2, 760 * k), (s, 1100 * k)], .7) * swell(s, .07, .2), 1., 0), (low(s, [(0, 1.1), (s, 2.6 * k)], 3) * swell(s, .02, .2), .8, 0))
    return mix((drive(mix((die(blow('hide', .48 * k, .7), .13), 1.2, 0), (die(blow('skinopen', .55 * k, .6), .12), 1., 0), (die(blow('basspizz', .5 * k, .8, which=3), .12), .9, .001), (die(blow('crack', .4 * k, .2, lo=150), .05), .6, .001), (die(blow('slit', .45 * k, .2), .04), .6, .001), (die(blow('clap', .42 * k, .3), .05), .9, .002), (die(blow('solo', .5 * k, .3), .05), .6, .012)) / 2, 2.4), 1, 0), (sub(46 * k, .5, .13), .3, 0), (up / np.abs(up).max(), .85, .05), (net_rope(.7, 60, 8, .8) * hit(.7, .03, .22), .35, .3))
@sound(-13, 3, .05, .7, 3000)
def WeigherOutwitted():# outwitted, .40: her breath goes in, the irons knock dead, once, and there is nothing: no tail, no room
    k = R(.95, 1.05); s = .07; br = mix((air(s, [(0, 260), (s, 620 * k)], .5), .7, 0), (chest(s, 92, 120, 1.5), .4, 0))[:n(s)] * np.minimum(1, t(s) / .02) * np.clip((s - t(s)) / .006, 0, 1)
    return mix((br, .55, 0), (drive(mix((die(blow('scrap', .5 * k, .2, hi=480), .03), 1.2, 0), (die(blow('boxlow', .75 * k, .2), .035), 1., .002), (die(blow('hide', .8 * k, .2), .035), .8, 0), (die(blow("slit", .42 * k, .1, hi=900), .014), .5, .001)), 1.8), 1, .07))[:n(.22)]
def _far(s, k): # she leans OUT: the rope takes her weight and its tone climbs, the breath goes in. The near one sinks
    g = grow(s, .3, 1.1); r = rope(s, [(0, 34), (s, 150)], .3 * k, 140, 2200); return mix((moving(r, slide(s, [(0, 330 * k), (s, 1050 * k)]), 170) * 3. * g, 1., 0), (r * g, .25, 0), (band(low(s, [(0, 1.5 * k), (s, 3.6 * k)], 2), 140) * g, .6, 0), (air(s, [(0, 330 * k), (s, 1050 * k)], .4) * g, .8, 0), (die(blow('basspizz', 1.5 * k, .2), .05), .2, 0))
@sound(-18, 4, .1, 1.3, 4200)
def WeigherSquatFar(): # .50: I GO OVER THERE
    return _far(.50, R(.96, 1.04))
@sound(-18, 4, .1, 1.3, 4200)
def WeigherSquatShortFar(): # .25
    return _far(.25, R(1., 1.06))
@sound(-30, 6, .1, 1.1, 3000)
def WeigherStep():     # step, step_b: a foot on wicker
    k = R(.9, 1.1); return mix((die(blow('hidesoft', .7 * k, .3), .06), 1, 0), (die(blow('boxlow', 1. * k, .2), .04), .5, .002), (wicker(.16, [(0, 70 * k), (.16, 22)], .95) * hit(.16, .006, .05), .7, .004))
@sound(-27, 5, .08, 1., 4200)
def WeigherTurnQuick():# turn, .14: feathers, and the canes under one foot
    k = R(.9, 1.1); return mix((cloth(.15, 260, 2600 * k, 85, .2), 1, 0), (air(.15, [(0, 190), (.06, 520 * k), (.15, 180)], .9) * swell(.15, .03, .1), .6, 0), (wicker(.1, [(0, 110), (.1, 40)], k) * swell(.1, .01, .07), .5, .03))
@sound(-19, 4, .12, 1.3, 3400)
def WeigherSpent():    # spent, .90: NOW. Everything is out of her: two heavy breaths, the second smaller. It stops before she gathers at .70
    k = R(.95, 1.05); return mix((chest(.34, 126 * k, 74 * k, 1.6) * swell(.34, .03, .24), 1, 0), (air(.34, [(0, 620 * k), (.34, 240)], .5) * swell(.34, .03, .24), .9, 0), (air(.12, [(0, 300), (.12, 480 * k)], .5) * swell(.12, .05, .05), .4, .33), (chest(.24, 108 * k, 70 * k, 1.6) * swell(.24, .03, .17), .75, .44), (air(.24, [(0, 520 * k), (.24, 220)], .5) * swell(.24, .03, .17), .7, .44), (wicker(.5, [(0, 16), (.5, 6)], .8) * swell(.5, .05, .4), .35, .05))
@sound(-19, 4, .1, 1.1, 4600)
def WeigherGather():   # spent from .70, .20: it closes. Wings up, canes tight, breath in
    k = R(.95, 1.05); s = .2; return mix((cloth(s, 300, 2800, 90, .5), 1, 0), (air(s, [(0, 280), (s, 980 * k)], 1.1) * grow(s, .2, 1.3), .9, 0), (wicker(s, [(0, 40), (s, 130)], k) * grow(s, .2, 1.2), .7, 0), (die(blow('hide', .8 * k, .2), .05), .4, .01))
@sound(-15, 4, .2, 1.7, 3000)
def IronLand():        # it lies down in the wicker of the other pan: heavy, dull, the canes give
    k = R(.94, 1.06); return mix((die(blow('hide', .65 * k, .5), .09), 1, 0), (die(blow('scrap', .5 * k, .3, hi=560), .05), .9, 0), (die(blow('boxlow', .8 * k, .3), .07), .7, .002), (wicker(.4, [(0, 110), (.4, 12)], .9) * hit(.4, .005, .12), .8, .004), (debris(.2, 7, 'guirohit', 200, 2200, .3, (.4, 1.)), .3, .02))
@sound(-27, 4, .3, 2.4, 3800)
def PanCreak():     # the scales move and nobody fights: rope over a beam, wicker under it
    s = R(.9, 1.2); return mix((rope(s, [(0, R(6, 9)), (s * .45, R(16, 24)), (s, 5)], R(.18, .24), 90, 1500) * swell(s, s * .35, s * .5), 1, 0), (wicker(s, [(0, 8), (s * .5, 22), (s, 6)], .8) * swell(s, s * .4, s * .5), .5, .04))
@sound(-20, 3, .24, 2., 4800)
def PanRise():      # she landed, and his pan is torn upward with him on it
    k = R(.94, 1.06); s = .42; return mix((bend(chunk('ratchet', .9, .5, 200, 3200), slide(s, [(0, 1.5 * k), (s, .7)])) * swell(s, .01, .25)[:n(s)], .6, 0), (air(s, [(0, 180), (.12, 620 * k), (s, 240)], .9) * swell(s, .015, .33), 1, 0), (rope(s, [(0, 90), (s, 20)], .3) * swell(s, .01, .3), .6, 0), (die(blow('boxlow', .9, .3), .08), .5, .30), (wicker(.3, [(0, 80), (.3, 14)]) * swell(.3, .005, .24), .4, .31))
@sound(-20, 8, .16, 1.5, 4400)
def VoiceWeigher(): # "Next." A tired woman the size of a house
    return syll(R(.17, .25), R(84, 112), 'nmhmb', 'eoau', 'moun', 1.32, .7, .35, .04, .25, 1.15, 'bassbow', (1.0, 1.3), .7, drop=(.76, .92))

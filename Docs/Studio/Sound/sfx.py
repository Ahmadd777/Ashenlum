"""Basil's sounds, from a new game to the town. python3 sfx.py [Name ...] writes Effects/Name_1.wav ...
Recordings give the texture, synthesis only weight (sub), fire and the folds of a throat. Names that the game knows keep their place and their loudness."""
from lib import *

# ═══ the hero ═══
def sole(k): return [(die(blow('box', .95 * k, .2), .06), .4, 0), (die(blow('hidesoft', 1.5 * k, .25), .045), .55, 0)]
# A step every .18 s at full speed (2.5 units): heel and toes are one movement of 30-45 ms, and the room is small, or eleven taps a second run together.
@sound(-35, 8, .07, .7, 5200)
def Footstep():   # ash: a heel, toes right behind it, and it gives way
    k = R(.88, 1.16); d = R(.03, .045)
    return mix(*sole(k), (rec('guirohit', R(.3, .4), .08, 0, 160, 1800), .22, .001), (die(rec('shake', R(.2, .3), .12, 0, 180, 2200), .04), R(.4, .65), .001),
               (chunk('sand', .11, R(.25, .42), 250, 3200) * hit(.11, .01, R(.022, .036)), R(.4, .65), d), (die(rec('tumbatap', .8 * k, .1), .025), R(.1, .22), d))
@sound(-34, 8, .1, .9, 5200)
def FootstepStone():
    k = R(.88, 1.14); d = R(.03, .045)
    return mix((die(blow('slit', .62 * k, .14), .03), .55, 0), (die(blow('hidesoft', 1.6 * k, .16), .035), .6, 0), (die(blow('block', .3 * k, .1, lo=180), .02), .3, 0), (die(chunk('brick', .08, R(.7, 1.1), 250, 3800), .025), .4, .003), (die(blow('tumbatap', 1.0 * k, .1), .025), .25, d), (debris(.08, 3, 'brick'), .2, d))
@sound(-34, 8, .09, .8, 4600)
def FootstepWood():
    k = R(.88, 1.14); d = R(.03, .045)
    return mix((die(blow('boxlow', 1.5 * k, .2), .055), .5, 0), (die(blow('log', .62 * k, .2), .05), .45, 0), (die(blow('boxhard', .9 * k, .14), .035), .5, 0), (die(blow('slit', .6 * k, .12), .025), .35, 0), (die(blow('slitsoft', .7 * k, .12), .035), .25, d), (rec('guiro', R(.25, .35), R(.04, .07), 0, 160, 1500), R(.03, .12), d + .01))
@sound(-30, 4, .1, .9, 4800)
def Jump():       # the push, then cloth
    k = R(.92, 1.1); return mix((die(blow('box', 1.0 * k, .2), .06), .5, 0), (die(rec('shake', R(.22, .3), .16, 0, 180, 2200), .05), .6, 0), (cloth(.3, 220, 1900), .7, .02), (air(.26, [(0, 200), (.1, 480), (.26, 260)], .8) * swell(.26, .08, .17), .45, .02))
@sound(-27, 5, .14, 1.1, 5000, snap=1.1)
def Land():
    k = R(.9, 1.1); return mix((blow('box', .78 * k, .3), .7, 0), (die(blow('hide', .9 * k, .4), .12), .9, 0), (die(rec('shake', R(.2, .28), .22, 0, 160, 2400), .08), .8, 0), (cloth(.22, 220, 1800, up=.1), .5, .015), (debris(.25, 5, 'guirohit', 180, 1800), .25, .02))
@sound(-19, 4, .22, 1.6, 4800, snap=1.1)
def LandHard():
    k = R(.92, 1.06); dry = mix((blow('boxhard', .6 * k, .4), .8, 0), (blow('hide', .68 * k, .7), 1.2, 0), (blow('skin', .8 * k, .7), .8, 0), (blow('brick', .5, .3, lo=150), .4, 0), (die(rec('shake', .18, .4, 0, 150, 2400), .16), .6, 0))
    return mix((drive(dry / 2, 2.), 1, 0), (sub(50 * k, .8, .16), .2, 0), (debris(.55, 16, 'brick', 180, 3000), .55, .03), (cloth(.35, 200, 1500, up=.1), .25, .03))
@sound(-24, 4, .16, 1.2, 4800)
def DoubleJump(): # two beats of something that is not quite a wing
    def beat(a): return mix((air(.2, [(0, 160 * a), (.05, 520 * a), (.2, 150 * a)], .8) * swell(.2, .03, .16), 1, 0), (die(blow('hidesoft', .8 * a, .25), .07), .6, .004), (cloth(.18, 220, 1700, up=.15), .5, 0))
    a = R(.9, 1.1); return mix((beat(a), 1, 0), (beat(a * .82), .8, R(.085, .105)), (kit.fire(.4, .5, 5) * swell(.4, .03, .35), .22, .03))
@sound(-29, 5, .1, 1., 4200)
def WallSlide():  # claws that do not quite hold: laid over itself it is one long scrape
    s = .5; y = mix((chunk('brick', s, R(.42, .62), 200, 2600) * lazy(s, 24, .25, 1), 1, 0), (chunk('sand', s, .3, 220, 1600) * lazy(s, 30, .2, 1), .5, 0)); return y[:n(s)] * swell(s, .05, .24)
@sound(-21, 4, .14, 1.1, 5200)
def Dash():       # he is thrown, he does not run
    k = R(.92, 1.08); return mix((die(blow('hide', .8 * k, .35), .09), .75, 0), (die(blow('boxhard', .6 * k, .2), .05), .35, 0), (air(.34, [(0, 300), (.04, 1150 * k), (.34, 220)], .8) * swell(.34, .02, .31), 1, 0), (air(.34, [(0, 150), (.05, 360), (.34, 120)], 1.) * swell(.34, .02, .3), .8, 0), (cloth(.3, 240, 2200, 70, .1), .55, .01), (kit.fire(.35, .8, 4) * swell(.35, .02, .3), .18, .02))
@sound(-29, 5, .1, .9, 4800)
def RunStop():    # heels put in: a skid that ends in a small push
    k = R(.9, 1.1); s = R(.22, .3); return mix((chunk('sand', s, R(.28, .4), 200, 2600) * lazy(s, 34, .3, 1) * swell(s, .012, s * .8), 1, 0), (chunk('brick', s, R(.35, .5), 180, 1800) * swell(s, .015, s * .7), .45, 0), (die(blow('box', 1.05 * k, .15), .05), .35, 0), (die(blow('hidesoft', 1.4 * k, .2), .05), .5, s * .72), (cloth(.2, 260, 2000), .3, s * .5))
@sound(-35, 6, .08, .8, 4600)
def ClothTurn(): s = R(.16, .24); return mix((cloth(s, R(220, 320), R(1700, 2500), R(45, 80), R(.15, .3)), 1, 0), (cloth(s * .6, 200, 1200, 40, .3), .5, s * R(.3, .5)))

def swing(f, width, s, low=.85, up=.03): return mix((air(s, [(0, f * .4), (s * .2, f), (s, f * .24)], width) * swell(s, up, s - up - .01), 1, 0), (air(s, [(0, f * .17), (s * .2, f * .4), (s, 115)], 1.) * swell(s, up * .8, s - up), low, 0))
@sound(-19, 6, .08, .9, 5200)
def Attack():     # the ember blade: broad, a cloth-and-air swing with weight behind it
    f = v(1050, .14); return mix((swing(f, R(.65, .85), R(.24, .3)), 1, 0), (die(rec('shake', R(.2, .28), .2, 0, 200, 2400), .07), .3, 0), (rec('guiro', R(.3, .42), .06, 0, 200, 1500), .08, 0), (kit.fire(.3, .6, 3) * swell(.3, .05, .24), .1, .02))
@sound(-19, 5, .06, .8, 4400)
def SwingFist():  # short, close, cloth first
    return mix((swing(v(640, .14), .9, R(.15, .19), 1.1, .018), 1, 0), (cloth(.15, 240, 2000, 70, .12), .6, 0), (die(blow('hidesoft', 1.3, .15), .03), .18, 0))
@sound(-18, 5, .08, .9, 5600)
def SwingSpear(): # a shaft that bends, and a long thrust
    s = R(.28, .33); f = v(820, .1); return mix((air(s, [(0, f * .6), (s * .3, f), (s, f * .7)], .45) * swell(s, .04, s * .8), 1, 0), (air(s, [(0, 170), (s * .3, 330), (s, 130)], .9) * swell(s, .03, s * .8), .9, 0), (rec('guiro', R(.22, .3), .14, 0, 160, 1300), .14, .01), (die(blow('slitsoft', .6, .2), .06), .22, .005))
@sound(-18, 5, .09, 1., 7000)
def SwingKatana():# thin and quick, a breath of steel in it
    s = R(.19, .24); f = v(1750, .1); return mix((air(s, [(0, f * .45), (s * .28, f), (s, f * .4)], .38) * swell(s, .03, s * .7), .8, 0), (air(s, [(0, 200), (s * .25, 420), (s, 150)], .9) * swell(s, .022, s * .8), 1, 0), (die(rec('ironbow', .9, .35, .5), .1) * swell(.35, .03, .3), .035, .01))

# ═══ blows ═══ every one: a crack that is there at once, a body, a tail. Heavy is slower and lower, last is the blow of somebody who is nearly dead.
def wet(k): return [(blow('clap', .42 * k, .22), .9, 0), (blow('clap', .6 * k, .2), .5, R(.005, .011)), (rec('guiro', R(.34, .44), .2, 0, 150, 3200), .5, R(.012, .02))]
def body(k): return [(blow('boxhard', .62 * k, .35), 1., 0), (blow('hide', .85 * k, .6), 1.25, 0), (blow('skin', 1.05 * k, .8), .8, 0)]
def strike(parts, weight, k=1., push=2.5, sub_=.22, f=54, tail=.2): return mix((drive(mix(*parts) / 2.2, push), 1., 0), (sub(f * k, .5 + tail * 2.4, tail), sub_ * weight, 0))
def gutter(sec, f0): # the breath that is knocked out of it: real lips, slowed until they are a throat
    return tube(chunk('buzz', sec, f0), .22 * 1.0 / f0 * .5) * swell(sec, .012, sec * .85)
def last(y, k=1.):   # fire runs into the wound, and the ground answers
    return mix((y, 1, 0), (blow('big', .8 * k, 1.5), .55, 0), (blow('hide', .6 * k, .8), .5, .004), (band(kit.fire(1., 1.6, 12), 60, 1100, 1) * swell(1., .012, .85), .24, .01), (air(.6, [(0, 240), (.06, 700), (.6, 130)], 1.) * swell(.6, .012, .5), .16, .004))
def after(k, d, hold=1.9):
    """What a blow leaves in a small dark room: skins between 120 and 420 Hz, their own dying taken out and ours put in. Waits 35 ms, so the edge stays the edge."""
    L = n(d * 2.1); x = fit(mix((blow('tumba', .8 * k, 1.3), 1, 0), (blow('skinopen', 1.1 * k, 1.3), 1., 0), (blow('hide', .7 * k, 1.3), .8, 0), (blow('big', 1.3 * k, 1.3), .8, 0)), L); x = band(x, 120, 420, 2)
    e = np.sqrt(np.convolve(x ** 2, np.ones(1764) / 1764, 'same')) + .02 * np.abs(x).max(); x = band(x / e, 120, 420, 1); u = np.arange(L) / SR; return x / np.abs(x).max() * (1 - np.exp(-(u / .035) ** 2)) * np.exp(-(u / d) ** hold)
@sound(-13, 6, .26, 1.2, 6000, 1500, snap=2.2)
def HitDealt(): k = R(.9, 1.1); return mix((strike(wet(k) + body(k), 1, k), 1, 0), (blow('crack', .5 * k, .12, lo=250), .35, 0), (blow('skinopen', 1.05 * k, 1.1), .6, .003), (after(k, .47), 1.2, .004), (gutter(.28, R(.42, .55)), .2, .012))
@sound(-11, 5, .28, 1.5, 5400, 1500, snap=2.2)
def HitFleshHeavy(): k = R(.76, .9); return mix((strike(wet(k) + body(k) + [(blow('clap', .33, .3), .7, .018)], 1.2, k, 2.8, .3, 52, .26), 1, 0), (blow('skinopen', .8 * k, 1.1), .5, .004), (after(k, .62), 1.2, .004), (gutter(.4, R(.34, .44)), .28, .014), (rec('guiro', .24, .3, 0, 120, 2200), .3, .03))
@sound(-9, 4, .28, 2., 5600, 1900, snap=2.)
def HitFleshLast(): k = R(.74, .86); return last(mix((strike(wet(k) + body(k) + [(blow('crack', .4, .2, lo=200), .5, 0)], 1.2, k, 2.9, .3, 50, .3), 1, 0), (after(k, .85), 1.1, .004), (gutter(.45, R(.32, .4)), .26, .014)), k)
def bones(k): return [(blow('slit', .7 * k, .2), .9, 0), (blow('block', .34 * k, .2), .5, 0), (blow('crack', .42 * k, .16, lo=180), .55, 0), (die(rec('guirohit', .5 * k, .2, 0, 180), .06), .5, R(.008, .016)), (die(blow('clave', .3 * k, .16), .03), .3, R(.02, .035))]
@sound(-13, 5, .2, 1.4, 6400, snap=1.1)
def HitBone():    # plate and bone: dry, it clacks, something loose jumps on it
    k = R(.9, 1.1); return mix((strike(bones(k) + [(blow('hide', .95 * k, .5), .9, 0), (blow('boxhard', .7 * k, .3), .6, 0)], .8, k, 2.3, .2, 60, .14), 1, 0), (die(blow('tin', .42 * k, .5), .12), .22, .003), (die(rec('rattle', .4, .3, .02, 200, 3000), .1), .14, .02))
@sound(-11, 5, .22, 1.6, 6000, snap=1.1)
def HitBoneHeavy(): k = R(.74, .9); return mix((strike(bones(k) + bones(k * .8)[:3] + body(k), 1.1, k, 2.7, .28, 54, .22), 1, 0), (die(blow('scrap', .6 * k, .8), .2), .4, .003), (debris(.4, 8, 'slit', 200, 3000, .3, (.5, 1.1)), .3, .05), (die(rec('rattle', .33, .4, .02, 200, 2600), .14), .14, .02))
@sound(-9, 4, .26, 2., 6000, snap=1.1)
def HitBoneLast(): k = R(.72, .86); return last(mix((strike(bones(k) + bones(k * .8)[:3] + body(k), 1.1, k, 2.8, .28, 50, .3), 1, 0), (strike(bones(k * .9), 0., k, 1.8), .5, .07), (blow('scrap', .5 * k, .9), .6, .003), (debris(.6, 14, 'slit', 200, 3000, .3, (.4, 1.)), .8, .05), (die(rec('rattle', .3, .6, .02, 200, 2600), .2), .3, .03)), k)
@sound(-10.5, 6, .14, .8, 6400, 1600, snap=.5)
def HitDouble():  # his blow on a head that cannot move. All of the weight, and over it a hollow skull that knocks and then splits (40 ms later): that second crack is what a phone plays. Over before the next one comes (.33 s)
    k = R(.94, 1.06); skull = mix((die(blow('log', 1.15 * k, .25), .07), 1, 0), (die(blow('slit', 1.1 * k, .22), .06), 1., 0), (die(blow('block', .6 * k, .16), .035), .7, 0)); split = mix((die(blow('crack', .62 * k, .2, lo=350), .05), 1, 0), (die(blow('clave', .5 * k, .1), .014), .5, .002), (die(blow('slit', 1.6 * k, .14), .045), .9, 0), (debris(.09, 5, 'slit', 500, 3500, .3, (.9, 1.7)), .4, .006))
    low = mix((die(blow('hide', .6 * k, .5), .085), 1.3, 0), (die(blow('skin', .78 * k, .5), .08), 1., 0), (die(blow('boxhard', .5 * k, .3), .07), .8, 0), (die(blow('clap', .4 * k, .2), .06), .5, 0))
    return mix((drive(low / 2, 2.6), .8, 0), (sub(49 * k, .36, .085), .34, 0), (drive(skull / 1.5, 2.), .85, .0005), (drive(split / 1.3, 2.), 1.15, R(.040, .046)))[:n(.42)]
@sound(-14, 6, .14, 1.1, 4800, 1800)
def HitBurn():    # laid UNDER a blow while he burns: a body a fifth lower, the splits of HitUnder deeper and wider, and behind them a mouthful of fire that opens after the crack of HitDouble (.09 s) and is gone before the next blow
    k = R(.94, 1.06); up = lambda x, a: x * np.minimum(1, t(len(x) / SR)[:len(x)] / a) ** 1.5; s = .3
    low = mix((die(blow('hide', .5 * k, .5), .085), 1., 0), (die(blow('tumba', .55 * k, .5), .09), .9, 0), (die(blow('skinopen', .6 * k, .5), .085), .9, 0))
    roar = mix((band(kit.fire(s, 1.5, 0), 150, 900, 1) / 1.2, 1., 0), (air(s, [(0, 260), (.1, 760 * k), (s, 230)], 1.), 1.1, 0), (band(chunk('buzz', s, .35 * k), 200, 1300, 1), .5, 0))[:n(s)] * swell(s, .07, .2)
    snap = lambda p: mix((die(blow('crack', .5 * p, .14, lo=300), .026), 1, 0), (die(blow('slit', 1.1 * p, .12), .03), .9, 0), (die(blow('clap', .5 * p, .1), .022), .5, .001)); edge = drive(mix((snap(k), 1, 0), (snap(1.3 * k), .6, R(.014, .02))) / .8, 3.)
    return mix((drive(mix((up(drive(low / 2, 1.8), .012), 1., .004), (up(sub(43 * k, .4, .1), .012), .42, .004)), 2.6), .62, .008), (edge, .42, .022), (drive(roar / np.abs(roar).max(), 2.6), .9, .02))[:n(.34)]
@sound(-19, 6, .08, .9, 3600)
def SwingBurn():  # laid OVER his swing while he burns: the air is the other sound's work, this is the fire dragged behind the blade
    k = R(.9, 1.1); s = R(.3, .36); f = kit.fire(s, 1.4, 3); return mix((band(f, 110, 1500, 1) / np.abs(f).max() * swell(s, .05, s - .07), 1, 0), (air(s, [(0, 170), (.08, 620 * k), (s, 150)], 1.) * swell(s, .045, s - .06), .7, 0), (die(blow('hidesoft', .7 * k, .3), .07), .25, .01))
@sound(-16.2, 6, .07, 1.0, 4600, 900)
def FireTongue():  # his burning blow throws fire 4 units on. It is torn off the blade and FLIES AWAY: bright and near in the first .03 s, then lower, duller and quieter until it is gone at .2. The air and the blade are Attack's
    k = R(.93, 1.07); s = .24; go = lambda a, b: slide(s, [(0, a * k), (.03, a * 1.15 * k), (.18, b * k), (s, b * .8 * k)]); f = kit.fire(s, 1.7, 2); f = f / np.abs(f).max()
    away = np.minimum(1, t(s) / .004)[:n(s)] * np.exp(-np.maximum(0, t(s)[:n(s)] - .05) / .052)
    rush = moving(noise(s) * .5 + chunk('sand', s, .6) * .8, go(1500, 330), go(1300, 420)); tongue = moving(f, go(900, 260), go(900, 380)); nz = lambda z: z / (np.abs(z).max() + 1e-9)
    return mix((nz(rush) * away, 1., 0), (nz(tongue) * away, 1.1, 0), (nz(air(s, [(0, 620 * k), (.05, 480 * k), (s, 130)], .8)) * away, .9, 0), (die(blow('hidesoft', .75 * k, .2), .04), .5, 0), (die(blow('clap', .5 * k, .08, hi=2600), .012), .35, 0))
def planks(k): return [(blow('boxlow', 1.1 * k, .35), .6, 0), (blow('log', .6 * k, .3), .8, 0), (blow('slit', .5 * k, .22), .8, 0), (blow('boxhard', .6 * k, .25), 1., 0), (blow('crack', .36 * k, .14, lo=160), .35, 0)]
@sound(-15, 5, .2, 1.3, 5200, snap=1.1)
def HitWood(): k = R(.9, 1.1); return mix((strike(planks(k), .5, k, 2., .14, 62, .1), 1, 0), (rec('guiro', R(.25, .33), .2, 0, 150, 2200), .28, .01), (debris(.25, 6, 'slit', 250, 2600, .3, (.6, 1.3)), .25, .02))
@sound(-13, 5, .22, 1.5, 5200, snap=1.1)
def HitWoodHeavy(): k = R(.74, .9); return mix((strike(planks(k) + [(blow('hide', .7 * k, .6), .8, 0), (blow('slit', .5 * k, .2), .5, R(.01, .02))], .9, k, 2.5, .22, 56, .16), 1, 0), (rec('guirolong', R(.26, .34), .35, 0, 140, 2200) * hit(.35, .004, .12), .5, .012), (debris(.5, 14, 'slit', 220, 2600, .3, (.5, 1.2)), .4, .03))
@sound(-10.5, 4, .26, 1.9, 5600, snap=1.1)
def HitWoodLast(): k = R(.72, .86); return last(mix((strike(planks(k) + planks(k * .8) + [(blow('crack', .5, .2), .5, 0)], 1., k, 2.7, .25, 52, .24), 1, 0), (rec('guirolong', .28, .6, 0, 130, 2400) * hit(.6, .004, .22), 1., .012), (debris(.8, 22, 'slit', 200, 2800, .35, (.4, 1.2)), .9, .03)), k)
def rock(k): return [(blow('hide', .95 * k, .4), .9, 0), (blow('slit', .5 * k, .16), .6, 0), (die(blow('brick', .8 * k, .2, lo=180), .05), .8, 0), (blow('block', .26 * k, .14), .45, 0), (die(blow('anvil', .2 * k, .2), .03), .25, 0)]
@sound(-15, 5, .24, 1.6, 6000, snap=1.1)
def HitStone(): k = R(.9, 1.1); return mix((strike(rock(k), .6, k, 2.1, .16, 64, .09), 1, 0), (debris(.35, 9, 'brick', 250, 4200), .4, .012))
@sound(-13, 5, .26, 1.8, 5600, snap=1.1)
def HitStoneHeavy(): k = R(.74, .9); return mix((strike(rock(k) + [(blow('skin', .9 * k, .7), .9, 0), (blow('boxhard', .55 * k, .3), .7, 0)], 1., k, 2.5, .26, 54, .18), 1, 0), (debris(.7, 24, 'brick', 200, 3800), .6, .015), (chunk('brick', .4, .4, 150, 1800) * hit(.4, .01, .14), .4, .02))
@sound(-10.5, 4, .3, 2.2, 5600, snap=1.1)
def HitStoneLast(): k = R(.72, .86); return last(mix((strike(rock(k) + body(k), 1.1, k, 2.7, .28, 50, .26), 1, 0), (debris(1., 36, 'brick', 180, 4200, .35), 1.2, .015), (chunk('brick', .6, .35, 130, 1600) * hit(.6, .01, .2), .8, .02)), k)
@sound(-17, 4, .3, 1.9, 6500, snap=1.1)
def Clang():      # iron that refuses
    k = R(.9, 1.08); return mix((die(blow('scrap', .8 * k, .8), .11), .9, 0), (die(blow('tin', .6 * k, .9), .2), .6, .001), (die(blow('plate', .42 * k, .9), .16), .4, 0), (die(blow('iron', .34 * k, .6), .1), .5, 0), (die(blow('hide', 1. * k, .3), .07), .7, 0), (die(blow('anvil', .22 * k, .8), .12), .16, 0))
@sound(-18, 5, .3, 1.8, 6500, snap=1.1)
def ClangWall():  # his own blade on the wall: a bite, a scrape, and it shakes in the hand
    k = R(.9, 1.12); return mix((die(blow('brick', .9 * k, .25, lo=200), .05), .7, 0), (die(blow('tin', .5 * k, .7), .15), .7, 0), (die(blow('iron', .42 * k, .5), .09), .5, 0), (die(blow('hide', 1.15 * k, .25), .06), .6, 0), (chunk('brick', .16, .7, 300, 3500) * hit(.16, .004, .05), .4, .006), (debris(.3, 7, 'brick', 300, 4200), .3, .02))
@sound(-16, 5, .22, 1.5, 4600, snap=1.1)
def HitTaken():   # from inside: dull, the shell cracks, the air goes out of him
    k = R(.9, 1.08); dry = mix((blow('hide', .66 * k, .7), 1.2, 0), (blow('skin', .8 * k, .8), .9, 0), (blow('boxhard', .5 * k, .4), .8, 0), (blow('clap', .36 * k, .25), .6, 0), (blow('crack', .34 * k, .2, lo=180), .35, 0))
    return mix((drive(dry / 2.2, 2.4), 1, 0), (sub(47, .9, .22), .25, 0), (debris(.4, 8, 'brick', 250, 2600, .25, (.5, 1.)), .5, .006), (say(.3, [(0, 168 * k), (.1, 150), (.3, 92)], [(0, 'h'), (.1, 'o'), (.3, 'u')], .95, .9, .25, .05, .3, bright=1.) * swell(.3, .01, .26), .3, .012), (kit.fire(.5, .9, 5) * swell(.5, .01, .45), .2, .01))
@sound(-12, 5, .28, 1.9, 5400, 2000, snap=2.)
def Kill():       # it breaks, it drops, something leaves it
    k = R(.84, 1.); y = mix((strike(wet(k) + body(k) + bones(k)[:3], 1.2, k, 2.7, .28, 50, .26), 1, 0), (die(blow('skinopen', .8 * k, 1.1), .35), .45, .004), (after(k, .6), 1., .004)); d = R(.24, .31)
    fall = mix((die(blow('hide', .62 * k, .5), .14), .6, 0), (die(blow('box', .7 * k, .3), .09), .4, .012), (cloth(.3, 180, 1400, 40, .1), .25, 0), (debris(.35, 7, 'slit', 200, 2400, .3, (.5, 1.)), .25, .02))
    return mix((y, 1, 0), (gutter(.75, R(.28, .36)) * np.linspace(1, .3, n(.75)), .22, .03), (fall, 1, d))
@sound(-15, 1, .4, 4., 3000, 1800)
def Death():      # the longest sound he owns: one blow far below, iron that will not stop, a bow that gives up
    bow = lambda p, at, s: rec('bassbow', p, s, at, 30, 900, 1) * swell(s, 1.2, s - 2.2)
    return lay((blow('big', .7, 3.5), 1.2, 0), (blow('hide', .5, 1.), .9, 0), (blow('skinopen', .6, 2.), .7, .006), (sub(44, 2.2, .7), .3, 0), (die(rec('gonghit', .5, 6.5, 0, 50, 900, 7), 2.4), .55, .03), (bow(1., .2, 6.), .7, .15), (rec('bassup', .75, 5.6, .2, 150, 1000, 3) * swell(5.6, 1.4, 3.6), .30, .25), (rec('bassup', .8, 5.2, .2, 150, 1000, 5) * swell(5.2, 1.6, 3.2), .22, .4),
               (breath(2.4, .25, 2., 'ho', 1.3, .6), .22, .25), (kit.fire(3., 1., 16) * swell(3., .05, 2.8), .3, .1), (debris(1.2, 20, 'brick', 180, 2200, .35, (.4, .9)), .4, .02))
@sound(-22, 2, .3, 2.2, 3600)
def Heal():       # ash settles back on him: it warms, it does not sing
    s = 1.7; return lay((kit.fire(s, 1.1, 12) * swell(s, .25, 1.2), .8, 0), (rec('reed', .5, s, .3, 60, 1100) * swell(s, .5, 1.1), .28, .03), (rec('bassbow', R(.98, 1.02), s, .3, 40, 700, 4) * swell(s, .45, 1.1), .5, .03), (breath(.8, .45, .3, 'uh', 1.1, .4), .4, 0), (die(blow('hidesoft', .7, .5), .2), .6, .42), (chunk('sand', 1.1, .25, 180, 1500) * swell(1.1, .3, .7), .25, .2))

# ═══ the birds ═══ each has one thing nobody else has, in every sound it makes: water in a long neck / a throat that coos and torn cloth / a snout and bristles / dry thread and a needle.
def neck(sec, rate=(9, 13), a=1., b=1.):
    """The carrion bird's own: water standing in a long neck, and air that has to get past it. Slow wet pulses, always the same neck."""
    r = curve(sec, [(0, rate[0]), (sec, rate[1])]) * (1 + .15 * lazy(sec, 20, -1, 1)); ph = np.cumsum(r) / SR; p = ph % 1; c = np.floor(ph).astype(int); am = kit.rng.uniform(.5, 1, c.max() + 2)[c]
    w = chunk('bubble', sec, R(.45, .6), 140, 2600); w = w / (w.std() + 1e-9); q = chunk('buzz', sec, .45, 120, 1800); q = q / (q.std() + 1e-9)
    x = (w * (.2 + 1.5 * np.exp(-p * 4)) + .8 * q * np.exp(-p * 7) + .5 * band(noise(sec), 300, 2000, 1) * np.exp(-p * 9)) * am; f = np.interp(p, [0, .25, 1], [1.25, 1., .86])   # each bubble falls a little as it breaks
    y = tube(x, .70) + .9 * moving(x, 430 * f, 90) + .6 * moving(x, 860 * f, 140); return y / (np.abs(y).max() + 1e-9) * np.linspace(a, b, n(sec))
def needle(k=1.): # the weaver's own, first half: thin steel, a tick and no ring
    return mix((die(blow('anvil', .95 * k, .12, lo=1500), .016), 1, 0), (die(blow('tin', 1.25 * k, .1, lo=1200), .012), .7, 0), (die(blow('clave', .8 * k, .05, lo=900), .008), .5, 0))
def dry(sec, rate=(40, 40), k=1.): # and the other half: a waxed thread drawn through cloth. It catches, lets go, catches. Nothing wet, nothing low
    r = curve(sec, [(0, rate[0]), (sec, rate[1])]) * (1 + .25 * lazy(sec, 25, -1, 1)); p = (np.cumsum(r) / SR) % 1; x = chunk('cabasa', sec, .6 * k, 700, 5200); x = x / (x.std() + 1e-9); g = fit(rec('guirolong', .8 * k, sec, .1, 700, 4500, start=None), n(sec)); g = g / (g.std() + 1e-9)
    y = (x + .8 * g) * (.08 + np.exp(-p * 6)); y = moving(y, 1500 * k, 500) + .8 * moving(y, 2700 * k, 800); return y / (np.abs(y).max() + 1e-9)
# warnings: as long as the wind-up in the code, growing all the way, loudest at its end, so the silence after it is the blow.
def grow(sec, a=.25, p=1.4, stop=.03): u = t(sec) / sec; return (a + (1 - a) * u ** p) * np.minimum(1, t(sec) / .006) * np.clip((sec - t(sec)) / stop, 0, 1)
def clack(k=1.): return mix((die(blow('slit', 1.05 * k, .12), .022), 1, 0), (die(blow('block', .5 * k, .08), .015), .5, 0), (die(blow('box', 1.5 * k, .08), .02), .3, 0))
@sound(-31, 6, .2, 1.4, 4600)
def ScavengerStep(): # a big foot put down with care, two nails after it
    k = R(.9, 1.1); return mix((die(blow('hidesoft', 1.1 * k, .3), .07), .9, 0), (die(blow('block', .42 * k, .06), .012), .2, R(.02, .03)), (die(blow('block', .5 * k, .06), .012), .16, R(.045, .06)), (die(rec('shake', .25, .15, 0, 180, 2000), .05), .4, 0), (neck(R(.2, .28), (12, 9), 1, .2), .5, R(.05, .08)), (cloth(.2, 220, 1500, 40), .12, .06))
@sound(-22, 3, .3, 1.9, 4600)
def ScavengerAlert(): L = np.linspace(.62, .78, n(.5)); return mix((clack(R(.9, 1.05)), .8, 0), (clack(R(.85, 1.)), .6, R(.07, .09)), (croak(.5, [(0, 26), (.5, R(36, 44))], L) * swell(.5, .03, .2), .5, .13), (neck(.62, (8, 13)) * swell(.62, .04, .2), 1, .12))
@sound(-17, 4, .1, 1.3, 5000)
def ScavengerTell(): # 0.85 s: the neck goes up and the croaks come closer together, then the bill opens with a crack
    s = .85; L = np.interp(t(s), [0, s * .8, s], [.58, .95, .9]); return mix((croak(s, [(0, R(15, 18)), (.5, 30), (s, R(50, 58))], L, .6) * grow(s, .15, 1.8), .6, 0), (neck(s, (7, 16)) * grow(s, .14, 1.9), 1.1, 0), (clack(.9), .3, 0), *[(clack(R(.95, 1.1)), .16 + .2 * q, s * q) for q in (.22, .42, .58, .71, .81, .89)], (clack(R(.9, 1.05)), .4, s - .05), (breath(s, .6, .2, 'uh', 1.5, .6), .25, 0))
@sound(-17, 4, .18, 1.4, 5600)
def ScavengerAttack(): # the bill comes down: air, then it shuts on something
    k = R(.9, 1.1); return mix((clack(.8 * k), 1, 0), (die(blow('boxhard', .7 * k, .2), .05), .6, 0), (swing(v(700), .8, .22), .7, 0), (croak(.28, [(0, 60), (.28, 34)], .6, .8) * swell(.28, .01, .2), .4, .01), (neck(.36, (16, 10)) * swell(.36, .01, .25), .9, .01), (die(blow('hide', .9 * k, .3), .08), .5, 0))
@sound(-14, 4, .1, .9, 3400, 1500, snap=.6)
def ScavengerStuck(): # it missed: the bill through ash into stone. One hard dull stop, no flesh, no snap of the bill; the ash jumps, and the whole neck shakes behind it
    k = R(.92, 1.08); return mix((die(blow('brick', .5 * k, .2, lo=140, hi=2200), .05), 1., 0), (die(blow('boxlow', .95 * k, .25), .05), .9, 0), (die(blow('log', .5 * k, .2), .035), .9, 0), (die(blow('slit', .42 * k, .15), .03), .8, 0), (chunk('sand', .3, .3, 180, 1900) * hit(.3, .006, .075), .8, .004), (rope(.34, [(0, 46), (.34, 14)], .3, 130, 1300) * hit(.34, .01, .12), .45, .02), (neck(.4, (19, 9)) * hit(.4, .03, .14), .4, .05), (debris(.3, 6, 'brick', 200, 2400, .35, (.5, 1.)), .3, .05))
@sound(-22, 6, .08, .9, 3800)
def ScavengerTug():   # it pulls and the stone keeps it: a grind, a strained neck, a stop
    k = R(.88, 1.14); s = R(.15, .2); return mix((chunk('brick', s, .4 * k, 180, 2200) * lazy(s, 34, .25, 1) * swell(s, s * .6, .03), 1, 0), (rope(s, [(0, 20), (s, 64)], .34 * k, 160, 1700) * swell(s, s * .7, .03), .7, 0), (neck(s, (12, 19)) * swell(s, s * .6, .05), .8, 0), (die(blow('boxlow', 1.2 * k, .15), .035), .6, s - .015), (die(blow('slit', .6 * k, .1), .02), .35, s - .015))
@sound(-19, 4, .12, 1.1, 4800)
def ScavengerFree():  # the stone lets go: a pop, grit, and air comes back into the neck
    k = R(.92, 1.1); return mix((die(blow('boxhard', .95 * k, .15), .035), .7, 0), (die(blow('slit', .95 * k, .1), .02), .8, 0), (chunk('brick', .1, .7 * k, 300, 3000) * hit(.1, .004, .03), .8, 0), (debris(.3, 9, 'brick', 250, 3200, .3, (.6, 1.3)), .45, .03), (chunk('sand', .25, .35, 200, 2200) * hit(.25, .02, .08), .4, .01), (neck(.3, (11, 20)) * swell(.3, .1, .18), .7, .05), (clack(1.), .35, .2))
@sound(-19, 4, .2, 1.5, 5200)
def ScavengerHurt(): k = R(.9, 1.12); s = R(.3, .38); return mix((croak(s, [(0, 78 * k), (.06, 95 * k), (s, 38)], np.linspace(.5, .7, n(s)), .8, hard=.5) * swell(s, .006, s * .7), .55, 0), (neck(s, (18, 11)) * swell(s, .006, s * .6), 1, 0), (clack(.8 * k), .4, .02), (cloth(.2, 220, 1600, 60, .1), .25, .02))
@sound(-16, 3, .3, 2., 4800)
def ScavengerDeath(): # body down .24 s after the blow, neck and bill .335 (the sound starts .04 after it): dead and hang pictures both
    s = 1.1; L = np.interp(t(s), [0, .15, s], [.55, .6, 1.25]); return mix((croak(s, [(0, 84), (.15, 62), (.45, 26), (s, 9)], L, .8, hard=.4) * swell(s, .008, .85), .5, 0), (neck(s, (17, 4)) * swell(s, .008, .8), 1, 0), (die(blow('hide', .65, .6), .15), .9, .2), (die(blow('box', .8, .3), .08), .4, .21), (cloth(.4, 180, 1400, 40, .1), .35, .19), (clack(.7), .4, .3), (die(blow('hidesoft', .9, .4), .1), .5, .295), (debris(.5, 7, 'slit', 200, 2400, .4, (.5, 1.)), .25, .33))

def coo(sec, pitch, purr, deep=.8, size=.62, air_=.5):
    """A pigeon's throat is shut: the sound comes through the skin. One note, chopped by a purr."""
    f = slide(sec, pitch) * (1 + .02 * lazy(sec, 20, -1, 1)); b, g = glottis(f, .012, .15, .7); p = np.cumsum(curve(sec, purr)) / SR; am = 1 - deep * (.5 + .5 * np.cos(2 * np.pi * p)) ** 1.5
    x = b + air_ * band(noise(sec), 300, 4000, 1) * (.3 + g); x = x + 1.1 * fit(chunk('buzz', sec, .8, 200, 3500), len(x)); y = moving(x, f * 1.02, 150) + .9 * moving(x, f * 2.04, 220) + .9 * moving(x, 1150, 330) + .45 * moving(x, 2100, 500); y = drive(y / (np.abs(y).max() + 1e-9), 2.) * am; return y / (np.abs(y).max() + 1e-9)
def flap(k=1., s=.16): return mix((air(s, [(0, 170 * k), (s * .25, 560 * k), (s, 160 * k)], .9) * swell(s, .02, s * .8), 1, 0), (die(blow('hidesoft', 1.15 * k, .2), .04), .55, .002), (cloth(s, 260, 2600, 95, .12), .9, 0))
@sound(-29, 6, .16, 1.3, 5000)
def PegionWing(): k = R(.9, 1.15); return mix((flap(k), 1, 0), (flap(k * .8, .13), .5, R(.07, .09)))
@sound(-22, 3, .28, 1.8, 4600)
def PegionAlert(): k = R(.94, 1.08); return mix((coo(.16, [(0, 260 * k), (.16, 300 * k)], [(0, 24), (.16, 24)]) * swell(.16, .02, .07), .8, 0), (coo(.34, [(0, 290 * k), (.1, 350 * k), (.34, 270 * k)], [(0, 27), (.34, 22)]) * swell(.34, .02, .16), 1, .2), (flap(1.1), .3, .12))
def _pegion(s): # a coo that is wound up
    k = R(.95, 1.06); return mix((coo(s, [(0, 235 * k), (s, 430 * k)], [(0, 17), (s, 34)], .9) * grow(s, .35, 1.1), 1, 0), (cloth(s, 300, 2600, 60, .7), .35, 0), *[(flap(1.25, .09), .16 + .05 * i, s * q) for i, q in enumerate((.2, .45, .66, .83))])
@sound(-17, 4, .1, 1.3, 5000)
def PegionTell(): return _pegion(.80)
@sound(-18, 4, .18, 1.5, 5400)
def PegionAttack(): # wings shut, it falls
    k = R(.92, 1.1); s = .5; return mix((die(blow('hide', 1.1 * k, .25), .05), .5, 0), (flap(1.2 * k, .12), .7, 0), (air(s, [(0, 420), (.12, 900 * k), (s, 330)], .5) * swell(s, .03, .35), .9, 0), (coo(s, [(0, 420 * k), (s, 215)], [(0, 40), (s, 26)], .7) * swell(s, .012, .36), .9, 0), (cloth(s, 260, 2600, 110, .1), .6, 0))
@sound(-19, 4, .18, 1.5, 5400)
def PegionHurt(): k = R(.92, 1.14); s = .24; return mix((coo(s, [(0, 430 * k), (.05, 540 * k), (s, 290)], [(0, 48), (s, 30)], .6, air_=1.1) * swell(s, .006, .17), 1, 0), (flap(1.3, .1), .6, .01), (flap(1.1, .1), .5, .1), (die(blow('hidesoft', 1.5, .1), .03), .4, 0))
@sound(-17, 3, .28, 1.9, 5000)
def PegionDeath(): # four beats that no longer carry it, and the ground
    k = R(.94, 1.08); return mix((coo(.85, [(0, 470 * k), (.1, 400), (.85, 130)], [(0, 42), (.85, 10)], .85, air_=.9) * swell(.85, .006, .7), 1, 0), *[(flap(1.25 - .14 * i, .12 + .02 * i), .75 - .1 * i, a) for i, a in enumerate((.03, .14, .28, .46))], (die(blow('hide', 1., .4), .09), .8, .72), (die(blow('box', 1., .2), .06), .4, .725), (cloth(.35, 220, 1800, 40, .1), .4, .72))

def snout(sec, pts, f0, wet_=.9, size=1.15, loudn=1.):
    """Air forced through a wet nose, with a grunt under it."""
    x = band(noise(sec), 180, 5000, 1) * (.5 + wet_ * lazy(sec, 75, -.5, 1)); f = slide(sec, f0); b, g = glottis(f, .05, .3, .6, .35); x = x * (.5 + g) + b * .8
    w = slide(sec, pts); y = .7 * moving(x, 330 / size, 120) + 1.1 * moving(x, w / size, 240) + .5 * moving(x, w * 2.1 / size, 420) + .2 * moving(x, 2700, 600); y = band(y, 130, None, 2); return y / (np.abs(y).max() + 1e-9) * loudn
def bristle(sec, rate=40, a=.1, b=1.): h = chunk('rattle', sec, .5, 350, 4200) * lazy(sec, rate, .1, 1); return (.35 * h + .9 * grain(sec, 170, 170)) * np.linspace(a, b, n(sec))   # a little hair, mostly the seed that runs out of it: its mark in every sound
@sound(-31, 6, .14, 1.2, 4800)
def KiwiStep():   # a round weight on two short legs, and every hair of it moves
    k = R(.88, 1.12); return mix((die(blow('boxlow', 1.25 * k, .25), .06), .9, 0), (die(blow('hidesoft', 1.25 * k, .2), .04), .5, 0), (die(rec('shake', .25, .12, 0, 180, 2200), .04), .4, 0), (grain(.14, 110, 30), .3, .015))
@sound(-23, 3, .2, 1.5, 4800)
def KiwiAlert():  # Notice, .50 s: seeds fall out of the open bill, the head flies up (.08) on one sniff, and a longer one once it looks at him (.23)
    k = R(.92, 1.1); return mix((grain(.1, 120, 60), .3, 0), (snout(.13, [(0, 700 * k), (.13, 1150 * k)], [(0, 88), (.13, 96)]) * swell(.13, .03, .05), .8, .04), (snout(.22, [(0, 750 * k), (.22, 1350 * k)], [(0, 92), (.22, 110)]) * swell(.22, .03, .07), 1, .23), (bristle(.3, 50, .3, 1) * swell(.3, .05, .1), .5, .16))
def grain(sec, a=60, b=60, k=1.): # what it ate runs out of it again: single dry seeds on wood, never a beat in them. a, b: seeds a second at the start and at the end
    N_ = int((a + b) / 2 * sec); u = np.sort(kit.rng.uniform(0, 1, N_)); at = sec * (u if a == b else (np.sqrt(a * a + (b * b - a * a) * u) - a) / (b - a)); y = np.zeros(n(sec + .05))
    for q in at: x = die(chunk(('cabasa', 'shake')[int(kit.rng.integers(2))], .018, R(.3, .6) * k, 380, 2300), R(.002, .005)) * R(.15, 1) ** 1.5; m = n(q) - 1; y[m:m + len(x)] += x[:len(y) - m]
    return fit(y, n(sec)) / (np.abs(y).max() + 1e-9)
@sound(-17, 4, .07, 1.1, 5000)
def KiwiTell():    # .75 s. The bill snaps up, one breath is drawn in through a wet nose without a stop, seeds run out faster and faster, one foot finds its hold
    s = .75; k = R(.96, 1.06); foot = lambda: mix((die(chunk('brick', .1, .5, 200, 2200), .035), .7, 0), (die(blow('boxlow', 1.2, .2), .05), .8, 0))
    x = snout(s, [(0, 560 * k), (s, 1700 * k)], [(0, 96 * k), (s, 190 * k)], .35); return mix((x * grow(s, .34, 1.5, .012), 1.1, 0), (mix((die(blow('slit', .95 * k, .12), .025), 1, 0), (grain(.12, 260, 60), .7, .01)), .45, 0), (air(s, [(0, 520 * k), (s, 1500 * k)], .5) * grow(s, .2, 1.7, .012), .7, 0), (grain(s, 110, 280) * grow(s, .6, 1., .012), .9, 0), (foot(), .45, .12), (foot(), .6, .50))
@sound(-18, 4, .1, 1.2, 5200)
def KiwiAttack():  # the breath let go, in the first moment of the run. Its feet are KiwiRun
    k = R(.92, 1.1); return mix((die(blow('hide', .9 * k, .3), .08), .7, 0), (snout(.3, [(0, 1250 * k), (.3, 480)], [(0, 150 * k), (.3, 70)], .6) * swell(.3, .008, .24), 1, 0), (air(.35, [(0, 260), (.05, 760 * k), (.35, 200)], .8) * swell(.35, .012, .3), .6, 0), (grain(.35, 240, 120), .7, 0))
@sound(-17, 4, .07, .9, 5200)
def KiwiRun():     # .66 s, as long as the code runs: a foot on planks every .1 s (run_0 and run_2 in the sheet), seven of them, near leg and far leg; seeds all the way
    s = .66; k = R(.94, 1.06); foot = lambda a: mix((die(blow('boxlow', 1.45 * a, .16), .03), .7, 0), (die(blow('log', .66 * a, .14), .03), .6, 0), (die(blow('slit', .72 * a, .1), .02), .5, .002), (die(blow('hidesoft', 1.2 * a, .14), .03), .6, 0), (die(chunk('brick', .05, .7, 400, 3200), .012), .35, .006))
    return mix(*[(foot(k * (1., 1.13)[i % 2] * R(.98, 1.02)), (1., .78)[i % 2], .1 * i) for i in range(7)], (grain(s, 170, 170), .8, 0), (air(s, [(0, 300), (s, 420)], .8) * swell(s, .05, .1), .3, 0))[:n(s + .05)]
@sound(-19, 4, .12, 1.2, 5000)
def KiwiSkid():    # it stops dead. Both feet strike at .03 and stand; the planks take the weight and groan until the body has swung furthest (.35), splinters, a fistful of seed thrown ahead. Ends at .58, when it lets go
    k = R(.93, 1.08); two = mix((die(blow('boxlow', 1. * k, .25), .06), 1, 0), (die(blow('log', .6 * k, .2), .05), .6, .002), (die(blow('slit', .7 * k, .12), .03), .5, .012), (die(blow('hidesoft', 1. * k, .2), .05), .6, .012))
    return mix((die(chunk('brick', .05, .6, 300, 2600), .03), .35, 0), (two, 1.2, .03), (chunk('brick', .14, .45 * k, 200, 2600) * hit(.14, .004, .05), .9, .03), (rope(.5, [(0, 70), (.32, 22), (.5, 10)], .36 * k, 170, 2000) * swell(.5, .02, .25), .6, .05), (debris(.3, 9, 'slit', 250, 2600, .3, (.6, 1.3)), .35, .04), (grain(.55, 280, 12), .8, .03), (snout(.2, [(0, 760 * k), (.2, 420)], [(0, 110), (.2, 70)], .6) * swell(.2, .03, .15), .3, .22))
@sound(-31, 4, .08, .9, 4600)
def KiwiTurn():    # .24 s: the body comes round, one foot down at .13, the other at .21
    k = R(.92, 1.1); foot = lambda a: mix((die(blow('boxlow', 1.4 * a, .16), .035), .8, 0), (die(blow('hidesoft', 1.3 * a, .14), .03), .6, 0), (die(blow('slit', .8 * a, .08), .014), .3, 0)); return mix((cloth(.16, 260, 2000, 60, .3), .7, 0), (grain(.22, 120, 60), .5, 0), (foot(k), .8, .13), (foot(1.12 * k), 1., .21))
@sound(-31, 6, .08, .9, 4400)
def KiwiPeck():    # the bill on a plank, two or three seeds roll
    k = R(.9, 1.12); return mix((die(blow('slit', .85 * k, .1), .018), 1, 0), (die(blow('box', 1.3 * k, .1), .025), .5, 0), (grain(.16, 24, 10), .4, .03))
@sound(-19, 4, .16, 1.4, 5200)
def KiwiHurt(): k = R(.9, 1.12); s = R(.2, .27); return mix((snout(s, [(0, 1000 * k), (.05, 1500 * k), (s, 700)], [(0, 150 * k), (.05, 215 * k), (s, 120)], .5) * swell(s, .005, s * .7), 1, 0), (die(blow('box', 1.1 * k, .15), .05), .4, 0), (bristle(.26, 80, 1, .1), .7, .005))
@sound(-17, 3, .24, 1.8, 4800)
def KiwiDeath(): # Dead, .82 s: the breath goes, the knees fold (.22), the body is down (.29), the bill lies on the planks (.35 and .42), and the last seed runs out of it
    k = R(.92, 1.06); s = .5; return mix((snout(s, [(0, 1300 * k), (.12, 900), (s, 330)], [(0, 190 * k), (.12, 120), (s, 46)], 1.) * swell(s, .006, .42), 1, 0), (die(blow('hidesoft', 1., .2), .05), .5, .22), (die(blow('boxlow', .85, .4), .12), .9, .29), (die(blow('hide', .8, .4), .12), .7, .29), (die(blow('slit', .85 * k, .12), .025), .5, .35), (die(blow('slit', .75 * k, .12), .03), .7, .42), (die(blow('box', 1.2, .15), .04), .4, .42), (grain(.85, 190, 3), 1., .02))

def rope(sec, rate, pitch=.3, lo=120, hi=2400): # a cord under load: it sticks and slips
    y = creak(sec, rate, (190, 430, 900), .5); y = y / (np.abs(y).max() + 1e-9); q = fit(rec('guirolong', pitch, sec, .1, lo, hi, start=None), n(sec)); return .7 * y + .6 * q
def string(sec, rate, which=5, tremble=0.):
    """Real gut and steel, a low bow, pulled tighter or let go: rate is (time, speed)."""
    x = rec('bassup', 1., min(3.2, sec * 2.2 + .4), .4, 90, 3200, which, 'hit'); y = fit(bend(x, curve(sec, rate)), n(sec)); return y * (1 - tremble * (.5 + .5 * np.sin(2 * np.pi * 9.55 * t(sec))))
@sound(-32, 4, .3, 2., 4200)
def WeaverSway(): s = R(.5, .7); return mix((rope(s, [(0, R(9, 13)), (s * .5, R(20, 28)), (s, 8)], R(.26, .33)) * swell(s, s * .3, s * .5), .35, 0), (dry(s, (14, 26)) * swell(s, s * .3, s * .5), 1, 0), (needle(R(.9, 1.05)), .5, s * R(.5, .7)))
@sound(-24, 3, .3, 2., 4600)
def WeaverAlert(): # one finger on the thread
    return mix((die(blow('basspizz', R(.95, 1.1), .9, which=int(rng.integers(6, 14))), .25), 1, 0), (dry(.4, (60, 16)) * swell(.4, .02, .25), .8, .03), (needle(1.), .7, .1), (needle(1.05), .5, R(.19, .23)))
@sound(-15, 4, .1, 1.3, 5200)
def WeaverTell():  # 0.8 s: the thread shivers (as often a second as the picture does) and is wound tighter until it must go
    s = .8; k = R(.95, 1.06); w = int(rng.integers(2, 6)); return mix((string(s, [(0, .8 * k), (s, 1.55 * k)], w, .7) * grow(s, .3, 1.3, .02), 1, 0), (string(s, [(0, .845 * k), (s, 1.66 * k)], w, .6) * grow(s, .2, 1.5, .02), .6, 0), (dry(s, (18, 95)) * grow(s, .35, 1.1), 1., 0), (die(blow('basspizz', .8, .4, which=8), .1), .3, 0), *[(needle(1. + .05 * i), .3 + .09 * i, s * q) for i, q in enumerate((.02, .3, .52, .68, .8, .88))])
@sound(-17, 4, .2, 1.6, 6000)
def WeaverAttack(): # the thread runs out and the needle sings down it
    k = R(.94, 1.08); s = .42; zing = bend(rec('gongrub', 1., 1.4, .3, 250, 5000), slide(s, [(0, .7 * k), (s, 1.5 * k)])); return mix((die(blow('crack', .45, .15, lo=200), .03), .5, 0), (die(blow('hide', 1.1, .25), .05), .5, 0), (fit(zing, n(s)) * swell(s, .03, .1), .5, 0), (air(s, [(0, 420), (s, 1500 * k)], .4) * swell(s, .03, .09), .8, 0), (air(s, [(0, 170), (s, 420)], .9) * swell(s, .02, .1), .8, 0), (dry(s, (120, 60), 1.1) * swell(s, .02, .12), .9, 0), (needle(1.1), .7, .01))
@sound(-15, 4, .22, 1.6, 5600)
def WeaverStick(): # the needle in the boards, and it shakes there
    k = R(.9, 1.1); s = .6; return mix((die(blow('boxlow', .95 * k, .3), .08), 1, 0), (die(blow('slit', .6 * k, .2), .04), .7, 0), (die(blow('hide', .9 * k, .4), .1), .7, 0), (die(blow('crack', .4 * k, .12, lo=200), .03), .4, 0), (needle(1.), 1.1, .001), *[(needle(R(.95, 1.05)), .55 * .72 ** i, .05 + .058 * i) for i in range(7)], (dry(.35, (30, 12)) * swell(.35, .01, .28), .45, .06), (debris(.3, 6, 'slit', 250, 2600, .3, (.6, 1.3)), .2, .02))
@sound(-19, 4, .2, 1.5, 5400)
def WeaverHurt(): k = R(.92, 1.12); s = .28; return mix((string(s, [(0, 2. * k), (.05, 2.5 * k), (s, 1.3)], int(rng.integers(2, 6))) * swell(s, .006, .2), 1, 0), (dry(s, (110, 35)) * swell(s, .006, .2), 1, 0), (needle(1.1), .5, .03), (needle(.95), .4, R(.09, .13)), (cloth(.2, 260, 2200, 80, .1), .4, .01), (die(blow('box', 1.2, .15), .04), .4, 0))
@sound(-16, 3, .3, 2., 5200)
def WeaverDeath(): # the thread goes, then the whole of her
    k = R(.94, 1.06); return mix((die(blow('crack', .5, .2, lo=180), .04), .8, 0), (die(blow('basspizz', .7 * k, .8, which=3), .22), .9, 0), (string(.9, [(0, 2.2 * k), (.9, .5)], int(rng.integers(2, 6)), .4) * swell(.9, .006, .75), .8, .01), (dry(.85, (130, 9)) * swell(.85, .01, .7), 1, .01), (needle(.95), .7, .64), (needle(1.), .5, .75), (needle(.9), .35, .93), (die(blow('hide', .8, .5), .12), 1., .62), (die(blow('boxlow', .95, .3), .09), .6, .622), (cloth(.45, 200, 1700, 45, .1), .5, .6), (die(blow('tin', .55, .5), .12), .2, .66), (debris(.4, 6, 'slit', 200, 2400, .4, (.5, 1.)), .25, .66))

# ═══ the people ═══ one syllable a call. Mouths half shut: m, n, b, g, and a vowel that never opens far.
def syll(L, m, lead, vow, tail, size, breathy, grit, jit, shim, bright, src='pipe', srcp=(1.5, 1.9), srcg=.35, lift=(.98, 1.12), drop=(.78, .96), rel=.5):
    a, b, c = (str(rng.choice(list(q))) for q in (lead, vow, tail)); q = R(.022, .036)
    y = say(L, [(0, m * R(*lift)), (L * .4, m), (L, m * R(*drop))], [(0, a), (q, a), (q + R(.03, .05), b), (L * .68, b), (L, c)], size * R(.97, 1.03), breathy, grit, jit, shim, bright=bright, source=chunk(src, L, R(*srcp)) if src else None, src_gain=srcg)
    return y * swell(L, .016, L * rel)
@sound(-21, 12, .07, .7, 4600)
def VoiceSoft(): return syll(R(.11, .2), R(94, 140), 'mmnbhg', 'oaue', 'uomna', R(.95, 1.06), .55, .06, .025, .15, 1.15)                # the traveller: near, tired, half whispered
@sound(-20, 12, .08, .8, 4800)
def VoiceDealer(): return syll(R(.10, .16), R(82, 112), 'gbngm', 'aeoa', 'rnoe', 1.1, .35, .3, .035, .22, 1.25, srcg=.6, lift=(1.0, 1.25), drop=(.72, .92))  # the dealer: quick, greasy, slides down
@sound(-21, 12, .1, .9, 5200)
def VoiceBird():   # the Secretary: dry and clipped, the bill touches at the start of a syllable
    L = R(.09, .14); return mix((syll(L, R(150, 196), 'gkhn'.replace('k', 'g'), 'aeia', 'eaah', .84, .8, .15, .04, .2, 1.3, 'reed', (.9, 1.2), .3, drop=(.84, 1.), rel=.4), 1, 0), (clack(R(1., 1.3)), .10, 0))
@sound(-19, 12, .09, .9, 4400)
def VoiceSmith(): return syll(R(.14, .22), R(62, 84), 'mbmgn', 'oaou', 'omru', 1.28, .3, .5, .03, .25, 1.2, srcp=(.95, 1.25), srcg=.9, lift=(.96, 1.06), drop=(.82, .96))    # the smith: a barrel
@sound(-21, 12, .12, 1.1, 4800)
def VoiceOld(): return syll(R(.13, .21), R(108, 150), 'hhnmb', 'euoa', 'uhea', .97, 1.1, .35, .075, .4, 1.1, 'bassbow', (1.6, 2.2), .5, drop=(.7, 1.02))    # the old one: more air than voice, it cracks
@sound(-31, 3, .1, .9, 4200)
def TextOpen(): return mix((die(blow('hidesoft', .95, .3), .08), .9, 0), (cloth(.22, 220, 1700, 40, .25), .5, .005), (die(blow('boxlow', 1.2, .2), .05), .4, 0))
@sound(-33, 3, .1, .9, 3800)
def TextClose(): return mix((cloth(.16, 200, 1500, 40, .4), .5, 0), (die(blow('hidesoft', .85, .25), .06), .9, .05), (die(blow('box', .8, .15), .04), .3, .05))
@sound(-33, 4, .08, .8, 4000)
def TextNext(): return mix((die(blow('hidesoft', R(1.3, 1.7), .15), .035), .9, 0), (die(blow('slitsoft', R(.7, 1.), .1), .03), R(.1, .3), R(0, .01)), (cloth(.09, 260, 1900, 60, .2), .8, 0))

if __name__ == '__main__': import make; make.go(sys.argv[1:])

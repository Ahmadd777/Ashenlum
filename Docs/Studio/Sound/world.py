"""The sleeping bird (Docs/Studio/Design/03_story.md, c and i), the small habits of the people, and the sounds the game already has that would stand out beside the new ones."""
from sfx import *
import score

# ═══ the sleeping bird ═══
@sound(-22, 4, .12, 1.1, 2600)
def ColdRoots():  # dull wood, no ring, and a scratch that leaves nothing
    k = R(.92, 1.08); return mix((die(blow('boxlow', 1.15 * k, .3), .05), .7, 0), (die(blow('log', .62 * k, .2), .045), 1, 0), (die(blow('slit', .45 * k, .2), .035), .7, 0), (die(blow('hidesoft', 1. * k, .3), .06), .6, 0), (rec('guiro', R(.25, .32), .16, 0, 150, 1500) * hit(.16, .01, .05), .5, .03))
def sparks(sec, count, lo=.6, hi=1.5, width=.02): return mix(*[(die(blow('anvil', R(lo, hi), .05, lo=700), R(.004, .009)), R(.2, 1), kit.rng.uniform(0, sec)) for _ in range(count)])
@sound(-22, 1, .2, 1.6, 4800)
def BirdGive():   # 0.0-0.6: he breathes out, and small fire walks across
    s = .62; return mix((breath(s, .08, .5, 'ho', 1.1, .3), 1, 0), (kit.fire(s, .8, 16) * swell(s, .15, .25), .8, 0), (sparks(.55, 22), .35, .05), (die(blow('hidesoft', .7, .4), .1), .4, 0))
@sound(-21, 1, .3, 2.2, 4600)
def BirdFeathers():# 0.6-1.4: dry leaves from the wing to the neck, and one very deep breath in
    s = .82; leaves = mix(*[(cloth(.13, 500 + 90 * i, 3600, 90, .2), .35 + .09 * i, .1 * i + R(0, .02)) for i in range(7)]); return mix((leaves, 1, 0), (chunk('shake', .7, .3, 500, 3200) * lazy(.7, 30, .0, 1) * swell(.7, .4, .25), .5, 0), (air(s, [(0, 170), (s, 460)], .6) * grow(s, .08, 1.7, .12), 1.1, 0), (say(s, [(0, 52), (s, 66)], [(0, 'u'), (s, 'o')], 1.7, 1., .5, .05, .3) * grow(s, .1, 1.5, .12), .5, 0))
@sound(-15, 1, .3, 2.2, 2800)
def FlameCatch(): # 2.2: his flame jumps to its bigger size. One low soft thump, warmer than any blow: no edge, a big skin and a mouthful of fire
    s = 1.5; return mix((blow('skinopen', .62, 1.4) * np.minimum(1, t(1.4) / .035), 1.1, 0), (sub(58, 1.2, .3, 1.3) * np.minimum(1, t(1.2) / .03), .5, 0), (air(.7, [(0, 130), (.1, 480), (.7, 150)], 1.) * swell(.7, .05, .6), 1., 0), (band(kit.fire(s, 1.2, 10), 90, 1600, 1) * swell(s, .05, 1.35), .9, .01), (rec('bassbow', 1., s, .3, 50, 700, 4) * swell(s, .15, 1.2), .25, .02))
@sound(-26, 1, .22, 1.7, 6500)
def BirdSparks(): # 3.0-4.0: twenty, light as glass, each higher than the last
    q = np.sort(R(0, .95, 20)) * .55 + np.linspace(0, .95, 20) * .45; out = []
    for i, a in enumerate(q): k = .55 * 2.4 ** (i / 19) * R(.94, 1.06); out.append((mix((die(blow('tin', 1.5 * k, .12, lo=500), .022), 1, 0), (die(blow('anvil', .75 * k, .12, lo=800), .016), .6, 0), (die(blow('clave', .8 * k, .05), .006), .4, 0)), R(.55, 1) * (1 - .3 * i / 19), a))
    return mix(*out, (kit.fire(1., .4, 8) * swell(1., .1, .8), .2, 0))
@sound(-16, 2, .24, 1.8, 5200, snap=1.)
def RootsBurn():  # one blow, and they are gone in a second: dry and fast
    k = R(.94, 1.06); s = 1.; return mix((die(blow('hide', .8 * k, .4), .08), .8, 0), (die(blow('slit', .6 * k, .2), .04), .6, 0), (kit.fire(s, 1.6, 40) * swell(s, .03, .85), 1, .01), (air(.8, [(0, 300), (.12, 1100), (.8, 260)], 1.) * swell(.8, .04, .7), .8, .01), (debris(.8, 34, 'slit', 300, 4200, .35, (.7, 1.8), .018), .9, .01), (debris(.8, 20, 'guirohit', 250, 3000, .35, (.5, 1.2), .02), .6, .02))
@sound(-17, 4, .22, 1.9, 1500, 1200)
def HitUnder():   # laid UNDER any blow of his while he is cracked (stability Mid): the same stroke, a lower body. No edge of its own
    k = R(.94, 1.05); return mix((blow('skinopen', .68 * k, .9), 1, 0), (die(blow('hide', .55 * k, .7), .16), .8, 0), (die(blow('tumba', .6 * k, .8), .25), .9, 0), (sub(48 * k, .8, .2), .3, 0), (band(kit.fire(.6, 1.2, 5), 80, 700, 1) * swell(.6, .02, .5), .3, .01))
@sound(-27, 1, .4, 3.4, 2600)
def TuneNote():   # the words "Less life. Harder blows.": the first held note of the tune in Ashfall, the same celli, and no more
    return lay((score.play('cello', 45, 1.6, 0, .25, 1.6), 1, 0), (score.play('bass', 33, 1.5, 0, .5, 1.5), .25, .05))
@sound(-24, 1, .34, 2.8, 3200)
def FlameFall():  # the opening: a small light comes down through the cold. 1.6 s, and then nothing for a second
    s = 1.6; return mix((air(s, [(0, 900), (s, 240)], .35) * swell(s, .7, .5), .6, 0), (kit.fire(s, .9, 12) * swell(s, .5, .7), .7, 0), (die(blow('hidesoft', .62, .5), .14), .9, s - .12), (sparks(.4, 8), .25, s - .1))
@sound(-28, 4, .2, 1.6, 3600)
def WindowLight():# a lamp goes on behind somebody's window
    k = R(.9, 1.1); return mix((die(blow('hidesoft', 1. * k, .3), .07), .6, 0), (kit.fire(.6, .9, 5) * swell(.6, .04, .5), 1, 0), (air(.35, [(0, 200), (.08, 520 * k), (.35, 190)], .9) * swell(.35, .04, .28), .6, 0), (die(blow('block', .5 * k, .08), .015), .2, 0))

# ═══ what each of the people does all day ═══ very quiet; stops when he is near
@sound(-34, 4, .14, 1.2, 3600)
def HabitAsh(): s = R(.3, .45); return mix((chunk('sand', s, R(.3, .42), 200, 2600) * swell(s, s * .4, s * .5), 1, 0), (rec('guirohit', R(.3, .45), .1, 0, 200, 1800), .35, s * .4))                       # the Old Bird: one claw through cold ash
@sound(-32, 4, .16, 1.3, 4200)
def HabitStone(): k = R(.9, 1.1); return mix((dry(.16, (40, 70), .7) * swell(.16, .08, .05), .6, 0), (die(blow('brick', .9 * k, .12, lo=250), .03), .7, .18), (die(blow('slit', .9 * k, .1), .02), .7, .18), (die(blow('hidesoft', 1.3 * k, .2), .05), .7, .34), (die(blow('slit', 1. * k, .1), .018), .35, .37))  # the Boy: a knot pulled, stones touch, a hop that does not leave the ground
@sound(-33, 4, .14, 1.2, 3600)
def HabitLoaf(): k = R(.9, 1.1); return mix((die(blow('boxlow', 1.1 * k, .2), .05), 1, 0), (die(blow('hidesoft', 1.1 * k, .2), .05), .7, 0), (cloth(.25, 220, 1700, 40, .3), .4, .05))                       # the Baker: the loaf on the counter
@sound(-32, 4, .24, 1.9, 3800)
def HabitRope(): s = R(.5, .7); return mix((rope(s, [(0, 9), (s * .6, 26), (s, 12)], R(.24, .3), 110, 1700) * swell(s, s * .5, s * .35), 1, 0), (chunk('sand', s, .35, 300, 2000) * swell(s, s * .4, s * .3), .2, 0))  # the Rope Man: a hand's width
@sound(-32, 4, .2, 1.5, 4400)
def HabitWring(): s = R(.45, .6); w = chunk('bubble', s, .8, 250, 3000); return mix((cloth(s, 250, 2000, 40, .5), .8, 0), (w * swell(s, s * .5, s * .3), .6, .05), (sum(fit(np.pad(die(blow('bubble', R(1., 1.5), .06), .015), (n(a), 0)), n(.9)) * R(.4, .8) for a in (s, s + .07, s + .19)), .6, 0))  # the Washer: cloth twisted, water back into the water

# ═══ hands and menus ═══
@sound(-29, 3, .12, 1.1, 3800)
def Interact():   # a palm laid on something
    k = R(.94, 1.06); return mix((die(blow('hidesoft', .9 * k, .3), .07), 1, 0), (die(blow('boxlow', 1.15 * k, .2), .045), .5, .004), (cloth(.18, 240, 1900, 50, .2), .5, 0))
@sound(-27, 6, .22, 1.5, 4800)
def Pickup():     # a spark goes out on his skin. Many at once make a crackle, not a tune
    k = R(.85, 1.2); return mix((die(blow('tin', 1.15 * k, .12, lo=500), .02), .4, 0), (die(blow('hidesoft', 1.5 * k, .2), .04), .8, 0), (band(kit.fire(.28, .9, 4), 200, 3500, 1) * swell(.28, .006, .2), 1, 0), (air(.16, [(0, 380 * k), (.16, 950 * k)], .6) * swell(.16, .02, .1), .5, 0))
@sound(-32, 4, .06, .7, 3600)
def UIClick(): k = R(.94, 1.06); return mix((die(blow('boxlow', 1.5 * k, .12), .025), 1, 0), (die(blow('hidesoft', 1.5 * k, .12), .03), .8, 0), (die(blow('block', .42 * k, .05), .01), .25, 0))
@sound(-32, 2, .06, .7, 3000)
def UIBack(): k = R(.97, 1.03); return mix((die(blow('boxlow', 1.1 * k, .15), .03), 1, 0), (die(blow('hidesoft', 1.05 * k, .15), .035), .9, 0), (cloth(.1, 220, 1500, 40, .3), .3, .01))
@sound(-25, 2, .14, 1.1, 5000)
def Buy():        # a handful of something paid down on wood, and a hand over it
    return mix(*[(mix((die(blow('tin', R(.9, 1.3), .1), .016), .6, 0), (die(blow('scrap', R(1.1, 1.5), .1), .014), .4, 0), (die(blow('slit', R(.8, 1.1), .1), .018), .5, 0)), R(.4, 1), a) for a in np.sort(R(0, .2, 7))], (die(blow('boxlow', 1.3, .25), .045), .3, .27), (die(blow('hidesoft', 1.2, .25), .05), .35, .27), (cloth(.2, 220, 1700, 40, .2), .4, .28))

# ═══ fire, rest, places, doors ═══
@sound(-19, 2, .28, 2., 4200)
def Ignite():     # it takes: a cough, then it stands
    s = 1.7; return mix((die(blow('hide', .6, .6), .14), .7, 0), (air(.9, [(0, 120), (.1, 620), (.9, 170)], 1.1) * swell(.9, .05, .8), 1.1, 0), (kit.fire(s, 1.5, 24) * swell(s, .07, 1.3), 1, .02), (sub(50, .9, .22), .3, 0), (sparks(.5, 9), .2, .04))
@sound(-20, 1, .34, 3.4, 3400)
def Rest():       # he sits down: cloth, a long breath out, the fire, and a low bow that stays until it is not there
    s = 4.2; return lay((die(blow('hide', .6, .6), .15), .5, 0), (cloth(.5, 200, 1500, 35, .3), .6, .02), (breath(1.5, .3, 1.1, 'ho', 1.15, .35), .55, .25), (kit.fire(3.6, 1.2, 30) * swell(3.6, .2, 2.8), .7, .05), (score.play('cello', 33 + 12, 2.6, 0, .9, 1.6), .55, .3), (score.play('bass', 33, 2.6, 0, .9, 1.6), .5, .3), (score.play('viola', 52, 2., 0, 1.1, 1.6), .2, .9))
@sound(-17, 1, .4, 4.4, 3000, 1800)
def Arrive():     # a new place, its name on black: one skin a long way down, iron that swells behind it, the basses
    return lay((blow('big', .62, 3.5), 1.1, 0), (blow('skinopen', .5, 2.5), .7, .01), (sub(42, 2., .6), .25, 0), (die(rec('gonghit', .45, 6., 0, 50, 1100, 7), 2.2), .6, .02), (score.play('bass', 33, 3., 0, 1., 2.6), .6, .15), (score.play('cellotrem', 40, 2.4, 0, 1.2, 2.2), .22, .5), (air(3.5, [(0, 120), (1.4, 360), (3.5, 110)], .8) * swell(3.5, 1.3, 2.), .35, 0))
@sound(-15, 1, .32, 2.6, 4600)
def GateShut():   # .85 s of iron coming down a stone groove, and it stands on the floor
    s = .85; g = grow(s, .35, 1., .01); return mix((chunk('brick', s, .3, 90, 1800) * lazy(s, 22, .25, 1) * g, 1, 0), (chunk('chain', s, .5, 200, 3000) * g, .55, 0), (rope(s, [(0, 14), (s, 60)], .2, 90, 1400) * g, .5, 0), (drive(mix((blow('hide', .55, .9), 1.2, 0), (blow('scrap', .42, 1.2), .8, 0), (blow('boxhard', .45, .5), .9, 0), (blow('plate', .3, 1.), .5, 0)) / 2, 2.2), 1.6, s), (die(blow('big', .7, 1.8), .5), .9, s), (debris(.8, 16, 'brick', 180, 3000), .5, s + .03))
@sound(-15, 3, .28, 1.9, 5200, snap=1.1)
def Break():      # boards and stone that held for a long time
    k = R(.88, 1.08); return mix((strike(rock(k)[:3] + planks(k)[1:4] + [(blow('hide', .68 * k, .7), 1., 0)], .9, k, 2.5, .24, 54, .2), 1, 0), (debris(1., 40, 'brick', 160, 3800, .32, (.4, 1.3)), 1., .01), (debris(.7, 16, 'slit', 200, 2800, .3, (.4, 1.2)), .5, .02), (rec('guirolong', .26, .4, 0, 130, 2200) * hit(.4, .004, .12), .5, .01), (die(blow('hide', .8, .3), .08), .5, R(.3, .4)))

# ═══ his powers ═══
@sound(-12, 3, .28, 2., 6200, snap=1.1)
def DrawCut():    # held, then let go: a long breath of steel, and all of it arrives
    k = R(.94, 1.06); s = .42; return mix((air(s, [(0, 900), (.06, 2100 * k), (s, 500)], .4) * swell(s, .006, .34), .8, 0), (air(s, [(0, 200), (.08, 520), (s, 130)], .9) * swell(s, .006, .36), 1., 0), (die(rec('ironbow', .8, .7, .5), .22) * swell(.7, .01, .6), .06, .01), (strike(body(k)[:2] + [(blow('crack', .5 * k, .2, lo=200), .7, 0)], .9, k, 2.4, .24, 52, .22), .9, .004), (die(blow('tumba', .5 * k, .6), .2), .3, .006))
@sound(-16, 4, .24, 1.8, 5200)
def Lance():      # fire thrown from the hand
    k = R(.92, 1.1); s = .5; return mix((die(blow('hide', .85 * k, .4), .09), .7, 0), (air(s, [(0, 420), (.06, 1400 * k), (s, 420)], .7) * swell(s, .01, .42), 1, 0), (air(s, [(0, 160), (.06, 420), (s, 130)], 1.) * swell(s, .01, .44), .9, 0), (kit.fire(.7, 1.5, 9) * swell(.7, .012, .6), .9, 0), (sparks(.3, 8), .25, .02))
@sound(-26, 2, .2, 1.8, 4200)
def BurstCharge():# 1.0 s, as long as he has to hold it: he breathes in and the fire goes inward with it
    s = 1.; g = grow(s, .12, 1.6, .03); return mix((air(s, [(0, 150), (s, 900)], .7) * g, 1, 0), (kit.fire(s, 1.3, 14) * g, .8, 0), (breath(s, .9, .08, 'uh', 1.1, .4), .5, 0), (rec('bassbow', 1., 2.2, .3, 45, 900, 2)[:1] if 0 else fit(bend(rec('bassbow', 1., 2.4, .3, 45, 900, 2), curve(s, [(0, .7), (s, 1.5)])), n(s)) * g, .7, 0))
@sound(-14, 2, .32, 2.6, 4600, snap=1.8)
def Burst():      # everything he has left, outward
    k = R(.95, 1.05); s = 1.6; return mix((drive(mix((blow('hide', .55 * k, 1.), 1.2, 0), (blow('skin', .7 * k, .9), .9, 0), (blow('boxhard', .5 * k, .4), .6, 0)) / 2, 2.4), 1, 0), (die(blow('big', .62 * k, 2.2), .6), .8, .003), (sub(46, 1.3, .34), .28, 0), (air(1.1, [(0, 1600), (.1, 900), (1.1, 130)], 1.1) * swell(1.1, .008, 1.), 1., 0), (kit.fire(s, 1.8, 30) * swell(s, .01, 1.45), 1., .005), (debris(.9, 18, 'brick', 180, 2600), .35, .03))
@sound(-22, 2, .1, 1.1, 4800)
def DiveFall():   # head first
    k = R(.95, 1.05); s = .55; return mix((air(s, [(0, 420), (s, 1100 * k)], .5) * swell(s, .03, .1), 1, 0), (air(s, [(0, 150), (s, 380)], .9) * swell(s, .03, .1), .9, 0), (cloth(s, 260, 2600, 110, .2), .7, 0), (kit.fire(s, 1., 6) * swell(s, .05, .1), .35, 0), (die(blow('hidesoft', .9, .3), .07), .5, 0))
@sound(-13, 3, .3, 2.2, 5200, snap=2.0)
def DiveLand():   # he is the blow
    k = R(.9, 1.04); return mix((drive(mix((blow('hide', .6 * k, .8), 1.2, 0), (blow('boxhard', .52 * k, .45), .9, 0), (blow('skin', .76 * k, .8), .8, 0), (die(blow('brick', .5 * k, .3, lo=160), .08), .7, 0)) / 2.1, 2.6), 1, 0), (die(blow('big', .7 * k, 1.6), .45), .6, .003), (sub(46 * k, 1.1, .28), .26, 0), (debris(.8, 26, 'brick', 170, 3400), .7, .02), (band(kit.fire(.8, 1.4, 8), 90, 1800, 1) * swell(.8, .01, .7), .4, .01))
@sound(-18, 3, .22, 1.7, 5000)
def FlareDash():  # the dash with the fire let out behind it
    k = R(.93, 1.07); s = .6; return mix((die(blow('hide', .68 * k, .5), .12), .9, 0), (die(blow('skin', .8 * k, .5), .12), .5, 0), (air(s, [(0, 320), (.05, 1300 * k), (s, 200)], .9) * swell(s, .018, .54), 1, 0), (air(s, [(0, 140), (.06, 400), (s, 110)], 1.1) * swell(s, .018, .54), 1, 0), (kit.fire(.9, 1.7, 14) * swell(.9, .015, .8), .8, .01), (cloth(.35, 240, 2200, 70, .1), .4, .01))

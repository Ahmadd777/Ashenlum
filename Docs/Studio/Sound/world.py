"""The sleeping bird (Docs/Studio/Design/03_story.md, c and i), the small habits of the people, and the sounds the game already has that would stand out beside the new ones."""
from sfx import *
import score

# ═══ the sleeping bird ═══
@sound(-17.5, 6, .08, .8, 2400, 1600)
def ColdRoots():  # shut roots: dull dry wood, no ring, nothing under 130 Hz that would say "it hurts", and a scratch that leaves nothing
    k = R(.9, 1.1); x = mix((die(blow('boxlow', 1.5 * k, .2), .03), .5, 0), (die(blow('log', .8 * k, .2), .026), 1, 0), (die(blow('slit', .6 * k, .2), .022), .9, 0), (die(blow('slitsoft', .9 * k, .15), .03), .5, R(.01, .018)), (rec('guiro', R(.28, .4), .15, 0, 220, 1700) * hit(.15, .01, .045), .6, .025), (die(chunk('brick', .1, .5 * k, 250, 1800), .03), .35, .004)); return band(x, 130, None, 2)
def sparks(sec, count, lo=.6, hi=1.5, width=.02): return mix(*[(die(blow('anvil', R(lo, hi), .05, lo=700), R(.004, .009)), R(.2, 1), kit.rng.uniform(0, sec)) for _ in range(count)])
@sound(-22, 1, .2, 1.6, 4800)
def BirdGive():   # 0.0-0.6: he breathes out, and small fire walks across
    s = .62; walk = mix((kit.fire(s, .8, 16) * swell(s, .15, .25), .8, 0), (sparks(.55, 22), .35, .05)); p = np.linspace(-.85, .85, len(walk)); return lay((breath(s, .08, .5, 'ho', 1.1, .3), .7, 0), (np.stack([walk * np.sqrt(1 - p), walk * np.sqrt(1 + p)], 1), 1, 0), (die(blow('hidesoft', .7, .4), .1), .4, 0))   # from the left, where he comes from, to the right
@sound(-21, 1, .12, .9, 4600)
def BirdFeathers():# 0.6-1.4: dry leaves from the wing to the neck, and one very deep breath in
    s = .74; leaves = mix(*[(cloth(.13, 500 + 90 * i, 3600, 90, .2), .35 + .09 * i, .085 * i + R(0, .02)) for i in range(7)]); return mix((leaves, 1, 0), (chunk('shake', .7, .3, 500, 3200) * lazy(.7, 30, .0, 1) * swell(.7, .4, .25), .5, 0), (air(s, [(0, 170), (s, 460)], .6) * grow(s, .08, 1.7, .12), 1.1, 0), (say(s, [(0, 52), (s, 66)], [(0, 'u'), (s, 'o')], 1.7, 1., .5, .05, .3) * grow(s, .1, 1.5, .12), .5, 0))
@sound(-15, 1, .3, 2.2, 2800)
def FlameCatch(): # 2.2: his flame jumps to its bigger size. One low soft thump, warmer than any blow: no edge, a big skin and a mouthful of fire
    s = 1.5; return mix((blow('skinopen', .62, 1.4) * np.minimum(1, t(1.4) / .035), 1.1, 0), (sub(58, 1.2, .3, 1.3) * np.minimum(1, t(1.2) / .03), .5, 0), (air(.7, [(0, 130), (.1, 480), (.7, 150)], 1.) * swell(.7, .05, .6), 1., 0), (band(kit.fire(s, 1.2, 10), 90, 1600, 1) * swell(s, .05, 1.35), .9, .01), (rec('bassbow', 1., s, .3, 50, 700, 4) * swell(s, .15, 1.2), .25, .02))
@sound(-26, 1, .22, 1.7, 6500)
def BirdSparks(): # 3.0-4.0: twenty, light as glass, each higher than the last
    q = .045 * np.arange(20) + R(-.004, .004, 20); out = []
    for i, a in enumerate(q): k = .55 * 2.4 ** (i / 19) * R(.94, 1.06); out.append((mix((die(blow('tin', 1.5 * k, .12, lo=500), .022), 1, 0), (die(blow('anvil', .75 * k, .12, lo=800), .016), .6, 0), (die(blow('clave', .8 * k, .05), .006), .4, 0)), R(.55, 1) * (1 - .3 * i / 19), a))
    return mix(*out, (kit.fire(1., .4, 8) * swell(1., .1, .8), .2, 0))
@sound(-16, 2, .24, 1.8, 5200, snap=1.)
def RootsBurn():  # one blow, and they are gone in a second: dry and fast
    k = R(.94, 1.06); s = 1.; return mix((die(blow('hide', .8 * k, .4), .08), .8, 0), (die(blow('slit', .6 * k, .2), .04), .6, 0), (kit.fire(s, 1.6, 40) * swell(s, .03, .85), 1, .01), (air(.8, [(0, 300), (.12, 1100), (.8, 260)], 1.) * swell(.8, .04, .7), .8, .01), (debris(.8, 34, 'slit', 300, 4200, .35, (.7, 1.8), .018), .9, .01), (debris(.8, 20, 'guirohit', 250, 3000, .35, (.5, 1.2), .02), .6, .02))
def dull_(x): return band(x, None, 300, 1)
@sound(-20, 6, .1, .9, 5600, 2400)
def HitUnder():   # laid UNDER any blow of his while he is cracked (stability Mid): a little more body, and something in him that cracks: two or three dry splits over 300 Hz, 12 to 45 ms behind the edge, all a phone has to play
    k = R(.94, 1.06); low = drive(mix((die(blow('skinopen', .68 * k, .5), .09), 1, 0), (die(blow('hide', .55 * k, .5), .1), .8, 0), (sub(48 * k, .4, .1), .3, 0)) / 1.6, 2.6); low = dull_(low * np.minimum(1, t(len(low) / SR)[:len(low)] / .01))
    def split(p): return mix((die(blow('crack', .6 * p, .1, lo=350), .016), 1, 0), (die(blow('slit', 1.5 * p, .1), .022), .8, 0), (die(blow('block', .7 * p, .08), .014), .5, .001))
    return mix((low, .36, .004), (drive(mix((split(k), 1, 0), (split(1.25 * k), .6, R(.013, .019)), (split(.85 * k), .5, R(.027, .034)), (debris(.07, 5, 'slit', 500, 3600, .3, (.9, 1.7), .02), .4, .01)) / .6, 3.), .5, .022))[:n(.3)]
@sound(-27, 1, .4, 3.4, 2600)
def TuneNote():   # the words "Less life. Harder blows.": the first held note of the tune in Ashfall, the same celli, and no more
    return lay((score.play('cello', 45, 1.6, 0, .25, 1.6), 1, 0), (score.play('bass', 33, 1.5, 0, .5, 1.5), .25, .05))
@sound(-24, 1, .34, 2.8, 3200)
def FlameFall():  # the opening: a small light comes down through the cold. 1.6 s, and then nothing for a second
    s = 1.6; return mix((air(s, [(0, 900), (s, 240)], .35) * swell(s, .7, .5), .6, 0), (kit.fire(s, .9, 12) * swell(s, .5, .7), .7, 0), (die(blow('hidesoft', .62, .5), .14), .9, s - .12), (sparks(.4, 8), .25, s - .1))
@sound(-20, 3, .2, 1.1, 2600)
def FlameUp():    # the small brother of FlameCatch: less life, more fire. A skin, a gulp of air, and it stands higher. .5 s
    k = R(.95, 1.06); s = .5; return mix((die(blow('skinopen', .7 * k, .5), .08) * np.minimum(1, t(.5) / .02), 1., 0), (sub(56 * k, .5, .12, 1.3) * np.minimum(1, t(.5) / .02), .4, 0), (air(s, [(0, 120), (.06, 520 * k), (s, 190)], 1.) * hit(s, .03, .1), 1.2, 0), (band(kit.fire(s, 1.3, 4), 90, 1500, 1) * swell(s, .035, .45), .6, .0))
@sound(-20, 3, .18, 1.1, 2200)
def FlameDown():  # the fire goes back into him: a breath that closes. It sinks and it has no note, so nothing is won by it
    k = R(.94, 1.06); s = .6; return mix((air(s, [(0, 420 * k), (.12, 360 * k), (s, 120)], .9) * swell(s, .18, .4), 1, 0), (band(kit.fire(s, 1., 0), 80, 600, 1) * swell(s, .03, .5), .5, 0), (die(blow('hidesoft', .7 * k, .3), .06), .4, .2))
@sound(-20, 4, .16, 1.1, 4200)
def BurnAway():   # as the cinders of Nour: 0-.12 it goes black, dry ticks; .1-.6 the fire eats through it from one side, fullest at .3, and lets go; to 1.2 s loose cinders, fewer and smaller
    k = R(.92, 1.08); s = .66; fire = mix((band(kit.fire(s, 1.5, 8), 110, 1700, 1), 1., 0), (air(s, [(0, 220), (.3, 640 * k), (s, 200)], 1.) * .9, 1, 0)); u = t(s); m = min(len(u), len(fire)); fire = fire[:m] * np.interp(u[:m], (0, .08, .3, .46, .64), (0, .12, 1, .7, 0)) ** 1.3
    tick = lambda p, d: die(chunk('slit', .03, p, 400, 3600), d); ash = [(tick(R(.9, 1.7), .005), .5 * R(.5, 1) * (1 - (a - .5) / .75) ** 1.3, a) for a in np.sort(.52 + .68 * kit.rng.beta(1, 1.5, 15))]
    return mix((fire, 1, 0), *[(tick(R(.6, 1.1), .008), R(.2, .4), a) for a in R(.0, .13, 6)], (chunk('brick', .5, .4 * k, 250, 2600) * lazy(.5, 34, 0, 1) ** 2 * swell(.5, .25, .25), .35, .1), (die(blow('hidesoft', .6 * k, .3), .07), .22, .5), *ash)
@sound(-28, 4, .2, 1.6, 3600)
def WindowLight():# a lamp goes on behind somebody's window
    k = R(.9, 1.1); return mix((die(blow('hidesoft', 1. * k, .3), .07), .6, 0), (kit.fire(.6, .9, 5) * swell(.6, .04, .5), 1, 0), (air(.35, [(0, 200), (.08, 520 * k), (.35, 190)], .9) * swell(.35, .04, .28), .6, 0), (die(blow('block', .5 * k, .08), .015), .2, 0))

# ═══ what each of the people does all day ═══ Clips_people.json says when. He may stand there for minutes: short, six takes, all of it under 2 kHz and far under a voice
def _sleeper_out(k): # 1.7 s. It opens at once (the clip begins here), is fullest at .25 and sinks: warm air through a long soft throat, and under it the folds only just touching. No pulses, so it is no snore
    s = 1.7; e = np.interp(t(s), (0, .045, .25, .8, 1.3, 1.66, s), (0, .75, 1, .62, .26, .03, 0)) * (1 + .1 * lazy(s, 5, -1, 1)); thr = air(s, [(0, 300 * k), (.35, 430 * k), (s, 215 * k)], .3); up_ = air(s, [(0, 820 * k), (.35, 1060 * k), (s, 640 * k)], .3)
    x = mix((thr, 1, 0), (up_, .34, 0), (say(s, [(0, 92 * k), (.4, 86 * k), (s, 66 * k)], [(0, 'o'), (.4, 'a'), (1., 'o'), (s, 'u')], 1.55, .9, 0., .012, .06, .5), .62, 0))[:n(s)]; return x * e
def _sleeper_in(k):  # 1.6 s, lighter and higher, the wing lifts: feathers slide over each other at the top
    s = 1.6; e = np.interp(t(s), (0, .15, 1.1, 1.45, s), (0, .25, 1, .8, 0)); x = mix((air(s, [(0, 260 * k), (1.2, 560 * k), (s, 520 * k)], .32), 1, 0), (air(s, [(0, 900 * k), (1.2, 1500 * k), (s, 1400 * k)], .3), .2, 0), (say(s, [(0, 62 * k), (s, 78 * k)], [(0, 'u'), (s, 'o')], 1.55, 1.1, 0., .012, .06, .4), .25, 0))[:n(s)] * e
    return mix((x, .55, 0), *[(cloth(R(.12, .2), 520 + 60 * j, 3400, 80, .3), R(.14, .24), .95 + .13 * j + R(-.03, .03)) for j in range(5)])
@sound(-18, 1, .14, 1.2, 4200, loop=26.4)
def SleeperBreath(): # the sleeping bird before it is woken: six breaths of 4.4 s, none like the other. Each begins with the breath OUT: 0-1.7 out, still to 2.5, in to 4.1, held to 4.4
    P = []
    for i, k in enumerate((1., .95, 1.03, .97, 1.05, .93)): g = (1., .88, .96, .84, .94, .9)[i]; P += [(_sleeper_out(k), g, 4.4 * i), (_sleeper_in(k * R(.97, 1.03)), g * R(.85, 1), 4.4 * i + 2.5)] + [(cloth(.22, 480, 2800, 60, .3), .12, 4.4 * i + R(.9, 1.2))] * (i % 3 == 1)
    return fit(mix(*P), n(26.4))
@sound(-24, 4, .14, 1.1, 4600)
def SleeperTwitch():   # he is close: the feathers lift and lie down again, and something in the throat that is not yet a voice. .6 s
    k = R(.93, 1.08); s = .34; fe = mix(*[(cloth(R(.1, .16), 420 + 90 * j, 3400, 90, .25), (.5, .8, 1, .7, .4)[j], .075 * j + R(0, .02)) for j in range(5)]); v_ = say(s, [(0, 128 * k), (.1, 150 * k), (s, 112 * k)], [(0, 'm'), (.1, 'o'), (s, 'u')], 1.35, 1.1, 0., .02, .1, .4) * swell(s, .07, .24)
    return mix((fe, .8, 0), (v_ / np.abs(v_).max(), .6, .14), (die(blow('hidesoft', .7 * k, .3), .06), .2, .4))
@sound(-16.5, 3, .14, 1.2, 5600)
def SleeperStir():   # shut roots were struck beside her: one breath IN, quick and wide, .55 s, she holds it, lets half of it go and stops. All the wing feathers rise with the head. It lies higher than his swing and runs across two of his blows
    k = R(.95, 1.06); s = .62; e = np.interp(t(s), (0, .05, .42, .55, s), (0, .5, 1, .8, 0)); inn = mix((air(s, [(0, 420 * k), (.5, 900 * k), (s, 860 * k)], .34), 1, 0), (air(s, [(0, 1300 * k), (.5, 2300 * k), (s, 2200 * k)], .34), .75, 0), (say(s, [(0, 78 * k), (s, 104 * k)], [(0, 'u'), (.5, 'a'), (s, 'a')], 1.4, 1., 0., .012, .06, .5), .4, 0))[:n(s)] * e
    o = .42; out = mix((air(o, [(0, 620 * k), (o, 330 * k)], .3), 1, 0), (air(o, [(0, 1500 * k), (o, 900 * k)], .3), .4, 0), (say(o, [(0, 92 * k), (o, 74 * k)], [(0, 'a'), (o, 'u')], 1.5, .9, 0., .012, .06, .5), .5, 0))[:n(o)] * np.interp(t(o), (0, .05, .24, .3, o), (0, .8, .5, .05, 0))
    fe = mix(*[(cloth(R(.12, .17), 700 + 110 * j, 4600, 95, .22), (.45, .6, .8, 1., 1., .7, .45)[j], .03 + .085 * j + R(0, .02)) for j in range(7)]); return mix((inn, 1, 0), (fe, 1.1, 0), (out, .5, .74))
@sound(-34, 6, .1, 1., 2600, 1800)
def HabitAsh(): s = R(.26, .36); return mix((chunk('sand', s, R(.24, .34), 160, 1500) * lazy(s, 30, .3, 1) * swell(s, s * .35, s * .55), 1, 0), (die(rec('guirohit', R(.28, .38), .1, 0, 180, 1400), .03), .35, s * R(.3, .5)), (die(blow('hidesoft', R(1.3, 1.6), .12), .03), .25, .01))   # the Old Bird: one claw through cold ash
@sound(-34, 6, .12, 1.1, 2400, 1600)
def HabitWarm(): return mix(*[(chunk('sand', .17, R(.22, .3), 170, 1300) * swell(.17, .07, .09), R(.6, 1), .22 * i) for i in range(3)], (cloth(.5, 200, 1200, 30, .3), .3, 0))                        # the Old Bird by the fire: dry palms, three times, as warm_habit_4 and _5 do
@sound(-32, 6, .12, 1.1, 3000, 2000)
def HabitStone(): k = R(.88, 1.12); d = R(.1, .13); return mix((rope(.13, [(0, 40), (.13, 75)], .4, 200, 1800) * swell(.13, .07, .04), .5, 0), (die(blow('brick', .7 * k, .12, lo=180, hi=2400), .028), .7, d), (die(blow('slit', .75 * k, .1), .02), .7, d), (die(blow('hidesoft', 1.3 * k, .15), .035), .5, d), (die(blow('slit', .84 * k * R(.94, 1.06), .1), .014), R(.15, .35), d + R(.04, .07)))  # the Boy: the knot drawn tight, and stone on stone
@sound(-35, 6, .1, 1., 2800, 1800)
def BoyHop(): k = R(.92, 1.1); return mix((cloth(.2, 230, 1500, 50, .25), .9, 0), (breath(.22, .05, .15, 'hu', .8, .15), .55, .01), (die(blow('hidesoft', 1.5 * k, .12), .03), .5, 0))                       # the Boy without stones: cloth and a small breath. He lands .31 s later: FootstepWood
@sound(-33, 6, .12, 1.1, 2800, 1800)
def HabitLoaf(): k = R(.88, 1.12); return mix((die(blow('boxlow', 1.35 * k, .2), .04), .7, 0), (die(blow('hidesoft', 1.25 * k, .2), .05), 1, 0), (die(blow('log', .8 * k, .14), .025), .5, .004), (cloth(.2, 200, 1400, 40, .3), .4, .03))                       # the Baker: a loaf on the tray
@sound(-32, 6, .18, 1.5, 2800, 1700)
def HabitRope(): s = R(.4, .55); return mix((rope(s, [(0, 9), (s * .6, R(22, 30)), (s, 12)], R(.22, .29), 110, 1500) * swell(s, s * .5, s * .35), 1, 0), (chunk('sand', s, .3, 250, 1500) * swell(s, s * .4, s * .3), .2, 0))  # the Rope Man: a hand's width
def drop_(k=1.): m = .05; f = slide(m, [(0, 420 * k), (m, 820 * k)]); return mix((np.sin(2 * np.pi * np.cumsum(f) / SR) * hit(m, .003, .009), .2, 0), (die(blow('bubble', R(.8, 1.2), .07), .016), 1, 0))   # a drop: real water, and the small hollow it leaves
@sound(-33, 6, .14, 1.2, 3000, 2000)
def HabitWring(): s = R(.3, .4); return mix((cloth(s, 220, 1500, 40, .5), .8, 0), (chunk('bubble', s, R(.6, .8), 200, 2200) * swell(s, s * .4, s * .4), .8, .04), *[(drop_(R(.8, 1.25)), R(.25, .6), s + a) for a in np.sort(R(-.06, .2, 3))])  # the Washer: cloth twisted, water runs out
@sound(-32, 6, .14, 1.2, 3000, 2000)
def HabitWater(): s = .34; return mix((die(blow('hidesoft', R(1.2, 1.5), .15), .04), .6, 0), (chunk('bubble', s, R(.5, .7), 180, 2200) * hit(s, .02, .1), 1, 0), (cloth(.2, 220, 1400, 45, .2), .5, 0), *[(drop_(R(.75, 1.1)), R(.2, .5), a) for a in np.sort(R(.1, .36, 3))])  # the Washer: the coat goes back into the water

# ═══ the Old Bird, x 66 ═══ not the sleeping one. He lights her cold hearth: it catches, the frost runs off her, she lifts her head to one light, and only then she speaks
# Her clip `thaw`, 2.3 s: fire at 0, frost .17-.89, from .89 she looks at the light, words from 2.1
@sound(-21, 1, .24, 1.6, 3600)
def HearthCatch(): # a bowl that has been cold for years: a dull cough, dry twigs, and it stands within .3 s
    s = 2.3; return mix((die(blow('hide', .66, .5), .12), .8, 0), (air(1.1, [(0, 140), (.12, 640), (1.1, 170)], 1.1) * swell(1.1, .09, .95), 1.1, 0), (die(blow('skinopen', .6, 1.2) * np.minimum(1, t(1.2) / .04), .35), .6, .04), (debris(.6, 9, 'slit', 300, 3000, .4, (.7, 1.5), .02), .4, .06), (kit.fire(s, 1.4, 30) * swell(s, .15, 1.9) * np.interp(t(s), [0, .12, .3, s], [1, 1, .4, .35]), 1., .01))
@sound(-19, 1, .1, .9, 5600)
def FrostRun():    # .72 s, from the first picture in which the frost lets go to the last: thin ice off feathers, many cracks and then few, and it turns to drops
    s = .72; y = mix(*[(die(chunk('brick', .03, R(1., 1.7), 1100, 4600), R(.003, .007)), R(.15, 1) ** 1.5 * (1 - .5 * a / s), a) for a in s * .95 * R(0, 1, 46) ** 1.5], *[(die(blow('clave', R(.5, .8), .05, lo=500), R(.005, .009)), R(.1, .4), a) for a in s * .7 * R(0, 1, 6)])
    return mix((y, 1.3, 0), *[(drop_(R(.6, 1.15)), R(.2, .5), a) for a in np.sort(s * (.35 + .6 * R(0, 1, 6)))], (cloth(.6, 400, 2600, 50, .4), .5, .05))
@sound(-31, 1, .4, 3.8, 3000, 2000)
def GoalNote():    # THE GOAL, one held note: an A, violins without weight, a viola an octave under. There within .4 s, and from 1.2 s on it steps back, because she begins to speak. Kept for the far light and for nothing else
    y = lay((score.play('violin', 69, 3.6, 0, .35, 2.2), 1, 0), (score.play('viola', 57, 3.4, 0, .5, 2.2), .55, .02), (score.play('cello', 45, 3., 0, .8, 2.2), .18, .05)); return y * np.interp(np.arange(len(y)) / SR, [0, .9, 1.35, 6], [1, 1, .36, .3])[:, None]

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

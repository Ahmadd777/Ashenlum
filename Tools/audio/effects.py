# Every sound effect in the game. Run: py -3 Tools/audio/effects.py  (writes Assets/Sound/Effects)
# Name_1.wav, Name_2.wav are takes of the same sound; Assets/Editor/AudioBuilder.cs puts them in the bank.
import os, sys
import numpy as np
from kit import *

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Assets', 'Sound', 'Effects'))
SOUNDS = {}


def sound(level, takes=1, wet=0.12, size=0.6):
    def add(f): SOUNDS[f.__name__] = (f, level, takes, wet, size); return f
    return add


def v(x, by=0.06): return x * (1 + rng.uniform(-by, by))
def thump(f, sec, decay, drop=2.5): return tone(slide(sec, [(0, f * drop), (0.05, f), (sec, f * 0.8)])) * hit(sec, 0.002, decay)
def air(sec, a, b, c, up, down, octv=0.7): return sweep(noise(sec), slide(sec, [(0, a), (sec * 0.45, b), (sec, c)]), octv) * swell(sec, up, down)
def crumble(sec, count, lo=200, hi=2500):
    return mix(*[(band(noise(0.09), v(lo, .4), v(hi, .4), 1) * hit(0.09, 0.001, v(0.018, .5)), rng.uniform(.3, 1), abs(rng.exponential(sec / 3)) % sec) for _ in range(count)])


# ── the player ──
# Bare talons on packed earth: a soft low knock, then the grit under it.
@sound(-36, 5, .06)
def Footstep(): return mix((thump(v(105, .12), .09, .022, 2), 1.2, 0), (band(noise(.07), v(500), v(2600), 1) * hit(.07, .001, .014), .7, 0), (crumble(.06, 4, 900, 4500), .35, .012))
@sound(-31, 2, .08)
def Jump(): return mix((air(.22, v(420), 1500, 700, .015, .16, .7), 1, 0), (crumble(.1, 6, 500, 3200), .5, 0), (thump(v(130), .1, .025, 1.6), .6, 0))
@sound(-32, 2, .1)
def Land(): return mix((thump(v(72), .2, .055, 2.2), 1.6, 0), (band(noise(.14), 180, 1700, 1) * hit(.14, .002, .035), .9, 0), (crumble(.18, 10, 400, 3200), .5, .015))
# Lumens are drops of light, so they ring like glass and not like coins.
@sound(-21, 3, .2, .8)
def Pickup():
    m = rng.choice((81, 83, 86))
    return mix((tone(hz(m), .5, (1, .12, .2)) * hit(.5, .003, .1), .6, 0), (tone(hz(m + 7), .6, (1, .1)) * hit(.6, .003, .14), .5, .055), (metal(v(3100), .3, .06, (1, 1.51)), .06, 0))
@sound(-30, 2, .05)
def UIClick(): return mix((tone(slide(.08, [(0, 520), (.08, 760)]), None, (1, .25)) * hit(.08, .001, .02), .6, 0), (band(noise(.03), 1800, 7000) * hit(.03, .001, .005), .5, 0))
@sound(-24, 2)
def DoubleJump():  # wings opening: a soft beat and a glint
    return mix((air(0.32, v(500), 1500, 700, .05, .2), 1, 0), (band(noise(.2), 90, 500) * hit(.2, .01, .05), .9, 0), (tone(slide(.35, [(0, 700), (.35, 1250)]), None, (1, .3)) * swell(.35, .03, .3), .16, .02))
@sound(-32, 2, 0.05)
def WallSlide(): return rough(band(noise(.4), 700, 4200, 1), 60, .7) * swell(.4, .06, .25)
@sound(-22, 2)
def Dash(): return mix((air(.38, v(600), 2600, 500, .03, .3, .9), 1, 0), (thump(75, .2, .06), .8, 0), (saw(slide(.3, [(0, 180), (.3, 60)])) * swell(.3, .02, .25), .08, 0))
@sound(-21, 2, .2, 1.0)
def FlareDash():
    return mix((air(.6, v(500), 3400, 300, .03, .5, 1.1), 1, 0), (thump(58, .4, .13), 1.4, 0), (rough(band(noise(.6), 900, 7000, 1), 90, .9) * hit(.6, .02, .2), .5, .02), (metal(620, .6, .25), .12, 0))
@sound(-13, 3)
def Kill(): return mix((crumble(.3, 16), .8, .02), (thump(95, .28, .08), 1.3, 0), (air(.35, 2600, 1200, 300, .01, .3), .8, 0), (metal(v(480), .5, .16), .16, 0))
@sound(-19, 2)
def HitTaken(): return mix((thump(70, .4, .12), 1.6, 0), (drive(band(noise(.16), 300, 3500, 1) * hit(.16, .001, .035), 3), .8, 0), (tone(slide(.5, [(0, 520), (.5, 170)]), None, (1, .5, .3)) * hit(.5, .005, .16), .3, .01), (metal(v(1400), .5, .16), .14, 0))
@sound(-19, 1, .5, 2.4)
def Death():
    s = 2.4
    return mix((thump(46, 1.2, .4), 1.8, 0), (air(1.6, 3000, 900, 90, .02, 1.5, 1), .8, 0), (tone(slide(s, [(0, 293), (s, 98)]), None, (1, .4, .25, .1)) * swell(s, .02, 2.2), .35, 0), (tone(slide(s, [(0, 311), (s, 92)]), None, (1, .3)) * swell(s, .1, 2.1), .25, 0), (metal(210, 2.2, .9), .25, .05))
@sound(-23, 1, .35, 1.6)
def Heal():
    notes = [(tone(hz(m), 1.1, (1, .25, .08)) * hit(1.1, .015, .32), .4, i * .07) for i, m in enumerate((62, 69, 74, 77, 81))]
    return mix((air(.7, 300, 1400, 2600, .25, .4), .5, 0), *notes)
@sound(-28, 1, .2)
def BurstCharge(): return mix((air(1.1, 200, 700, 2600, .9, .15, .6), 1, 0), (tone(slide(1.1, [(0, 110), (1.1, 330)]), None, (1, .5, .3)) * swell(1.1, .9, .15), .3, 0))
@sound(-19, 1, .3, 1.4)
def Burst(): return mix((thump(52, .7, .2), 1.7, 0), (air(.8, 3500, 1600, 250, .01, .7, 1.1), 1, 0), *[(tone(hz(m), 1.2, (1, .3)) * hit(1.2, .01, .35), .22, .02 * i) for i, m in enumerate((62, 69, 74, 81))])
@sound(-23, 2, .2, .9)
def Shot(): return mix((fm(slide(.45, [(0, 900), (.45, 300)]), .45, 1.5, 2) * hit(.45, .003, .12), .5, 0), (air(.4, 1200, 3000, 900, .02, .3), .8, 0), (thump(110, .15, .04), .6, 0))
@sound(-24, 1, .1)
def DiveFall(): return mix((air(.55, 3200, 1800, 500, .04, .3, .6), 1, 0), (saw(slide(.55, [(0, 520), (.55, 130)])) * swell(.55, .03, .3), .1, 0))
@sound(-18, 2, .25, 1.1)
def DiveLand(): return mix((thump(48, .6, .18), 1.9, 0), (crumble(.45, 22, 150, 1800), .8, .01), (metal(v(330), .8, .28), .25, 0), (band(noise(.3), 100, 900, 1) * hit(.3, .002, .07), 1, 0))
@sound(-24, 1, .15)
def RailRide(): return mix((sweep(noise(.9), slide(.9, [(0, 2500), (.9, 5200)]), .3) * swell(.9, .05, .5), .7, 0), (fm(slide(.9, [(0, 420), (.9, 880)]), .9, 2.01, 1.5) * swell(.9, .05, .5), .25, 0))

# ── weapons ──
# A swing has to be heard over the music every single time, and a landed blow over the swing.
@sound(-16, 4, .06)
def Attack(): return mix((air(.24, v(900), 3400, 900, .025, .16, .6), 1, 0), (air(.2, v(300), 900, 300, .02, .14, .7), .8, 0), (metal(v(1650), .4, .1, (1, 1.51, 2.32)), .06, .03))
@sound(-12, 5, .08)
def HitDealt(): return mix((thump(v(82), .22, .06, 3), 1.7, 0), (drive(band(noise(.12), 350, 4200, 1) * hit(.12, .001, .022), 3), 1, 0), (crumble(.16, 7, 700, 5000), .5, .01), (metal(v(900), .3, .06, (1, 1.47, 2.6)), .16, 0))
@sound(-17, 3)
def SwingFist(): return mix((air(.16, v(500), 1300, 600, .02, .1), 1, 0), (thump(v(120), .1, .03), .6, 0))
@sound(-16, 3)
def SwingSpear(): return mix((air(.3, v(900), 3600, 1700, .06, .15, .45), 1, 0), (metal(v(1900), .35, .09), .05, .05))
@sound(-16, 3)
def SwingKatana(): return mix((air(.24, v(2600), 6200, 3000, .05, .12, .4), 1, 0), (metal(v(2700), .5, .16, (1, 1.51, 2.32)), .05, .04))
@sound(-13, 1, .3, 1.6)
def DrawCut(): return mix((air(.4, 1800, 7800, 2500, .03, .3, .5), 1, 0), (metal(2350, 1.6, .5, (1, 1.506, 2.31, 3.1)), .16, .02), (thump(60, .35, .1), 1.1, .03))
@sound(-16, 2, .3, 1.2)
def Lance(): return mix((fm(slide(.5, [(0, 1500), (.5, 700)]), .5, 1.41, 1.8) * hit(.5, .004, .14), .4, 0), (air(.35, 2000, 5200, 2500, .02, .25), .8, 0))
@sound(-20, 3, .2, .8)
def Clang(): return mix((metal(v(760), .8, .22, (1, 1.47, 2.09, 2.56, 3.9, 5.1), .85), .5, 0), (band(noise(.05), 2500, 9000) * hit(.05, .001, .01), .8, 0), (thump(150, .1, .03), .6, 0))

# ── small enemies: everything here has feathers or used to ──
def chirp(points, sec, vowel='e', growl=0, br=.1):
    f = slide(sec, points) * (1 + .03 * np.sin(2 * np.pi * 31 * t(sec)))
    y = voice(f, vowel, br) + .4 * tone(f)
    return rough(y, growl, .8) if growl else y
@sound(-26, 3, .15)
def EnemyTell(): return chirp([(0, v(520)), (.07, v(820)), (.22, v(610))], .24, 'e', 45) * swell(.24, .03, .1)
@sound(-24, 2)
def EnemyLunge(): return mix((chirp([(0, v(700)), (.18, v(380))], .2, 'a', 60) * swell(.2, .01, .12), 1, 0), (air(.25, 500, 1500, 500, .03, .18), .7, 0))
@sound(-24, 2, .15)
def EnemyDive(): return mix((chirp([(0, v(1300)), (.1, v(1700)), (.4, v(850))], .42, 'i', 0) * swell(.42, .02, .2), .8, 0), (air(.45, 900, 2600, 800, .1, .2), .8, 0))
@sound(-25, 2, .2)
def EnemyShot(): return mix((band(noise(.12), 500, 3000, 1) * hit(.12, .002, .03), 1, 0), (tone(slide(.22, [(0, 620), (.22, 210)]), None, (1, .4)) * hit(.22, .003, .06), .6, 0))
@sound(-22, 1, .15)
def BruteTell(): return mix((chirp([(0, 150), (.5, 230)], .55, 'o', 28, .3) * swell(.55, .1, .15), 1, 0), (crumble(.4, 8), .3, .1))
@sound(-21, 2, .12)
def BruteCharge(): return mix((chirp([(0, 260), (.4, 170)], .45, 'a', 35, .3) * swell(.45, .02, .3), 1, 0), (air(.5, 300, 1100, 400, .04, .4), 1, 0), (thump(62, .25, .07), 1.2, 0))
@sound(-25, 1, .35, 1.6)
def WitchAim(): return (tone(slide(.7, [(0, 440), (.7, 698)]), None, (1, .2, .3)) + .6 * tone(slide(.7, [(0, 466), (.7, 659)]))) * swell(.7, .5, .15) * .3
@sound(-22, 2, .3, 1.2)
def WitchCast(): return mix((fm(slide(.6, [(0, 1100), (.6, 350)]), .6, 2.7, 3) * hit(.6, .004, .16), .4, 0), (air(.5, 2500, 1200, 500, .01, .4), .8, 0), (thump(90, .2, .05), .7, 0))
@sound(-24, 1, .4, 1.4)
def WitchBlink(): return mix((air(.6, 400, 3500, 6000, .45, .1, .5), .8, 0), (metal(1240, .9, .3, (1, 1.34, 2.1)), .2, .42))
@sound(-23, 2, .2)
def GulperLeap(): return mix((chirp([(0, 130), (.12, 210), (.3, 120)], .32, 'o', 22, .4) * swell(.32, .02, .2), 1, 0), (sweep(noise(.4), slide(.4, [(0, 300), (.4, 1600)]), .5) * swell(.4, .02, .3), .9, .03))
@sound(-22, 2, .15)
def GulperSnap(): return mix((band(noise(.05), 900, 5000) * hit(.05, .001, .008), 1.6, 0), (thump(170, .12, .03), 1.2, 0), (tone(slide(.18, [(0, 260), (.18, 520)])) * hit(.18, .01, .05), .5, .02))
@sound(-27, 2, .4, 1.6)
def MothDrain(): return mix((rough(tone(slide(.8, [(0, 620), (.8, 300)]), None, (1, .5, .3)), 38, .9) * swell(.8, .1, .5), .5, 0), (air(.8, 3000, 1500, 600, .2, .5), .6, 0))
@sound(-22, 1, .15)
def GrubRoll(): return mix((metal(310, .4, .1, (1, 1.7, 2.6, 3.7)), .4, 0), (rough(band(noise(.4), 200, 1800, 1), 25, .9) * swell(.4, .02, .25), 1, 0))
@sound(-22, 2, .15)
def GrubFire(): return mix((air(.7, 250, 900, 400, .05, .5, 1.3), 1.2, 0), (rough(band(noise(.7), 1000, 6000, 1), 70, 1) * swell(.7, .05, .5), .4, 0), (thump(80, .2, .06), .8, 0))
@sound(-25, 2, .2)
def BatScreech(): return chirp([(0, v(1500)), (.08, v(2300)), (.3, v(1700))], .32, 'i', 75) * swell(.32, .02, .15)
@sound(-22, 1, .2, .9)
def GolemBreath(): return mix((air(1.0, 180, 700, 260, .3, .4, 1), 1.2, 0), (chirp([(0, 75), (.9, 95)], 1.0, 'u', 18, .4) * swell(1., .2, .4), .7, 0))
@sound(-18, 2, .25, 1.0)
def GolemSlam(): return mix((thump(50, .6, .16), 1.9, 0), (metal(190, .9, .3, (1, 1.6, 2.4, 3.3, 4.7), .8), .4, 0), (crumble(.4, 16), .6, .02))

# ── bosses ──
@sound(-17, 1, .45, 2.0)
def BirdScream():
    s = 1.3
    f = slide(s, [(0, 700), (.12, 1250), (.7, 1080), (s, 520)]) * (1 + .035 * np.sin(2 * np.pi * 24 * t(s)))
    return mix((rough(voice(f, 'a', .3), 70, .6) * swell(s, .03, .6), 1, 0), (rough(voice(f * .502, 'e', .2), 50, .6) * swell(s, .05, .6), .7, 0))
@sound(-20, 2, .15)
def BirdDash(): return mix((air(.42, 700, 3200, 600, .03, .3, .9), 1, 0), (chirp([(0, v(950)), (.25, v(620))], .28, 'a', 55) * swell(.28, .01, .18), .5, 0), (thump(70, .2, .06), .8, 0))
@sound(-21, 2, .2)
def BirdFeathers(): return mix(*[(air(.2, v(3000), 6500, 3500, .02, .15, .4), .8, i * .028) for i in range(6)], (metal(v(2200), .4, .12, (1, 1.51)), .08, .02))
@sound(-17, 2, .3, 1.3)
def BossSlam(): return mix((thump(42, .9, .26), 2.1, 0), (crumble(.6, 28, 120, 1600), .8, .01), (band(noise(.4), 60, 700, 1) * hit(.4, .002, .1), 1.3, 0))
@sound(-18, 1, .5, 2.6)
def MotherCry():
    s = 1.9
    f = slide(s, [(0, 196), (.3, 311), (1.1, 293), (s, 185)]) * (1 + .02 * np.sin(2 * np.pi * 5.5 * t(s)))
    return mix((voice(f, 'o', .25) * swell(s, .15, .9), 1, 0), (voice(f * 1.0595, 'a', .1) * swell(s, .3, .9), .6, 0), (rough(voice(f / 2, 'u', .3), 30, .7) * swell(s, .1, .9), .8, 0))
@sound(-21, 2, .2)
def MotherSpear(): return mix((air(.35, 600, 2800, 900, .05, .22, .6), 1, 0), (sweep(noise(.3), slide(.3, [(0, 500), (.3, 1500)]), .4) * hit(.3, .01, .08), .8, .05), (thump(85, .2, .05), 1, .08))
@sound(-21, 2, .2)
def MotherReed(): return mix((crumble(.25, 10, 300, 3500), .7, 0), (air(.35, 400, 2200, 1200, .02, .25), 1, 0), (tone(slide(.2, [(0, 150), (.2, 420)]), None, (1, .5)) * hit(.2, .01, .06), .5, 0))
@sound(-22, 1, .35, 1.4)
def MotherSink():
    return mix((sweep(noise(1.0), slide(1.0, [(0, 1100), (1.0, 180)]), .7) * swell(1.0, .05, .7), 1, 0), *[(tone(slide(.09, [(0, v(260, .3)), (.09, v(620, .3))])) * swell(.09, .02, .05), .4, rng.uniform(.2, .9)) for _ in range(9)])
@sound(-23, 1, .5, 2.2)
def MotherLights(): return mix(*[(tone(hz(m), 1.3, (1, 0, .2)) * hit(1.3, .02, .4), .4, i * .09) for i, m in enumerate((76, 77, 83, 84))], (air(.9, 800, 2400, 4000, .5, .3, .4), .3, 0))
@sound(-17, 1, .4, 2.0)
def WardenRoar():
    s = 1.6
    f = slide(s, [(0, 62), (.3, 98), (1.0, 88), (s, 55)])
    return mix((rough(voice(f, 'a', .7), 24, .8) * swell(s, .1, .7), 1.3, 0), (drive(saw(f * .5), 2) * swell(s, .1, .7), .35, 0), (metal(147, 1.6, .6, (1, 1.6, 2.4, 3.3, 4.7), .8), .3, .02), (air(1.4, 300, 1100, 300, .2, .8, 1.2), .6, 0))
@sound(-17, 2, .3, 1.4)
def WardenSlam(): return mix((thump(45, .8, .22), 2, 0), (metal(v(233), 1.4, .45, (1, 1.47, 2.09, 2.56, 3.9), .85), .5, 0), (band(noise(.06), 2000, 8000) * hit(.06, .001, .012), .9, 0), (crumble(.4, 14), .5, .02))
@sound(-20, 1, .2)
def WardenStoke(): return mix((air(.9, 160, 1000, 350, .3, .4, 1.2), 1.3, 0), (rough(band(noise(.9), 900, 6000, 1), 60, 1) * swell(.9, .4, .4), .4, 0))
@sound(-20, 1, .15)
def WardenLeap(): return mix((thump(66, .3, .08), 1.4, 0), (air(.6, 250, 900, 500, .05, .4), 1, 0), (metal(280, .4, .12, (1, 1.7, 2.6)), .25, 0))
@sound(-24, 1, .15)
def WardenFloor(): return mix((rough(band(noise(1.1), 150, 1500, 1), 16, .9) * swell(1.1, .1, .4), 1, 0), *[(metal(v(420), .2, .05, (1, 1.7, 2.6)), .25, i * .13) for i in range(8)])
@sound(-22, 1, .2)
def WardenHeat(): return mix((air(1.0, 300, 1800, 5000, .8, .15, .8), 1, 0), (saw(slide(1.0, [(0, 55), (1.0, 110)])) * swell(1.0, .8, .15), .3, 0))
@sound(-24, 2, .5, 2.0)
def KingWarn(): return (tone(hz(86), .7, (1, 0, .15)) + tone(hz(86) * 1.007, .7) * .8) * swell(.7, .25, .4) * .3
@sound(-19, 2, .4, 1.8)
def KingBeam(): return mix((fm(hz(62), .8, 3.0, 2.5) * hit(.8, .004, .22), .5, 0), (air(.7, 5000, 3000, 800, .01, .6, .8), .8, 0), (thump(55, .5, .14), 1.3, 0), (voice(np.full(n(.8), hz(74)), 'a') * hit(.8, .01, .25), .4, 0))
@sound(-19, 1, .5, 2.4)
def KingRing(): return mix((metal(293, 2.2, .8, (1, 2.0, 2.4, 3.0, 4.2, 5.4), .75), .5, 0), (air(1.0, 500, 2500, 900, .05, .8, 1), .8, 0), (thump(50, .6, .16), 1.3, 0))
@sound(-17, 1, .6, 3.2)
def BossDown():
    s = 2.6
    return mix((thump(38, 1.4, .45), 2.2, 0), (crumble(1.6, 50, 100, 2000), .7, .05), (air(2.2, 4000, 1100, 90, .01, 2.0, 1.2), .8, 0), *[(voice(np.full(n(s), hz(m)), 'a', .05) * swell(s, .5, 1.6), .35, .35) for m in (50, 57, 62, 65, 69)], (metal(147, 2.6, 1.1), .3, 0))

# ── the world ──
@sound(-20, 1, .6, 3.2)
def Arrive():  # stepping into a new region: a low bell and a choir breathing in
    s = 3.0
    return mix((metal(110, 3.0, 1.3, (1, 2.0, 2.4, 3.0, 4.5), .7), .7, 0), (thump(41, 1.2, .4), 1.3, 0), *[(voice(np.full(n(s), hz(m)) * (1 + .004 * np.sin(2 * np.pi * 5 * t(s) + m)), 'o', .04) * swell(s, .9, 1.7), .3, .05) for m in (45, 52, 57, 60, 64)], (air(2.0, 250, 1100, 400, .8, 1.0), .4, 0))
@sound(-21, 1, .3, 1.2)
def GateShut(): return mix((rough(band(noise(.5), 100, 1200, 1), 20, .8) * swell(.5, .05, .1), .8, 0), (thump(48, .6, .16), 1.9, .42), (metal(170, .9, .25, (1, 1.6, 2.4, 3.3)), .4, .42), (crumble(.3, 10), .4, .45))
@sound(-22, 1, .3, 1.4)
def Ignite(): return mix((air(1.0, 200, 1200, 500, .06, .8, 1.3), 1.2, 0), (rough(band(noise(1.0), 1200, 7000, 1), 55, 1) * swell(1.0, .1, .7), .35, 0), (thump(60, .35, .1), 1.3, 0))
@sound(-24, 1, .4, 1.6)
def LampFeed(): return mix((air(.7, 1800, 700, 1500, .1, .4), .6, 0), *[(tone(hz(m), 1.4, (1, .2, .1)) * hit(1.4, .03, .4), .35, .1 + i * .12) for i, m in enumerate((64, 71, 76))])
@sound(-20, 1, .3, 1.1)
def Break(): return mix((crumble(.7, 40, 120, 2400), 1, 0), (thump(60, .5, .13), 1.6, 0), (band(noise(.4), 100, 1500, 1) * hit(.4, .002, .1), 1, 0))
@sound(-26, 2, .2)
def Steam(): return mix((band(noise(1.3), 1500, 8000, 1) * swell(1.3, .06, .9), 1, 0), (air(1.2, 300, 700, 400, .05, .9), .7, 0))
@sound(-24, 1, .5, 2.4)
def Rest(): return mix(*[(pluck(hz(m), 2.6, .3), .5, i * .16) for i, m in enumerate((50, 57, 62, 66, 69, 74))], (air(1.4, 300, 800, 300, .5, .8), .25, 0))
@sound(-20, 1, .5, 2.4)
def Ability(): return mix(*[(tone(hz(m), 2.2, (1, .3, .15, .06)) * hit(2.2, .01, .7), .35, i * .11) for i, m in enumerate((50, 57, 62, 69, 74, 78, 81))], *[(voice(np.full(n(2.4), hz(m)), 'a', .03) * swell(2.4, .7, 1.3), .25, .5) for m in (62, 66, 69)], (thump(50, .7, .2), 1.1, 0))
@sound(-25, 1, .15)
def Interact(): return mix((tone(hz(74), .3, (1, .3)) * hit(.3, .004, .07), .5, 0), (tone(hz(81), .35, (1, .2)) * hit(.35, .004, .09), .5, .06))
@sound(-24, 1, .15)
def Buy(): return mix(*[(metal(v(f, .02), .6, .16, (1, 1.51, 2.7)), .4, i * .055) for i, f in enumerate((1568, 2093, 2637, 3136))])
@sound(-28, 1, .05)
def UIBack(): return mix((tone(slide(.12, [(0, 620), (.12, 400)]), None, (1, .3)) * hit(.12, .002, .03), .6, 0), (band(noise(.03), 1500, 6000) * hit(.03, .001, .006), .5, 0))
@sound(-27, 1, .08)
def Paper(): return mix(*[(rough(band(noise(.16), 900, 7000, 1), 110, .9) * swell(.16, .03, .09), g, s) for g, s in ((1, 0), (.7, .11), (.4, .2))])

# ── voices: one short syllable for every couple of letters, so each speaker is known with the eyes shut ──
def syllable(notes, vowels, sec, br=.06, growl=0, low=.0, bend=.12):
    m, w = rng.choice(notes), rng.choice(list(vowels)); L = v(sec, .18)
    f = slide(L, [(0, hz(m) * (1 + rng.uniform(-bend, bend))), (L * .4, hz(m)), (L, hz(m) * (1 - rng.uniform(0, bend)))])
    y = voice(f, w, br)
    if growl: y = rough(y, 34, growl)
    tick = band(noise(.02), 1200, 6000, 1) * hit(.02, .001, .005)
    return mix((y * swell(L, .018, L * .55), 1, 0), (tick, rng.uniform(0, .25), 0), (tone(hz(m - 12), L) * swell(L, .02, L * .6), low, 0))
@sound(-19, 8, .12)
def VoiceSoft(): return syllable((57, 59, 60, 62), 'oua', .13, .14)
@sound(-19, 8, .1)
def VoiceDealer(): return syllable((50, 52, 53, 57), 'aeo', .1, .1, .5)
@sound(-19, 8, .15)
def VoiceBird(): return mix((syllable((69, 71, 74, 76), 'ie', .09, .05, .35, 0, .3), 1, 0), (tone(slide(.06, [(0, v(1900, .1)), (.06, 1300)])) * hit(.06, .002, .02), .12, 0))
@sound(-17, 8, .45, 2.2)
def VoiceKing(): return mix((syllable((38, 41, 43), 'oa', .22, .05, .2, .5), 1, 0), (syllable((50, 53, 57), 'oa', .22, .03), .35, .01))
@sound(-18, 8, .1)
def VoiceSmith(): return syllable((43, 45, 46, 48), 'ao', .14, .08, .6, .3)
@sound(-20, 8, .3, 1.4)
def VoiceOld(): return syllable((62, 63, 65, 58), 'eui', .15, .3, .25)
@sound(-18, 8, .4, 2)
def VoiceMirror(): return mix((syllable((57, 60, 64), 'ou', .16, .1), 1, 0), (syllable((57, 60, 64), 'ou', .16, .1), .45, .07))

# ── the weapon graves and the smith ──
@sound(-15, 1, .4, 2.2)
def WeaponPull(): return mix((rough(band(noise(1.0), 500, 5200, 1), 60, .8) * swell(1.0, .7, .15), .6, 0), (metal(520, 2.2, .7, (1, 1.51, 2.32, 3.1, 4.4), .8), .4, .95), (thump(46, 1, .3), 1.8, .95), (air(1.2, 3800, 1600, 300, .01, 1, 1), .5, .95))
@sound(-15, 3, .2, .9)
def Temper(): return mix((metal(v(690), 1.0, .26, (1, 1.47, 2.09, 2.56, 3.9), .85), .5, 0), (thump(95, .2, .05), 1.2, 0), (crumble(.25, 9, 2500, 8000), .3, .02))
@sound(-16, 1, .5, 2.6)
def SealLit(): return mix((metal(196, 2.6, 1.0, (1, 2.0, 2.4, 3.0, 4.5), .75), .5, 0), (thump(49, .8, .25), 1.3, 0), *[(tone(hz(m), 1.8, (1, .3)) * hit(1.8, .02, .5), .2, .1 + i * .09) for i, m in enumerate((62, 69, 74))])
@sound(-14, 1, .5, 2.8)
def SealOpen(): return mix((rough(band(noise(2.4), 60, 900, 1), 14, .8) * swell(2.4, .3, .8), 1, 0), (thump(41, 1.2, .4), 2, 2.2), (crumble(1.8, 40, 120, 1600), .5, .3), *[(voice(np.full(n(2.8), hz(m)), 'a', .05) * swell(2.8, 1.2, 1.2), .25, .2) for m in (50, 57, 62, 66)])

# ── the Shattered Spires ──
@sound(-23, 2, .3, 1.6)
def Gust(): return mix((air(1.7, 400, v(1500, .2), 500, .5, 1.0, .5), 1, 0), (air(1.6, 1500, 3400, 1600, .6, .8, .15), .35, .05))
@sound(-19, 2, .3)
def KiteCall(): return chirp([(0, v(1050)), (.12, 1500), (.45, 820)], .45, 'i', 45)
@sound(-18, 2, .25)
def KiteDive(): return mix((air(.5, 900, 3600, 1400, .1, .25, .35), 1, 0), (chirp([(0, 1300), (.4, 700)], .4, 'i', 50), .25, 0))
@sound(-18, 1, .2)
def SentinelWake(): return mix((crumble(.7, 26, 150, 2600), 1, 0), (rough(band(noise(.6), 90, 700, 1), 18, .9) * swell(.6, .15, .2), .9, 0), (chirp([(0, 210), (.5, 150)], .5, 'o', 28), .4, .25))
@sound(-17, 2, .2)
def SentinelThrow(): return mix((air(.35, 700, 2400, 700, .04, .22, .6), 1, 0), (crumble(.2, 8, 400, 3500), .6, .02))
@sound(-14, 1, .5, 2.6)
def MatriarchCry(): return mix((chirp([(0, 420), (.25, 980), (.9, 860), (1.6, 380)], 1.6, 'a', 38, .2), 1, 0), (chirp([(0, 430), (.3, 1010), (1.6, 370)], 1.6, 'i', 50, .2), .5, .04), (air(1.5, 900, 3000, 700, .2, .9, .8), .5, 0))
@sound(-15, 2, .25, 1.2)
def MatriarchDive(): return mix((air(.7, 700, 3300, 600, .25, .3, .5), 1, 0), (chirp([(0, 1100), (.5, 500)], .5, 'a', 45), .3, .05), (thump(60, .3, .1), 1, .45))
@sound(-16, 1, .4, 2)
def MatriarchGust(): return mix((air(2.0, 250, 1300, 400, .3, 1.2, .9), 1.2, 0), (thump(50, .4, .14), 1.2, 0), (thump(50, .4, .14), 1.0, .4), (thump(50, .4, .14), .8, .8))

# ── the Dim Archive ──
@sound(-20, 2, .3, 1.4)
def LampOut(): return mix((air(.5, 2600, 900, 200, .01, .4, .9), 1, 0), (tone(slide(.7, [(0, 392), (.7, 185)]), None, (1, .3)) * hit(.7, .01, .22), .35, 0))
@sound(-22, 2, .4, 2)
def DarkDrain(): return mix((voice(slide(.8, [(0, v(120)), (.8, 88)]), 'u', .5) * swell(.8, .2, .5), .6, 0), (air(.8, 900, 400, 150, .2, .5, 1), .8, 0), (thump(44, .3, .12), 1.1, 0))
@sound(-18, 2, .4, 1.8)
def WraithRise(): return mix((voice(slide(.9, [(0, 95), (.9, v(210))]), 'u', .7) * swell(.9, .7, .15), .8, 0), (air(.9, 200, 900, 2000, .7, .15, .8), .6, 0))
@sound(-16, 2, .3)
def WraithGrasp(): return mix((air(.35, 2000, 900, 300, .01, .3, .9), 1, 0), (voice(slide(.4, [(0, 260), (.4, 110)]), 'a', .6) * hit(.4, .005, .16), .6, 0), (thump(70, .2, .06), 1, 0))
@sound(-16, 2, .3, 1.4)
def ArchivistStaff(): return mix((thump(62, .4, .12), 1.6, 0), (metal(v(410), 1.2, .35, (1, 2.4, 3.0, 4.5)), .35, 0), (crumble(.3, 10, 200, 2400), .5, .01))
@sound(-15, 1, .5, 2.6)
def LibrarianCry(): return mix(*[(voice(slide(1.9, [(0, hz(m)), (.5, hz(m + 1)), (1.9, hz(m - 5))]), w, .35) * swell(1.9, .3, 1.1), .5, .03 * i) for i, (m, w) in enumerate(((45, 'o'), (51, 'e'), (57, 'u'), (62, 'i')))], (air(1.8, 500, 2500, 500, .3, 1.1, 1), .35, 0))
@sound(-18, 3, .2)
def BookThrow(): return mix((rough(band(noise(.3), 700, 6000, 1), 70, 1) * swell(.3, .03, .2), 1, 0), (air(.3, 600, 1900, 700, .03, .2), .8, 0))
@sound(-18, 1, .4, 1.8)
def LibrarianBlink(): return mix((air(.6, 300, 1400, 4200, .45, .1, .8), 1, 0), (rough(band(noise(.6), 900, 7000, 1), 90, 1) * swell(.6, .4, .15), .5, 0))

# ── the Mirror Lake ──
def glass(count, sec): return mix(*[(metal(v(2600, .5), .7, v(.12, .4), (1, 1.7, 2.9), .7), rng.uniform(.15, .5), abs(rng.exponential(sec / 3)) % sec) for _ in range(count)])
@sound(-21, 2, .5, 2.2)
def Reveal(): return mix(*[(tone(hz(m), 1.2, (1, .15)) * hit(1.2, .03, .35), .4, i * .05) for i, m in enumerate(rng.permutation((74, 78, 81, 86))[:3])], (glass(3, .2), .15, 0))
@sound(-15, 2, .25, 1.2)
def GlassBreak(): return mix((glass(14, .4), .8, 0), (band(noise(.12), 2500, 11000, 1) * hit(.12, .001, .03), 1, 0), (thump(120, .1, .03), .6, 0))
@sound(-18, 2, .4, 1.8)
def CraneCall(): return mix((chirp([(0, v(620)), (.15, 880), (.6, 760)], .6, 'e', 60), 1, 0), (metal(1760, 1.0, .3, (1, 2.01)), .15, .05))
@sound(-15, 2, .25)
def KnightLunge(): return mix((air(.5, 400, 1900, 500, .08, .3, .8), 1, 0), (metal(v(300), .7, .18, (1, 1.47, 2.09, 2.9)), .4, .1), (thump(58, .35, .1), 1.4, .12))
@sound(-14, 3, .3, 1.3)
def MirrorSlash(): return mix((air(.28, v(1500), 5200, 1800, .03, .18, .45), 1, 0), (metal(v(1320), .9, .25, (1, 1.51, 2.32, 3.3)), .2, .02))
@sound(-15, 1, .3, 1.4)
def MirrorDash(): return mix((air(.5, 600, 3000, 600, .04, .35, .7), 1, 0), (glass(5, .3), .25, .05))
@sound(-12, 1, .35, 1.8)
def MirrorSlam(): return mix((thump(45, .8, .22), 2, 0), (glass(12, .5), .5, .02), (band(noise(.4), 100, 1800, 1) * hit(.4, .002, .1), .9, 0))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for name, (f, level, takes, wet, size) in SOUNDS.items():
        if only and name not in only: continue
        for i in range(takes):
            y = hall(f(), size, wet, 4500)
            keep = np.nonzero(np.abs(y).max(1) > np.abs(y).max() * .0015)[0][-1] + n(.01)
            y = y[:keep]; y[-n(.01):] *= np.linspace(1, 0, n(.01))[:, None]
            l, p = save(os.path.join(OUT, f'{name}_{i + 1}.wav'), y, level)
            print(f'{name}_{i + 1:<3} {len(y) / SR:5.2f}s  loud {l:6.1f}  wanted {level}  peak {p:.2f}')

# Every sound effect in the game. Run: py -3 Tools/audio/effects.py  (writes Assets/Sound/Effects)
# Name_1.wav, Name_2.wav are takes of the same sound; Assets/Editor/AudioBuilder.cs puts them in the bank.
# Dark on purpose (2026-12-24, his words: like Elden Ring, the Souls games and Resident Evil). See "the dark set" in kit.py.
import os, sys
import numpy as np
import kit
from kit import *

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Assets', 'Sound', 'Effects'))
SOUNDS = {}


def sound(level, takes=1, wet=.22, size=1.4, cut=3400, room=2300):
    """wet and size: the hall it stands in. cut: how dull it is."""
    def add(f): SOUNDS[f.__name__] = (f, level, takes, wet, size, cut, room); return f
    return add


v = vary
def cloth(sec=.25, f=700): return whoosh(sec, f * .7, f * 1.3, f * .6, sec * .3, sec * .6, .9)
def stones(sec, count, lo=90, hi=900): return grains(sec, count, lo, hi, .03, .4)
def toll(m, sec=4., decay=1.6): return iron(hz(m), sec, decay, .5)

# ── the player ──
# A small thing in wet ash: heel, grit, and the wood answering underneath.
@sound(-35, 5, .16, 1.2, 2600)
def Footstep(): return mix((sub(v(68), .22, .045, 2), 1.2, 0), (thud(140, 900, .1, .02), .8, 0), (grains(.1, 5, 500, 2200, .008), .4, .01))
@sound(-31, 2, .14)
def Jump(): return mix((cloth(.34, v(520)), 1, 0), (sub(v(74), .2, .04, 1.8), .8, 0), (breath(.2, .04, .14, 'h', 1.0, .5), .25, .02))
@sound(-28, 2, .2)
def Land(): return mix((sub(v(54), .5, .10), 1.7, 0), (thud(90, 800, .25, .05), 1, 0), (stones(.25, 8, 200, 1400), .5, .01), (cloth(.25, 500), .4, .02))
# Lumens: an ember dropped into a cup. Low, and it does not ring for joy.
@sound(-25, 3, .4, 2.4, 2600)
def Pickup():
    m = rng.choice((57, 60, 62)); return mix((tone(hz(m), .9, (1, .2, .06)) * hit(.9, .006, .16), .7, 0), (tone(hz(m + 7), 1., (1, .1)) * hit(1., .01, .2), .35, .06), (thud(200, 900, .1, .02), .5, 0), (fire(.3, .4, 3), .3, 0))
@sound(-31, 2, .12, 1.0, 2400)
def UIClick(): return mix((sub(v(110), .16, .03, 1.5), 1, 0), (thud(250, 1300, .06, .009), .9, 0))
@sound(-24, 2, .22)
def DoubleJump(): return mix((cloth(.36, 480), 1, 0), (cloth(.3, 300), .9, .05), (sub(62, .3, .07), 1, 0), (fire(.35, .7, 4), .5, .02))
@sound(-31, 2, .12, 1.0, 2600)
def WallSlide(): return rough(band(noise(.42), 220, 1500, 1), 38, .85) * swell(.42, .06, .25)
@sound(-22, 2, .2)
def Dash(): return mix((whoosh(.42, 260, v(1000), 200, .03, .34, 1.), 1, 0), (sub(56, .4, .10), 1.2, 0), (cloth(.3, 420), .5, .02))
@sound(-19, 2, .3, 1.8)
def FlareDash(): return mix((whoosh(.7, 200, 1300, 140, .03, .6, 1.2), 1, 0), (sub(46, .8, .22), 1.6, 0), (fire(.9, 1.2, 14) * swell(.9, .02, .7), 1, .02))
# A death is a body, not a pop: it breaks, it drops, and something leaves it.
@sound(-13, 3, .3, 1.9, 3000)
def Kill(): return mix((sub(v(50), 1.0, .24), 2, 0), (flesh(.45, 14), 2., 0), (bone(v(520)), .9, .02), (bone(v(410)), .8, .07), (breath(.9, .05, .8, 'ho', 1.3, .7), .35, .12), (thud(60, 420, .4, .09), .9, .26))
@sound(-17, 2, .25, 1.6, 3000)
def HitTaken(): return mix((sub(48, .8, .20), 2, 0), (flesh(.3, 9), 1.8, 0), (bone(v(620)), .8, .01), (throat([(0, v(230)), (.25, 130)], .3, 'ho', .6, .7, 1.0) * swell(.3, .01, .22), .35, .03), (tone(slide(1., [(0, 146), (1., 92)]), None, (1, .3)) * hit(1., .02, .3), .4, 0))
@sound(-15, 1, .5, 4.5, 1500, 1500)
def Death():
    return lay((sub(41, 3.4, 1.1, 2.2, 3), 2.2, 0), (sub(41, 1.4, .3), 1, .0), (toll(38, 6, 2.2), .5, .02), (men((50, 53, 57, 62, 63), 6., .9, 4.6, 'o', .14), .9, .15), (men((38, 45), 6., .3, 5, 'u', .1), .8, .1), (breath(2.6, .4, 2., 'ho', 1.4, .6), .3, .5))
@sound(-22, 1, .4, 2.6, 2600)
def Heal(): return lay((fire(1.6, 1., 10) * swell(1.6, .3, 1.), .9, 0), (men((50, 57, 62), 2.2, .5, 1.4, 'o'), .6, .1), (breath(.9, .5, .3, 'uh', 1.1, .3), .4, 0), (sub(55, .7, .2), .7, .35))
@sound(-27, 1, .3, 1.8, 2400)
def BurstCharge(): return mix((whoosh(1.2, 90, 260, 1100, 1., .15, .8), 1, 0), (fire(1.2, 1., 8) * swell(1.2, 1., .12), .8, 0), (saw(slide(1.2, [(0, 41), (1.2, 82)]), None, 14, 1.1) * swell(1.2, 1., .12), .25, 0))
@sound(-15, 1, .4, 2.6, 2800)
def Burst(): return mix((sub(42, 1.6, .42), 2.2, 0), (fire(1.6, 1.4, 22) * swell(1.6, .01, 1.4), 1.1, 0), (whoosh(1., 1500, 700, 110, .01, .9, 1.2), 1, 0))
@sound(-21, 2, .3, 1.8)
def Shot(): return mix((sub(v(64), .4, .1), 1.2, 0), (fire(.6, 1.2, 8) * swell(.6, .01, .5), .9, 0), (whoosh(.5, 500, 1200, 300, .02, .4), .8, 0))
@sound(-24, 1, .2)
def DiveFall(): return mix((whoosh(.6, 1400, 800, 220, .05, .3, .7), 1, 0), (cloth(.6, 300), .6, 0))
@sound(-14, 2, .4, 2.4, 2800)
def DiveLand(): return mix((sub(38, 1.4, .36), 2.4, 0), (stones(.8, 26, 70, 900), .9, .01), (thud(50, 500, .5, .1), 1.4, 0), (iron(v(92), 1.6, .4), .25, 0))
@sound(-25, 1, .3)
def RailRide(): return mix((iron(v(140), 1.1, .5), .4, 0), (sweep(noise(1.), slide(1., [(0, 500), (1., 1300)]), .4) * swell(1., .06, .5), 1, 0))

# ── weapons ──
# A swing is a weight going through air. A blow is what the weight does: low, wet, and the bone last.
@sound(-19, 4, .14, 1.2)
def Attack(): return mix((whoosh(.34, v(260), v(980), 260, .05, .22, .7), 1, 0), (whoosh(.3, 120, 330, 110, .05, .2, .8), 1, 0), (iron(v(610), .7, .16), .035, .05))
@sound(-11, 5, .24, 1.7, 3300)
def HitDealt(): return mix((sub(v(54), .9, .21), 2.3, 0), (flesh(.32, 10), 2.2, 0), (thud(180, 1800, .14, .026), 1.9, 0), (bone(v(560)), .9, .006), (iron(v(300), .8, .16), .12, .004))
@sound(-19, 3, .14, 1.2)
def SwingFist(): return mix((cloth(.24, v(420)), 1, 0), (whoosh(.22, 100, 280, 100, .03, .15), .9, 0))
@sound(-18, 3, .16, 1.3)
def SwingSpear(): return mix((whoosh(.36, v(240), v(900), 380, .08, .2, .55), 1, 0), (creak(.2, [(0, 60), (.2, 90)]), .10, .05), (iron(v(520), .8, .2), .04, .08))
@sound(-18, 3, .18, 1.4, 4200)
def SwingKatana(): return mix((whoosh(.3, v(420), v(1700), 600, .06, .17, .5), 1, 0), (iron(v(840), 1.0, .28), .06, .05), (whoosh(.26, 130, 300, 120, .05, .18), .7, 0))
@sound(-12, 1, .45, 3., 3600)
def DrawCut(): return mix((whoosh(.5, 500, 2300, 500, .04, .4, .6), 1, 0), (iron(392, 2.6, .8), .22, .02), (sub(42, 1.2, .32), 1.8, .05), (flesh(.3, 8), .6, .06))
@sound(-16, 2, .35, 2.)
def Lance(): return mix((fire(.7, 1.3, 9) * swell(.7, .01, .55), .9, 0), (whoosh(.45, 600, 1900, 500, .02, .35), .8, 0), (sub(58, .5, .13), 1.2, 0))
@sound(-17, 3, .4, 2.2, 4200)
def Clang(): return mix((iron(v(262), 1.8, .42, .75), .7, 0), (iron(v(590), .9, .2, .7), .35, 0), (thud(300, 3000, .06, .012), 1, 0), (sub(74, .4, .09), 1.2, 0))

# ── small enemies: they are birds that died and did not lie down. Throats, not songs ──
def rasp(points, sec, say='hr', up=.05, down=.12, size=1.05, gr=.9, air=.8): return throat(points, sec, say, gr, air, size) * swell(sec, up, down)
@sound(-25, 3, .3, 1.8, 2800)
def EnemyTell(): return mix((rasp([(0, v(92)), (.3, v(150)), (.42, 120)], .44, 'or', .12, .14), 1, 0), (bone(v(330)), .18, .02), (bone(v(300)), .14, .09))
@sound(-22, 2, .25, 1.6, 2800)
def EnemyLunge(): return mix((rasp([(0, v(210)), (.3, 105)], .36, 'ah', .01, .25, 1.1), 1, 0), (cloth(.34, 420), .8, 0))
@sound(-22, 2, .35, 2., 2800)
def EnemyDive(): return mix((rasp([(0, v(310)), (.1, 390), (.5, 190)], .55, 'eh', .03, .3, 1.0), 1, 0), (whoosh(.55, 300, 1100, 260, .15, .25), .9, 0))
@sound(-24, 2, .3)
def EnemyShot(): return mix((flesh(.2, 5), .9, 0), (sub(v(92), .3, .07), 1.2, 0), (rasp([(0, 170), (.2, 90)], .22, 'oh', .01, .16), .5, 0))
@sound(-21, 1, .35, 2., 2400)
def BruteTell(): return mix((throat([(0, 48), (.6, 74)], .8, 'or', .9, .5, 1.7) * swell(.8, .2, .2), 1, 0), (stones(.6, 7), .3, .1))
@sound(-19, 2, .3, 1.8, 2400)
def BruteCharge(): return mix((throat([(0, 96), (.6, 54)], .7, 'ao', .9, .5, 1.7) * swell(.7, .02, .45), 1, 0), (sub(46, .6, .14), 1.7, 0), (sub(46, .5, .12), 1.2, .28), (stones(.6, 12), .6, 0))
@sound(-25, 1, .55, 3.2, 1900)
def WitchAim(): return lay((men((51, 52, 57), 1.0, .7, .2, 'u', .2, .5), 1, 0), (breath(.9, .7, .15, 'uh', 1., .5), .5, 0))
@sound(-21, 2, .4, 2.4, 2600)
def WitchCast(): return mix((sub(v(58), .6, .15), 1.3, 0), (whoosh(.7, 1100, 600, 160, .01, .6), 1, 0), (rasp([(0, 240), (.4, 120)], .45, 'eh', .01, .35, 1.0, .6, 1.4), .5, 0))
@sound(-24, 1, .5, 2.8, 2200)
def WitchBlink(): return mix((breath(.7, .55, .1, 'ah', 1., .6), 1, 0), (sub(52, .5, .12), 1.2, .55))
@sound(-22, 2, .35, 1.8, 2400)
def GulperLeap(): return mix((throat([(0, 62), (.15, 105), (.4, 58)], .45, 'uo', .8, .4, 1.6) * swell(.45, .02, .3), 1, 0), (sweep(noise(.5), slide(.5, [(0, 160), (.5, 800)]), .6) * swell(.5, .02, .4), 1, .03), (flesh(.3, 7), .5, 0))
@sound(-19, 2, .25, 1.5, 3000)
def GulperSnap(): return mix((bone(v(380)), .8, 0), (bone(v(300)), .7, .012), (sub(70, .4, .08), 1.7, 0), (flesh(.22, 7), .9, 0))
@sound(-26, 2, .5, 2.8, 2000)
def MothDrain(): return mix((breath(1.1, .3, .7, 'uh', .9, .9), 1, 0), (rough(band(noise(1.1), 120, 700, 1), 26, 1) * swell(1.1, .2, .7), .8, 0))
@sound(-23, 1, .25, 1.4, 2400)
def GrubRoll(): return mix((rough(band(noise(.5), 80, 800, 1), 17, .95) * swell(.5, .03, .3), 1.2, 0), (stones(.45, 9), .7, 0))
@sound(-20, 2, .3, 1.8, 2600)
def GrubFire(): return mix((fire(.9, 1.6, 12) * swell(.9, .04, .7), 1.2, 0), (sub(50, .5, .12), 1.2, 0))
@sound(-25, 2, .45, 2.6, 3000)
def BatScreech(): return mix((rasp([(0, v(430)), (.08, 620), (.35, 380)], .38, 'ea', .02, .2, .8, 1., .9), 1, 0), (cloth(.3, 500), .4, .02))
@sound(-21, 1, .4, 2.4, 1900)
def GolemBreath(): return mix((throat([(0, 34), (1.2, 44)], 1.4, 'uo', .9, .8, 2.2) * swell(1.4, .4, .6), 1, 0), (breath(1.4, .4, .6, 'uo', 1.9, .7), .8, 0), (stones(1.1, 8), .3, .1))
@sound(-14, 2, .45, 2.6, 2600)
def GolemSlam(): return mix((sub(36, 1.6, .40), 2.4, 0), (stones(1., 26, 60, 800), 1, .01), (thud(45, 420, .6, .12), 1.4, 0), (iron(82, 1.8, .5), .3, 0))

# ── bosses ──
@sound(-14, 1, .55, 3.6, 2700)
def BirdScream(): return lay((throat([(0, 180), (.15, 330), (1., 280), (1.8, 120)], 1.8, 'ea', 1., .7, 1.05) * swell(1.8, .03, .9), 1, 0), (throat([(0, 92), (.2, 150), (1.8, 58)], 1.8, 'ao', 1., .5, 1.7) * swell(1.8, .05, .9), .9, 0), (sub(44, 1.4, .4), 1, 0))
@sound(-19, 2, .3, 1.8)
def BirdDash(): return mix((whoosh(.5, 220, 1100, 180, .03, .4, 1.), 1, 0), (sub(50, .5, .13), 1.4, 0), (rasp([(0, 240), (.3, 120)], .34, 'ah', .01, .24, 1.2), .5, 0))
@sound(-20, 2, .25, 1.6)
def BirdFeathers(): return mix(*[(whoosh(.24, 500, v(1500), 500, .03, .18, .5), .7, i * .04) for i in range(6)], (cloth(.4, 300), .8, 0))
@sound(-13, 2, .5, 3., 2400)
def BossSlam(): return mix((sub(33, 2.2, .58), 2.6, 0), (sub(66, .6, .12), 1, 0), (stones(1.3, 34, 55, 800), .9, .01), (thud(40, 420, .8, .16), 1.5, 0))
@sound(-15, 1, .6, 4., 2000)
def MotherCry(): return lay((throat([(0, 98), (.4, 155), (1.6, 140), (2.6, 82)], 2.6, 'oa', .6, .6, 1.5) * swell(2.6, .25, 1.3), 1, 0), (men((46, 47, 53), 2.8, .5, 1.6, 'a', .2, .2), .8, 0), (throat([(0, 49), (2.6, 41)], 2.6, 'uo', .9, .5, 2.) * swell(2.6, .3, 1.3), .7, 0))
@sound(-20, 2, .35, 2., 2600)
def MotherSpear(): return mix((whoosh(.42, 220, 1000, 300, .06, .28, .7), 1, 0), (sub(60, .4, .1), 1.3, .08), (flesh(.25, 6), .7, .06))
@sound(-20, 2, .35, 2., 2600)
def MotherReed(): return mix((creak(.35, [(0, 90), (.35, 30)], (160, 380, 700)), .5, 0), (stones(.35, 9), .8, 0), (sub(58, .4, .1), 1.1, 0))
@sound(-21, 1, .45, 2.6, 1700)
def MotherSink(): return mix((sweep(noise(1.4), slide(1.4, [(0, 700), (1.4, 90)]), .8) * swell(1.4, .05, 1.), 1, 0), *[(tone(slide(.16, [(0, v(120, .3)), (.16, v(240, .3))])) * swell(.16, .03, .1), .5, rng.uniform(.2, 1.2)) for _ in range(9)])
@sound(-22, 1, .6, 4., 1800)
def MotherLights(): return lay((men((57, 58, 64, 65), 2.4, .9, 1.2, 'u', .18, .25), 1, 0), (toll(57, 3, 1.), .25, .1))
@sound(-13, 1, .55, 3.6, 2300)
def WardenRoar(): return lay((throat([(0, 40), (.4, 72), (1.6, 62), (2.4, 34)], 2.4, 'ao', 1., .7, 2.) * swell(2.4, .12, 1.1), 1.3, 0), (iron(73, 2.6, .9), .35, .02), (fire(2.2, 1.5, 20) * swell(2.2, .3, 1.2), .7, 0), (sub(36, 1.6, .5), 1.2, 0))
@sound(-13, 2, .45, 2.6, 3000)
def WardenSlam(): return mix((sub(35, 1.8, .46), 2.4, 0), (iron(v(98), 2.4, .7, .7), .6, 0), (thud(200, 2200, .08, .015), .8, 0), (stones(.8, 16), .7, .02))
@sound(-19, 1, .35, 2., 2200)
def WardenStoke(): return mix((fire(1.3, 1.8, 16) * swell(1.3, .5, .6), 1.3, 0), (breath(1.3, .5, .6, 'uo', 2., .6), .7, 0))
@sound(-18, 1, .3, 1.8, 2400)
def WardenLeap(): return mix((sub(48, .7, .16), 1.8, 0), (whoosh(.7, 110, 420, 180, .06, .5), 1.2, 0), (iron(130, .9, .25), .3, 0))
@sound(-23, 1, .35, 2., 2200)
def WardenFloor(): return mix((rough(band(noise(1.4), 50, 600, 1), 11, .95) * swell(1.4, .1, .5), 1.3, 0), *[(iron(v(150), .5, .12), .25, i * .17) for i in range(8)])
@sound(-22, 1, .35, 2., 2200)
def WardenHeat(): return mix((fire(1.2, 1.4, 12) * swell(1.2, .9, .2), 1, 0), (saw(slide(1.2, [(0, 33), (1.2, 65)]), None, 14, 1.) * swell(1.2, .95, .15), .35, 0))
@sound(-23, 2, .6, 3.4, 1700)
def KingWarn(): return lay((men((62, 63), .9, .35, .45, 'u', .12, .2), 1, 0), (toll(50, 2, .6), .3, .1))
@sound(-15, 2, .5, 3., 2400)
def KingBeam(): return lay((sub(42, 1.4, .36), 2., 0), (whoosh(.9, 1300, 800, 160, .01, .8, 1.), 1, 0), (men((50, 57, 62), 1.4, .02, 1.2, 'a', .12), .7, 0), (fire(1., 1.2, 10) * swell(1., .01, .9), .5, 0))
@sound(-14, 1, .6, 4., 2200)
def KingRing(): return lay((toll(38, 4.5, 1.6), .9, 0), (sub(37, 1.8, .5), 1.8, 0), (whoosh(1.3, 160, 800, 200, .06, 1.1, 1.1), .8, 0))
@sound(-12, 1, .65, 5.5, 1900, 1800)
def BossDown(): return lay((sub(31, 3.6, 1.1), 2.6, 0), (sub(62, 1., .2), 1, 0), (stones(2.6, 60, 50, 900), .7, .05), (breath(3.4, .3, 2.8, 'ao', 1.6, .6), .6, .2), (men((38, 45, 50, 57, 62), 5.4, 1.2, 3.4, 'a', .1), 1., .5), (toll(38, 5.5, 2.), .4, .5))

# ── the world ──
@sound(-16, 1, .65, 5.5, 1700, 1700)
def Arrive(): return lay((toll(33, 6., 2.4), .9, 0), (sub(41, 2.6, .8), 1.8, 0), (men((33, 40, 45, 52), 5.6, 1.8, 3.2, 'o', .1), 1., .2), (whoosh(4., 90, 300, 110, 1.6, 2.2), .6, 0))
@sound(-15, 1, .45, 3., 2400)
def GateShut(): return lay((creak(.9, [(0, 14), (.8, 42), (.9, 60)], (95, 210, 420)), .5, 0), (rough(band(noise(.9), 50, 500, 1), 13, .9) * swell(.9, .1, .1), .9, 0), (sub(36, 1.8, .45), 2.4, .85), (iron(87, 2.6, .8, .7), .55, .85), (stones(.7, 14), .5, .88))
@sound(-19, 1, .4, 2.4, 2600)
def Ignite(): return mix((sub(44, 1.2, .3), 1.8, 0), (whoosh(1.2, 90, 700, 220, .08, 1., 1.3), 1.2, 0), (fire(2., 1.5, 26) * swell(2., .08, 1.4), 1, .05))
@sound(-22, 1, .5, 3., 2200)
def LampFeed(): return lay((fire(1.3, 1.2, 12) * swell(1.3, .15, .9), .9, 0), (toll(45, 3., 1.), .35, .1), (men((45, 52), 2.4, .6, 1.4, 'o'), .5, .1))
@sound(-15, 1, .4, 2.2, 2800)
def Break(): return mix((sub(44, 1., .24), 2, 0), (stones(1.2, 44, 80, 1200), 1.1, 0), (thud(50, 700, .5, .1), 1.2, 0), (creak(.3, [(0, 90), (.3, 25)], (130, 300, 620)), .5, 0))
@sound(-27, 2, .35, 2., 2200)
def Steam(): return band(noise(1.5), 250, 2200, 1) * swell(1.5, .08, 1.1) * lazy(1.5, 14, .5, 1)
@sound(-20, 1, .55, 4., 2200)
def Rest(): return lay((sub(44, 1.4, .36), 1.2, 0), (fire(3.2, 1.2, 34) * swell(3.2, .15, 2.4), .9, 0), (toll(38, 4.5, 1.7), .4, .05), (men((38, 45, 50, 53), 4.6, 1.2, 2.8, 'o', .1), .8, .1))
@sound(-15, 1, .6, 5., 2000)
def Ability(): return lay((sub(37, 2.4, .7), 2., 0), (toll(38, 5.5, 2.), .6, 0), (men((38, 45, 50, 53, 57, 62), 5., 1.4, 3., 'a', .1), 1.1, .2), (fire(2.4, 1.2, 18) * swell(2.4, .3, 1.8), .5, 0))
@sound(-28, 1, .3, 1.6, 2000)
def Interact(): return mix((sub(98, .35, .07, 1.3), 1, 0), (tone(hz(50), .6, (1, .3)) * hit(.6, .006, .12), .5, 0))
@sound(-25, 1, .35, 1.8, 3000)
def Buy(): return mix(*[(iron(v(330, .1), .5, .09), .35, i * .06) for i in range(4)], (thud(120, 900, .16, .03), 1, .02))
@sound(-31, 1, .12, 1., 2000)
def UIBack(): return mix((sub(82, .18, .035, 1.4), 1, 0), (thud(180, 900, .06, .01), .7, 0))
@sound(-27, 1, .15, 1., 3000)
def Paper(): return mix(*[(rough(band(noise(.2), 400, 2800, 1), 70, .9) * swell(.2, .04, .12), g, s) for g, s in ((1, 0), (.7, .13), (.4, .24))])

# ── voices: low, near, half whispered. A syllable for every couple of letters, so each speaker is known with the eyes shut ──
def word(notes, says, sec, size=1.15, grit=.25, air=.5, chorus=0.):
    m, s, L = rng.choice(notes), says[rng.integers(len(says))], v(sec, .22); f = [(0, hz(m) * rng.uniform(.96, 1.12)), (L * .35, hz(m)), (L, hz(m) * rng.uniform(.80, .95))]
    y = mix((throat(f, L, s, grit, air, size, .25) * swell(L, .025, L * .6), 1, 0), (breath(L * 1.2, .02, L, s, size, .3), .28 + air * .3, 0))
    return mix((y, 1, 0), (throat([(a, b * .5) for a, b in f], L, s, grit, air, size * 1.2) * swell(L, .03, L * .6), chorus, .01)) if chorus else y
@sound(-21, 8, .22, 1.6, 2600)
def VoiceSoft(): return word((50, 52, 53, 55), ('ou', 'ua', 'oe'), .20, 1.0, .1, .9)
@sound(-20, 8, .2, 1.4, 2600)
def VoiceDealer(): return word((43, 45, 46, 48), ('ao', 'eo', 'ar'), .17, 1.15, .6, .6)
@sound(-21, 8, .28, 1.8, 2800)
def VoiceBird(): return mix((word((52, 54, 57, 59), ('eh', 'ar', 'ah'), .14, .95, .9, 1.1), 1, 0), (bone(v(420)), .10, 0))
@sound(-16, 8, .5, 2.2, 2000)
def VoiceKing(): return word((31, 33, 36), ('oa', 'ao', 'uo'), .30, 1.6, .6, .5, .7)
@sound(-19, 8, .22, 1.6, 2400)
def VoiceSmith(): return word((36, 38, 40, 41), ('ao', 'or', 'oa'), .20, 1.45, .8, .5)
@sound(-21, 8, .35, 2.2, 2600)
def VoiceOld(): return word((45, 47, 48), ('eu', 'uh', 'oh'), .21, 1.05, .8, 1.5)
@sound(-19, 8, .5, 2., 2000)
def VoiceMirror(): y = word((45, 48, 50), ('ou', 'uo'), .24, 1.1, .1, .9); return mix((y, 1, 0), (y, .5, .11), (y[::-1], .35, .02))

# ── the weapon graves and the smith ──
@sound(-13, 1, .55, 4., 3200)
def WeaponPull(): return lay((rough(band(noise(1.3), 160, 2200, 1), 34, .9) * swell(1.3, .9, .15), .8, 0), (creak(1.2, [(0, 12), (1.2, 50)], (110, 240, 520)), .3, 0), (iron(147, 3.6, 1.2, .72), .5, 1.2), (sub(38, 1.8, .5), 2.2, 1.2), (men((38, 45, 50), 3., .3, 2.4, 'o'), .5, 1.2))
@sound(-14, 3, .35, 2., 4200)
def Temper(): return mix((iron(v(294), 1.6, .4, .75), .7, 0), (sub(62, .5, .12), 1.8, 0), (thud(300, 2600, .06, .012), 1, 0), (grains(.4, 8, 900, 3800, .006), .3, .03))
@sound(-15, 1, .6, 4.5, 2000)
def SealLit(): return lay((toll(43, 5., 1.8), .9, 0), (sub(41, 1.6, .45), 1.8, 0), (fire(1.8, 1.2, 14) * swell(1.8, .1, 1.3), .5, 0), (men((43, 50, 55), 4., .8, 2.6, 'o'), .7, .1))
@sound(-12, 1, .6, 4.8, 2000)
def SealOpen(): return lay((rough(band(noise(3.), 35, 420, 1), 9, .9) * swell(3., .4, .8), 1.2, 0), (creak(2.6, [(0, 9), (2.6, 30)], (80, 170, 330)), .4, .1), (sub(33, 2.4, .7), 2.6, 2.8), (stones(2.4, 40, 50, 800), .5, .3), (men((38, 45, 50, 53), 4.6, 1.6, 2.2, 'a'), .7, .4))

# ── the Shattered Spires ──
@sound(-24, 2, .4, 2.8, 2000)
def Gust(): return mix((whoosh(2.2, 160, v(620, .2), 180, .7, 1.3, .6), 1, 0), (sweep(noise(2.2), slide(2.2, [(0, 420), (1., 700), (2.2, 380)]), .1) * swell(2.2, .8, 1.), .5, 0))
@sound(-19, 2, .45, 2.8, 2800)
def KiteCall(): return rasp([(0, v(260)), (.12, 370), (.6, 170)], .62, 'ea', .02, .35, .95, 1., .8)
@sound(-17, 2, .3, 2., 2800)
def KiteDive(): return mix((whoosh(.55, 260, 1300, 400, .12, .28, .5), 1, 0), (rasp([(0, 330), (.45, 150)], .5, 'ah', .02, .3, 1.), .5, 0), (sub(56, .4, .1), .8, .1))
@sound(-17, 1, .35, 2.2, 2600)
def SentinelWake(): return mix((stones(1.1, 30, 70, 1100), 1, 0), (creak(.9, [(0, 10), (.9, 34)], (100, 220, 430)), .5, 0), (throat([(0, 70), (.7, 46)], .8, 'or', .9, .5, 1.8) * swell(.8, .1, .5), .7, .3))
@sound(-16, 2, .3, 1.8, 2800)
def SentinelThrow(): return mix((whoosh(.4, 200, 850, 220, .05, .26, .7), 1, 0), (stones(.3, 8), .7, .02), (sub(60, .4, .09), 1.1, 0))
@sound(-12, 1, .6, 4., 2700)
def MatriarchCry(): return lay((throat([(0, 130), (.3, 310), (1.2, 270), (2.2, 105)], 2.2, 'ea', 1., .8, 1.1) * swell(2.2, .05, 1.2), 1, 0), (throat([(0, 66), (.3, 128), (2.2, 48)], 2.2, 'ao', 1., .6, 1.8) * swell(2.2, .06, 1.2), 1, .02), (whoosh(2., 180, 800, 160, .3, 1.3), .7, 0), (sub(38, 1.6, .45), 1.2, 0))
@sound(-14, 2, .4, 2.4, 2700)
def MatriarchDive(): return mix((whoosh(.8, 200, 1200, 180, .3, .35, .6), 1, 0), (rasp([(0, 280), (.6, 110)], .65, 'ao', .05, .4, 1.3), .6, .05), (sub(40, 1.1, .3), 1.9, .5))
@sound(-15, 1, .45, 2.8, 2000)
def MatriarchGust(): return mix((whoosh(2.4, 90, 480, 130, .35, 1.5, 1.), 1.3, 0), *[(sub(42, .7, .17), 1.5 - i * .25, i * .42) for i in range(3)], *[(cloth(.4, 240), 1., i * .42) for i in range(3)])

# ── the Dim Archive ──
@sound(-21, 2, .5, 3., 1900)
def LampOut(): return mix((breath(.8, .02, .7, 'ho', 1.2, .4), 1, 0), (sub(58, .7, .18), 1.2, 0), (tone(slide(1.2, [(0, 196), (1.2, 98)]), None, (1, .3)) * hit(1.2, .02, .35), .35, 0))
@sound(-22, 2, .55, 3.4, 1500)
def DarkDrain(): return mix((throat([(0, v(62)), (1.1, 44)], 1.2, 'uo', .8, 1., 1.8) * swell(1.2, .3, .7), 1, 0), (whoosh(1.2, 420, 200, 80, .3, .8, 1.), .9, 0))
@sound(-18, 2, .5, 3., 2000)
def WraithRise(): return mix((throat([(0, 48), (1.1, v(108))], 1.2, 'ua', .7, 1.4, 1.5) * swell(1.2, .95, .18), 1, 0), (breath(1.2, .95, .18, 'uh', 1.4, .6), .9, 0))
@sound(-16, 2, .4, 2.2, 2400)
def WraithGrasp(): return mix((whoosh(.4, 1000, 450, 130, .01, .35, 1.), 1, 0), (rasp([(0, 150), (.4, 62)], .45, 'ah', .01, .35, 1.5), .9, 0), (sub(52, .5, .13), 1.5, 0))
@sound(-15, 2, .45, 2.8, 2600)
def ArchivistStaff(): return mix((sub(45, 1., .25), 2., 0), (iron(v(131), 2., .5), .4, 0), (thud(120, 1300, .1, .02), 1, 0), (stones(.5, 9), .4, .01))
@sound(-13, 1, .6, 4.2, 2200)
def LibrarianCry(): return lay((throat([(0, 82), (.6, 110), (2.6, 52)], 2.6, 'oe', .8, 1.2, 1.5) * swell(2.6, .3, 1.6), 1, 0), (men((39, 45, 46, 51), 2.8, .4, 1.8, 'a', .3, .3), 1, 0), (rough(band(noise(.5), 300, 2200, 1), 60, 1) * swell(.5, .1, .3), .3, .4))
@sound(-19, 3, .25, 1.6, 2800)
def BookThrow(): return mix((rough(band(noise(.36), 250, 2400, 1), 46, 1) * swell(.36, .04, .24), 1, 0), (whoosh(.34, 180, 700, 200, .04, .24), .9, 0))
@sound(-18, 1, .5, 3., 2200)
def LibrarianBlink(): return mix((breath(.7, .55, .1, 'uh', 1.4, .7), 1, 0), (rough(band(noise(.7), 250, 2200, 1), 60, 1) * swell(.7, .5, .15), .7, 0), (sub(48, .6, .15), 1.3, .55))

# ── the Mirror Lake ──
def ice(count, sec): return mix(*[(iron(v(900, .5), 1., v(.14, .4), .6), rng.uniform(.12, .45), abs(rng.exponential(sec / 3)) % sec) for _ in range(count)])
@sound(-22, 2, .6, 4., 2400)
def Reveal(): return lay((men((57, 62, 64), 1.8, .5, 1.1, 'u', .1, .3), 1, 0), (ice(3, .3), .2, .1))
@sound(-14, 2, .4, 2.4, 4200)
def GlassBreak(): return mix((ice(14, .5), .8, 0), (thud(400, 3600, .16, .035), 1, 0), (sub(58, .5, .13), 1.6, 0), (grains(.5, 14, 900, 4200, .008), .5, .02))
@sound(-18, 2, .5, 3., 2600)
def CraneCall(): return mix((rasp([(0, v(170)), (.2, 235), (.8, 150)], .85, 'oa', .04, .45, 1.2, .9, .6), 1, 0), (rasp([(0, 88), (.8, 74)], .85, 'or', .05, .45, 1.7), .5, 0))
@sound(-14, 2, .4, 2.4, 3000)
def KnightLunge(): return mix((whoosh(.55, 140, 700, 160, .09, .35, .9), 1, 0), (iron(v(118), 1.6, .4, .7), .45, .1), (sub(42, .9, .23), 2., .12))
@sound(-16, 3, .4, 2.4, 3600)
def MirrorSlash(): return mix((whoosh(.34, v(320), 1500, 420, .04, .22, .55), 1, 0), (iron(v(440), 1.6, .4), .18, .02), (whoosh(.3, 120, 300, 110, .04, .2), .7, 0))
@sound(-16, 1, .4, 2.4, 3000)
def MirrorDash(): return mix((whoosh(.55, 200, 1000, 180, .04, .4, .8), 1, 0), (ice(4, .3), .2, .05), (sub(50, .5, .12), 1.2, 0))
@sound(-12, 1, .5, 3., 3200)
def MirrorSlam(): return mix((sub(35, 1.8, .46), 2.5, 0), (ice(12, .7), .5, .02), (thud(45, 600, .6, .12), 1.2, 0))


# ── the drowned street ──
def bubbles(sec, count, lo=90, hi=420): return mix(*[(tone(slide(d, [(0, f), (d, f * 1.7)]), None, (1, .2)) * hit(d, .008, d * .4), rng.uniform(.2, .8), a) for d, f, a in [(rng.uniform(.05, .16), rng.uniform(lo, hi), rng.uniform(0, sec)) for _ in range(count)]])
def wash(sec, a, b, up, down): return rough(band(noise(sec), a, b, 1), 5, .5) * swell(sec, up, down)
@sound(-13, 2, .6, 5., 2600)
def BellToll(): return lay((toll(38, 6., 2.4), 1, 0), (iron(v(147), 4.5, 1.6, .7), .35, 0), (sub(49, 1.4, .4), 1.6, 0), (thud(180, 1400, .08, .02), .8, 0))
@sound(-15, 1, .5, 3.6, 2200)
def WaterGoes(): return mix((wash(2.6, 60, 900, .2, 1.8), 1, 0), (whoosh(2.4, 900, 380, 70, .3, 1.6, 1.1), .8, .1), (bubbles(2.4, 46, 60, 260), .55, .2), (sub(36, 2., .6), 1.8, .1))
@sound(-16, 1, .55, 3.8, 2000)
def WaterComes(): return mix((wash(3.6, 50, 700, 1.8, 1.4), 1, 0), (sub(33, 3., .9), 1.8, 0), (whoosh(3.4, 70, 330, 160, 1.8, 1.3, 1.1), .9, 0), (bubbles(3.2, 40, 60, 220), .4, .3))
@sound(-19, 3, .35, 1.8, 3000)
def Splash(): return mix((band(noise(.5), 250, 3200, 1) * hit(.5, .006, .11), .8, 0), (sub(74, .3, .07), 1.2, 0), (bubbles(.5, 12), .5, .06), (grains(.5, 10, 700, 3000, .012), .35, .1))
@sound(-12, 1, .6, 4., 2400)
def LampEaterCry(): return lay((throat([(0, 58), (.5, 96), (2.4, 40)], 2.4, 'oa', 1., .8, 2.) * swell(2.4, .1, 1.5), 1, 0), (throat([(0, 120), (.4, 190), (2.2, 82)], 2.2, 'or', 1., .7, 1.5) * swell(2.2, .1, 1.3), .6, .03), (bubbles(2.2, 30, 60, 200), .5, .1), (sub(36, 1.8, .5), 1.6, 0))
@sound(-14, 2, .4, 2.4, 2800)
def LampEaterSnap(): return mix((band(noise(.7), 120, 2400, 1) * hit(.7, .01, .16), 1, 0), (sub(40, 1., .26), 2.2, .02), (thud(200, 1600, .08, .02), 1.1, .16), (bubbles(.7, 16), .5, .1))
@sound(-17, 2, .4, 2.4, 3200)
def LampSpit(): return mix((whoosh(.45, 180, 760, 240, .05, .3, .8), 1, 0), (rasp([(0, 120), (.3, 64)], .32, 'uo', .01, .26, 1.6), .7, 0), (iron(v(392), .9, .2, .6), .2, .04))

# ── the engine: four blows, for ever. One is the ground, two breathes, three is iron, four is the pawl that lets go ──
@sound(-31, 3, .4, 2.4, 1800)
def BeatOne(): return lay((sub(36, 1.7, .5), 1.7, 0), (thud(50, 420, .5, .09), 1., 0), (iron(v(55, .01), 1.6, .5, .5), .22, 0))
@sound(-37, 3, .34, 2., 2600)
def BeatTwo(): return mix((whoosh(.6, 300, 900, 240, .03, .45, .7), 1, 0), (thud(90, 700, .12, .03), .6, 0))
@sound(-34, 3, .4, 2.4, 2600)
def BeatThree(): return lay((iron(v(110, .01), 1.8, .42, .66), .5, 0), (thud(180, 1800, .09, .018), .6, 0), (sub(48, .8, .24), .9, 0))
@sound(-36, 3, .36, 2., 3000)
def BeatFour(): return mix((iron(v(165, .01), 1., .22, .7), .45, .05), (grains(.2, 5, 300, 1900, .012), .8, 0), (thud(140, 1100, .08, .02), .6, .05))
@sound(-25, 3, .34, 2.2, 2600)
def HammerFalls(): return lay((sub(34, 1.5, .42), 2.2, 0), (thud(90, 1500, .2, .04), 1.2, 0), (iron(v(82, .02), 2., .5, .7), .34, 0), (stones(.6, 9, 90, 900), .4, .05))

@sound(-21, 2, .5, 3.2, 3200)
def WakerCry(): return lay((throat([(0, 82), (.14, 128), (.26, 84), (.4, 140), (.55, 98), (.78, 205), (1.7, 150), (2.7, 48)], 2.7, 'ao', 1., .8, 2.) * swell(2.7, .05, 1.2), 1.1, 0), (saw(slide(2.7, [(0, 164), (.14, 256), (.26, 168), (.4, 280), (.55, 196), (.78, 410), (1.7, 300), (2.7, 90)]), None, 12, 1.) * swell(2.7, .06, 1.1), .22, .01), (iron(73, 2.8, .9), .4, .02), (fire(2.4, 1.6, 20) * swell(2.4, .3, 1.2), .7, .1), (sub(36, 2., .6), 1.4, .7))


def ear(y):
    """How long a sound lives and where it sits, to compare with the games it should resemble."""
    m = both(y).mean(1); w = n(.02); r = np.array([np.mean(m[i:i + w] ** 2) for i in range(0, max(1, len(m) - w), w)]) + 1e-12; p = r.argmax(); d = next(((k - p) * .02 for k in range(p, len(r)) if r[k] < r[p] / 10), (len(r) - p) * .02)
    F = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); s = F.sum(); return d, [round(100 * F[(f >= a) & (f < b)].sum() / s) for a, b in ((0, 120), (120, 500), (500, 1000), (1000, 2500), (2500, 22050))]


def render(f, level, takes, wet, size, cut, dark, path):
    for i in range(takes):
        y = dull(f(), cut); talk = f.__name__.startswith('Voice')
        for _ in range(6): # a blow that is only bass is silence on a laptop: add the growl of its own weight until it carries
            if ear(y)[1][0] < 80: break
            top = np.abs(y).max(); y = y + .16 * np.stack([band(np.tanh(y[:, c] / top * 5) * top, 170, 1500, 1) for c in (0, 1)], 1) + .10 * np.stack([band(y[:, c], 260, None, 1) for c in (0, 1)], 1) * 4
        y = hall(y, size, wet * (1.1 if talk else 1.6), dark); keep = np.nonzero(np.abs(y).max(1) > np.abs(y).max() * (.03 if talk else .003))[0][-1] + n(.01); y = y[:keep]; k = min(len(y), n(.05)); y[-k:] *= np.linspace(1, 0, k)[:, None]
        l, p = save(f'{path}_{i + 1}.wav', y, level); d, s = ear(y); print(f'{f.__name__}_{i + 1:<3}{len(y) / SR:5.2f}s  loud {l:6.1f}/{level}  peak {p:.2f}  -10dB {d:.2f}s  low/body/mid/high/air {s}', flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, (f, *how) in SOUNDS.items():
        if sys.argv[1:] and name not in sys.argv[1:]: continue
        render(f, *how, os.path.join(OUT, name))

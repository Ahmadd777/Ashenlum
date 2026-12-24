# The sound of the opening. py -3 Tools/audio/story.py  writes wav to Temp/audio/story; encode.ps1 makes the mp3.
import os, sys
import effects as fx
from effects import *
from music import far_groan, far_fall, far_throat, wind
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Temp', 'audio', 'story'); fx.SOUNDS = {}; S = {}
def story(level, wet=.5, size=4., cut=2800, room=2000):
    def add(f): S[f.__name__] = (f, level, 1, wet, size, cut, room); return f
    return add
R = np.random.default_rng(5)

@story(-17, .6, 5.)
def world(): return lay((sub(36, 3., .9), 1.8, 0), (toll(33, 6.5, 2.4), .7, 0), (men((33, 40, 45, 49, 52), 7., 1.6, 4.4, 'o', .1), 1.2, .1), (fire(6., 1.2, 60) * swell(6., 1., 4.), .7, .2), *[(whoosh(1.3, 70, 300, 90, .4, .8, 1.), 1.3, 1.2 + i * 1.7) for i in range(3)])
@story(-24, .25, 1.6)
def warm(): return lay((fire(6., 1.2, 90) * swell(6., .3, 2.), 1.2, 0), *[(throat([(0, v(58)), (.6, v(76)), (1.3, 52)], 1.3, 'uo', .5, .6, 1.5) * swell(1.3, .3, .8), .45, .8 + i * 1.5) for i in range(3)])
@story(-22, .5, 4., 2000)
def asleep(): return lay(*[(breath(2.6, 1.1, 1.3, 'uo' if i % 2 else 'ou', 2.4, .35), 1. - .22 * i, i * 2.5) for i in range(3)], (sub(40, 2., .6), .8, 0), (men((33, 40), 7.5, 2., 4., 'u', .08), .6, 0))
@story(-21, .45, 3.4)
def afraid(): return lay(*[(sub(44, .4, .09), 1.6 if k == 0 else 1.1, i * .95 + k * .24) for i in range(6) for k in (0, 1)], (throat([(0, 120), (.25, 190), (.7, 105)], .8, 'uh', 1., 1.1, 1.) * swell(.8, .15, .5), .5, 1.1), (breath(1.2, .7, .4, 'uh', 1., .8), .6, 2.6), (breath(.9, .1, .7, 'ho', 1., .8), .5, 3.9), (far_groan(R), .5, 2.8))
@story(-19, .55, 4.4, 2400)
def greed(): return lay((men((45, 46, 51, 52), 5., 3.6, .5, 'u', .3, .5), 1.3, 0), (creak(4., [(0, 6), (3.6, 26), (4., 9)], (90, 200, 420), .15) * swell(4., 1., .6), .5, .4), (fire(4.6, 1.2, 40) * swell(4.6, 3.4, .5), .8, 0), (sub(38, 1.6, .5), 1.6, 0))
@story(-11, .55, 4.4, 3600)
def theft(): return lay((whoosh(.6, 200, 1500, 300, .3, .25, .7), 1., 0), (sub(33, 3., .9), 2.6, .42), (flesh(.6, 22), 1.6, .4), (bone(340, .3), 1., .44), (iron(110, 4., 1.3, .72), .4, .42), (throat([(0, 150), (.2, 330), (1.4, 250), (2.6, 80)], 2.6, 'ea', 1., .9, 1.4) * swell(2.6, .05, 1.7), 1.1, .55), (fire(2.6, 1.6, 40) * swell(2.6, .05, 2.), .8, .45))
@story(-15, .6, 5., 1800, 1600)
def ash(): return lay((sub(41, 3.2, 1.), 2.2, 0), (toll(38, 6, 2.2), .5, 0), (men((50, 53, 57, 58, 62), 7., 1., 5.4, 'o', .14), 1., .2), (breath(4., .4, 3.4, 'ao', 1.9, .6), 1., .3), (grains(5., 160, 200, 1800, .012, .45), .8, .5))
@story(-15, .5, 4.4, 2600)
def dead(): return lay((creak(2.8, [(0, 5), (1.6, 18), (2.4, 60), (2.8, 90)], (70, 160, 340), .3) * swell(2.8, .3, .1), .8, 0), (sub(34, 2.6, .7), 2.4, 2.7), (stones(2.4, 60, 50, 900), 1., 2.7), (creak(1.6, [(0, 40), (1.6, 6)], (80, 190, 390)), .4, 3.2), (whoosh(5., 90, 320, 100, 1.5, 2.5, .7), .7, 1.))
@story(-20, .55, 4.4, 3600)
def frozen(): return lay((ice(26, 2.8), .5, .1), (creak(2.8, [(0, 30), (1.4, 12), (2.8, 3)], (260, 540, 1100), .3), .35, .1), (breath(1.8, .5, 1.1, 'ho', 1.1, .8), .7, .2), (whoosh(6., 140, 520, 160, 2., 3., .5), 1., .6), (sub(40, 1.6, .5), 1.2, 2.9))
@story(-13, .6, 5., 2600)
def king(): return lay((iron(98, 3., .9, .72), .6, 0), (sub(36, 2.4, .7), 2.4, .02), (thud(200, 2200, .1, .02), 1., 0), *[(iron(v(210, .1), .5, .10), .3, .5 + i * .13) for i in range(5)], (men((29, 36, 41, 44, 48), 7., 1.4, 4., 'a', .08), 1.2, .5), (throat([(0, 38), (.5, 58), (1.6, 46), (2.6, 32)], 2.6, 'oa', .8, .5, 2.1) * swell(2.6, .3, 1.4), 1.3, 2.0), (fire(6.5, 1., 60) * swell(6.5, .8, 3.), .5, 0))
@story(-16, .55, 4.4, 3200)
def away(): return lay((iron(196, 2.6, .8, .6), .5, 0), (thud(300, 2600, .05, .01), .8, 0), (fire(1.4, .9, 26) * swell(1.4, .02, 1.), .8, .02), (whoosh(1.6, 260, 800, 200, .1, 1.4, .6), .8, .05), (throat([(0, 52), (.3, 104), (1.6, 88), (2.4, 40)], 2.4, 'ao', 1., .8, 2.) * swell(2.4, .06, 1.4), 1.5, 1.1), (sub(38, 1.6, .5), 1.8, 1.1))
@story(-18, .5, 5., 2200)
def falling(): return lay((whoosh(5., 420, 260, 70, .5, 3., .6), 1.4, 0), (saw(slide(5., [(0, 82), (5., 27)]), None, 16, 1.) * swell(5., .6, 2.), .25, 0), *[(sub(v(50), .7, .15), 1. - i * .12, .9 + i * .95) for i in range(4)], *[(creak(.6, [(0, 40), (.6, 10)], (110, 240, 470)), .25, .95 + i * .95) for i in range(4)])
@story(-24, .8, 6., 2000)
def below(): return lay((sub(38, 2., .6), 1.4, 0), (tone(slide(.4, [(0, 240), (.4, 330)])) * hit(.4, .004, .07), .5, 1.5), (tone(slide(.4, [(0, 190), (.4, 260)])) * hit(.4, .004, .07), .4, 3.6), (fire(5., .5, 14) * swell(5., 1., 2.), .35, 0), (men((33, 45), 6.5, 2.4, 3.4, 'u', .06), .5, .4), (far_groan(R), .5, 2.2))
@story(-16, .5, 4., 1800)
def heart(): return lay(*[(sub(40, .8, .17, 2.), (2.2 if k == 0 else 1.5) * (.55 + .15 * i), i * 1.35 + k * .27) for i in range(4) for k in (0, 1)], (fire(4.5, 1., 40) * swell(4.5, 2.5, 1.), .6, .8))
@story(-12, .5, 4.4, 2800)
def awake(): return lay((breath(1.1, .85, .12, 'uh', 1.05, .7), 1.6, 0), (sub(37, 2.8, .8), 2.4, 1.05), (fire(4.5, 1.9, 60) * swell(4.5, .04, 3.4), 1.3, 1.05), (whoosh(1.6, 90, 900, 200, .06, 1.4, 1.2), 1.1, 1.05), (men((38, 45, 50, 53, 57), 6., .8, 4., 'a', .1), 1.2, 1.2), (throat([(0, 130), (.2, 250), (1., 170)], 1., 'ea', .9, .9, 1.) * swell(1., .03, .7), .6, 1.3))
@story(-14, .55, 5., 2400)
def climb(): return lay(*[(sub(35, 2., .5), 2.2, i * 1.667) for i in range(4)], *[(sub(52, .8, .16), 1.3, 1.25 + i * 1.667) for i in range(4)], (men((26, 38, 45, 50), 8.5, 1.4, 4.4, 'o', .08), 1.2, 0), *[(men((m,), d + 1.4, .3, 1.2, 'a', .1), .9, s) for m, s, d in ((45, .8, 1.2), (50, 2., .6), (52, 2.6, .9), (53, 3.4, 1.), (52, 4.4, 1.4), (48, 5.8, .5), (50, 6.3, 2.2))], (toll(38, 7, 2.4), .5, 0), (whoosh(8., 90, 300, 110, 3., 4., .7), .5, 0))
@story(-29, .12, 1., 2400)
def turn(): return mix((sub(70, .3, .06, 1.6), 1, 0), (rough(band(noise(.22), 250, 1600, 1), 60, .8) * swell(.22, .04, .14), .5, .0))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, (f, *how) in S.items():
        if not sys.argv[1:] or name in sys.argv[1:]: render(f, *how, os.path.join(OUT, name)); a = os.path.join(OUT, name); os.replace(a + '_1.wav', a + '.wav')
    if not sys.argv[1:] or 'air' in sys.argv[1:]: # under everything, twelve seconds that melt into themselves: he turns the pages at his own pace
        L = 24; T = 4; y = np.stack([wind(L, 95, 240, .7, 31 + c)[:n(L + T)] + .8 * wind(L, 38, 80, .8, 41 + c)[:n(L + T)] + .2 * wind(L, 260, 620, .5, 51 + c)[:n(L + T)] for c in (0, 1)], 1); r = np.sin(np.linspace(0, np.pi / 2, n(T)))[:, None]; y[:n(T)] = y[:n(T)] * r + y[n(L):n(L + T)] * r[::-1]; print('air', save(os.path.join(OUT, 'air.wav'), y[:n(L)], -36))

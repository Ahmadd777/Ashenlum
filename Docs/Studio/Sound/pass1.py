from lib import *
import lib
@sound(-35, 6, .14, 1.0, 4200)
def Footstep():
    return mix((rec('boxlow', R(.7, .85), .16), .8, 0), (rec('shake', R(.3, .42), .14, 0, 250, 3500), .35, .004), (rec('shake', R(.35, .45), .1, 0, 300, 3500), .2, R(.045, .065)))
@sound(-11, 5, .22, 1.5, 4500)
def HitDealt():
    return mix((sub(v(54), .8, .2), 1.2, 0), (rec('clap', R(.5, .62), .2), .5, 0), (rec('boxhard', R(.7, .85), .3), .9, 0), (rec('skin', R(.8, .95), .6), 1.1, .001), (rec('guiro', R(.4, .5), .16), .3, .012))
@sound(-19, 4, .12, 1.1, 4200)
def Attack():
    return mix((air(.32, [(0, 260), (.12, v(1000)), (.32, 240)], .7) * swell(.32, .07, .2), 1, 0), (air(.3, [(0, 130), (.12, 330), (.3, 110)], .9) * swell(.3, .05, .2), .8, 0), (rec('cabasa', R(.3, .4), .1, 0, 200, 2500), .12, 0))
@sound(-21, 10, .12, 1.0, 4200, blow=False)
def VoiceSoft():
    L = R(.14, .22); m = R(105, 135); a, b = str(rng.choice(list('mnbg'))), str(rng.choice(list('oaue')))
    return say(L, [(0, m * 1.05), (L * .4, m), (L, m * R(.8, .93))], [(0, a), (.035, a), (.08, b), (L, str(rng.choice(list('uom'))))], 1., .35, 0.) * swell(L, .015, L * .5)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/p1')

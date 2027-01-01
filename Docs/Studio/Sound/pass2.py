from lib import *
def ashy(sec, pitch, lo, hi): return rec('shakehit', pitch, sec, 0, lo, hi)
@sound(-34, 6, .12, .9, 4600)
def Footstep():
    k = R(.9, 1.15); d = R(.045, .075)   # the heel, then the toes, and ash between them
    return mix((rec('box', .95 * k, .2), .55, 0), (die(rec('skinsoft', 1.25 * k, .25), .05), .6, 0), (rec('guirohit', R(.28, .36), .12, 0, 160, 1400), .32, .003), (rec('shake', R(.17, .23), .15, 0, 180, 1500), .55, .002),
               (chunk('sand', .11, R(.2, .3), 250, 2200) * hit(.11, .01, .035), .4, d), (rec('boxlow', 1.5 * k, .1), .22, d))
@sound(-11, 5, .2, 1.5, 5200)
def HitDealt():
    k = R(.93, 1.07)
    dry = mix((rec('clap', .42 * k, .22), .8, 0), (rec('clap', .55 * k, .2), .5, R(.007, .014)), (rec('boxhard', .62 * k, .35), 1.0, 0), (rec('box', .8 * k, .3), .7, 0), (rec('skin', .95 * k, .7), 1.1, 0), (rec('guiro', R(.34, .42), .2, 0, 150, 2600), .55, R(.012, .02)))
    return mix((drive(dry / 2.2, 2.2), 1., 0), (sub(54 * k, .8, .19), .42, 0), (rec('bark', R(.38, .46), .3), .12, .02))
@sound(-19, 4, .1, 1., 4600)
def Attack():
    return mix((air(.26, [(0, 320), (.06, v(900)), (.26, 210)], .8) * swell(.26, .05, .2), 1, 0), (air(.26, [(0, 150), (.06, 380), (.26, 120)], 1.) * swell(.26, .035, .2), .9, 0), (rec('shake', R(.2, .26), .16, 0, 200, 1800), .3, 0), (rec('guiro', R(.3, .4), .06, 0, 200, 1500), .07, 0))
@sound(-21, 10, .07, .7, 4600, blow=False)
def VoiceSoft():
    L = R(.12, .2); m = R(98, 128); a = str(rng.choice(list('mnbgh'))); b = str(rng.choice(list('oaue'))); c = str(rng.choice(list('uomn')))
    return say(L, [(0, m * R(.98, 1.1)), (L * .4, m), (L, m * R(.8, .95))], [(0, a), (.03, a), (.07, b), (L * .75, b), (L, c)], 1., .55, .08, .03, .16, source=chunk('pipe', L, R(1.5, 1.9)), src_gain=.5) * swell(L, .018, L * .45)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/p2')

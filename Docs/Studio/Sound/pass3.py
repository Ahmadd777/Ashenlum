from lib import *
@sound(-34, 6, .12, .9, 5200)
def Footstep():
    k = R(.9, 1.15); d = R(.05, .08)
    return mix((die(rec('box', .95 * k, .2), .06), .4, 0), (die(rec('hidesoft', 1.5 * k, .25), .045), .5, 0), (rec('guirohit', R(.3, .4), .1, 0, 160, 1800), .22, .002), (die(rec('shake', R(.2, .28), .17, 0, 180, 2200), .06), .55, .001),
               (chunk('sand', .16, R(.25, .4), 250, 3200) * hit(.16, .012, .04), .55, d), (die(rec('tumbatap', .8 * k, .12), .03), .25, d))
@sound(-11, 5, .2, 1.5, 6000)
def HitDealt():
    k = R(.93, 1.07)
    dry = mix((rec('clap', .42 * k, .22), .9, 0), (rec('clap', .6 * k, .2), .5, R(.006, .012)), (rec('boxhard', .62 * k, .35), 1.0, 0), (rec('hide', .85 * k, .6), 1.2, 0), (rec('skin', 1.05 * k, .7), .7, 0), (rec('guiro', R(.34, .44), .2, 0, 150, 3200), .6, R(.012, .02)))
    return mix((drive(dry / 2.2, 2.6), 1., 0), (sub(54 * k, .8, .17), .24, 0), (rec('buzz', R(.4, .5), .32, .3) * swell(.32, .01, .28), .16, .015))
@sound(-19, 4, .08, .9, 5200)
def Attack():
    return mix((air(.26, [(0, 380), (.05, v(1050)), (.26, 230)], .75) * swell(.26, .035, .21), 1, 0), (air(.26, [(0, 170), (.05, 400), (.26, 120)], 1.) * swell(.26, .025, .21), .9, 0), (die(rec('shake', R(.2, .28), .2, 0, 200, 2400), .07), .35, 0), (rec('guiro', R(.3, .4), .06, 0, 200, 1500), .08, 0))
@sound(-21, 10, .07, .7, 5200)
def VoiceSoft():
    L = R(.12, .2); m = R(98, 132); a = str(rng.choice(list('mnbgh'))); b = str(rng.choice(list('oaue'))); c = str(rng.choice(list('uomna')))
    return say(L, [(0, m * R(.98, 1.12)), (L * .4, m), (L, m * R(.78, .96))], [(0, a), (.03, a), (.07, b), (L * .7, b), (L, c)], R(.96, 1.05), .6, .08, .03, .16, bright=1.7, source=chunk('pipe', L, R(1.5, 1.9)), src_gain=.4) * swell(L, .018, L * .5)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/p3')

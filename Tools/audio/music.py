# The score. One tune, the Ember motif, dressed for every region; bosses play it faster and angrier.
# Run: py -3 Tools/audio/music.py [track ...]  (writes wav to Temp/audio/music; encode.ps1 makes the mp3)
# Every region runs at 72 beats a minute, so the Ember drums fit under any of them when health is low.
# A file is its loop plus TAIL seconds of ringing: the game starts the next round under the tail.
import os, sys, zlib
import numpy as np
import kit
from kit import *

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'Temp', 'audio', 'music')
TAIL = 4.0
TRACKS = {}
MINOR, DORIAN, PHRYGIAN, HARMONIC, MAJOR, LYDIAN = (0, 2, 3, 5, 7, 8, 10), (0, 2, 3, 5, 7, 9, 10), (0, 1, 3, 5, 7, 8, 10), (0, 2, 3, 5, 7, 8, 11), (0, 2, 4, 5, 7, 9, 11), (0, 2, 4, 6, 7, 9, 11)

# (step of the scale, beats)
CALL = [(-3, 1.5), (0, .5), (1, 1), (2, 1), (1, 1.5), (-1, .5), (0, 2), (-3, 1.5), (0, .5), (1, 1), (3, 1), (2, 1.5), (1, .5), (-1, 2)]
ANSWER = [(4, 1.5), (3, .5), (2, 1), (1, 1), (2, 1.5), (1, .5), (-1, 2), (0, 1.5), (1, .5), (2, 1), (-1, 1), (0, 4)]
SONG = (0, 6, 3, 2, 0, 2, 5, 0)
WAIT = (0, 0, 5, 5, 3, 3, 4, 4)


class Score:
    def __init__(self, tonic, scale, bpm, bars):
        self.tonic, self.scale, self.beat, self.bars = tonic, scale, 60 / bpm, bars
        self.loop = bars * 4 * self.beat
        self.dry = np.zeros((n(self.loop + TAIL) + SR, 2)); self.wet = np.zeros_like(self.dry)
        self.cache = {}

    def note(self, step, octave=0): return self.tonic + 12 * (octave + step // 7) + self.scale[step % 7]

    def put(self, what, bar, beat, gain, pan=0.0, wet=0.35, human=0.008):
        """what: (instrument, pitch, beats). pan from -1 to 1."""
        if what not in self.cache:
            f, m, b = what
            self.cache[what] = f(m, b * self.beat) if m is not None else f()
        x = self.cache[what]
        i = max(0, n((bar * 4 + beat) * self.beat + rng.uniform(0, human)))
        k = min(len(x), len(self.dry) - i)
        if k <= 0: return
        g = gain * rng.uniform(.9, 1.05)
        s = np.stack([x[:k] * np.sqrt((1 - pan) / 2), x[:k] * np.sqrt((1 + pan) / 2)], 1) * g * 1.41 if x.ndim == 1 else x[:k] * g
        self.dry[i:i + k] += s * (1 - wet * .4); self.wet[i:i + k] += s * wet

    def tune(self, line, inst, bar, gain, octave=1, pan=0., wet=.4, legato=1.0):
        b = 0
        for step, beats in line:
            self.put((inst, self.note(step, octave), beats * legato), bar, b, gain, pan, wet); b += beats

    def chords(self, inst, bars, gain, progression=SONG, octave=0, steps=(0, 4, 9), wet=.5, beats=4):
        for bar in bars:
            root = progression[bar % len(progression)]
            root -= 7 if root > 4 else 0
            for i, s in enumerate(steps): self.put((inst, self.note(root + s, octave), beats), bar, 0, gain, (i - 1) * .35, wet, .02)

    def figure(self, inst, bars, gain, pattern, progression=SONG, octave=1, every=.5, length=1.5, wet=.35, pan=.3):
        """An ostinato: pattern holds steps above the chord's root, None is a rest."""
        for bar in bars:
            root = progression[bar % len(progression)]
            root -= 7 if root > 4 else 0
            for i, s in enumerate(pattern):
                if s is not None: self.put((inst, self.note(root + s, octave), length), bar, i * every, gain * (1.15 if i * every % 2 == 0 else .85), pan * (-1) ** i, wet)

    def beatline(self, inst, bars, gain, hits, pan=0., wet=.3):
        for bar in bars:
            for h in hits:
                b, g = h if isinstance(h, tuple) else (h, 1)
                self.put((inst, None, 0), bar, b, gain * g, pan, wet, .004)

    def finish(self, hall_sec=2.6, dark=4500):
        ir = room(hall_sec, dark)
        w = np.stack([fftconvolve(self.wet[:, i], ir[:, i])[:len(self.dry)] for i in (0, 1)], 1)
        y = self.dry + w
        y = np.stack([band(y[:, i], 32) for i in (0, 1)], 1)[:n(self.loop + TAIL)]
        k = n(1.5); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None] ** 2
        return y


# ── instruments: (midi pitch, seconds) ──
def wide(f):
    def g(m, s): a = f(m, s); b = f(m + .06, s); return np.stack([a, fit(b, len(a))], 1)
    g.__name__ = f.__name__; return g
def drift(m, s, rate=4.8, deep=.004, late=.4):
    x = t(s); return hz(m) * (1 + deep * np.clip((x - late) / .5, 0, 1) * np.sin(2 * np.pi * rate * x + m))
@wide
def pad(m, s): s += 1.4; return band(sum(saw(hz(m + d), s, 14, 1.2) for d in (-.07, .05)), None, 1100, 1) * swell(s, 1.1, 1.6) * .3
@wide
def choir(m, s): s += 1.2; return voice(drift(m, s, 5.1, .006, .2), 'a', .04) * swell(s, .7, 1.3) * .35
@wide
def oohs(m, s): s += 1.4; return voice(drift(m, s, 4.4, .005, .3), 'o', .05) * swell(s, 1.0, 1.5) * .4
@wide
def strings(m, s): s += .5; return band(band(saw(drift(m, s), None, 26, .95) + .06 * noise(s), 140, None, 1), None, 3200, 1) * swell(s, .22, .55) * .35
def cello(m, s): s += .35; y = saw(drift(m, s, 5.2, .006, .25), None, 26, .9) + .08 * noise(s); return (band(y, None, 1700, 1) + .5 * band(y, 350, 700, 1)) * swell(s, .14, .4) * .45
def spicc(m, s): return band(saw(hz(m), .3, 26, .9) + .25 * noise(.3), 120, 3600, 1) * hit(.3, .006, .07) * .8
def piano(m, s):
    s = max(1.6, s + 1.2); f = hz(m); y = np.zeros(n(s))
    for k in range(1, 11):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk < 7000: y += np.sin(2 * np.pi * fk * t(s) + k) * hit(s, .004, (2.2 * (220 / f) ** .5) / (1 + .45 * k)) / k ** 1.5
    y[:n(.03)] += band(noise(.03), 200, 1800, 1) * hit(.03, .001, .008) * .25
    return y * np.minimum(1, (s - t(s)) / .4) * .5
def harp(m, s): return pluck(hz(m), max(1.4, s + .6), .35, .997) * .55
def dulcimer(m, s): return (pluck(hz(m), 1.6, .8, .996) + .6 * pluck(hz(m + .08), 1.6, .8, .996)) * .4
def bell(m, s): return metal(hz(m), 3.2, 1.1, (1, 2.0, 3.01, 4.2, 5.43), .5) * .35
def glass(m, s): return tone(hz(m), 2.4, (1, 0, .12, 0, .05)) * hit(2.4, .015, .7) * .4
def marimba(m, s): return (tone(hz(m), .9) * hit(.9, .002, .2) + .3 * tone(hz(m) * 3.93, .9) * hit(.9, .001, .035)) * .7
def flute(m, s):
    s += .12; f = drift(m, s, 5.3, .007, .25) * (1 - .02 * np.exp(-t(s) / .03))
    return (tone(f, None, (1, .32, .14, .04)) + .35 * sweep(noise(s), f * 1.01, .12) + .05 * band(noise(s), 2000, 6000, 1)) * swell(s, .07, .14) * .5
def ocarina(m, s): s += .15; return (tone(drift(m, s, 4.6, .008, .3), None, (1, .06, .1)) + .03 * band(noise(s), 800, 4000, 1)) * swell(s, .06, .18) * .55
def brass(m, s):
    s += .25; y = saw(drift(m, s, 4.5, .003, .5), None, 22, .75); e = swell(s, .09, .3)
    return drive(band(y, None, 700, 1) * (1 - e) + band(y, None, 2400, 1) * e, 1.6) * e * .4
@wide
def organ(m, s): s += .3; return (tone(hz(m), s, (1, .7, .3, .4, .1, .15, 0, .2)) + .5 * tone(hz(m - 12), s)) * swell(s, .08, .3) * .25
def bass(m, s): s += .1; return (tone(hz(m), s, (1, .45, .2, .08)) + .2 * band(saw(hz(m), s), None, 500, 1)) * swell(s, .02, .15) * .6
@wide
def drone(m, s): s += 2; return band(saw(hz(m), s, 10, 1.1) + saw(hz(m + .1), s, 10, 1.1), None, 380, 1) * swell(s, 1.6, 2) * (1 + .25 * np.sin(2 * np.pi * .3 * t(s))) * .4

def taiko(): return (tone(slide(1.0, [(0, 130), (.06, 62), (1, 52)])) * hit(1.0, .002, .24) + band(noise(1.0), 80, 1200, 1) * hit(1.0, .001, .03)) * 1.1
def tom(): return (tone(slide(.5, [(0, 220), (.05, 120), (.5, 100)])) * hit(.5, .002, .12) + band(noise(.5), 200, 2500, 1) * hit(.5, .001, .02) * .8) * .8
def frame(): return (tone(slide(.4, [(0, 140), (.4, 88)])) * hit(.4, .002, .1) + band(noise(.4), 400, 3000, 1) * hit(.4, .001, .025)) * .6
def shaker(): return band(noise(.12), 5000, 11000, 1) * swell(.12, .03, .08) * .25
def stick(): return (metal(1150, .15, .03, (1, 2.2, 3.4)) + band(noise(.15), 1500, 6000, 1) * hit(.15, .001, .01)) * .3
def snare(): return (band(noise(.3), 900, 7000, 1) * hit(.3, .001, .06) + tone(slide(.3, [(0, 260), (.3, 170)])) * hit(.3, .001, .04)) * .6
def anvil(): return metal(698, 1.3, .3, (1, 1.47, 2.09, 2.56, 3.9), .8) * .35
def chain(): return sum(np.roll(fit(metal(kit.v2(1900), .1, .03, (1, 1.7, 2.6)), n(.5)), n(.07 * i)) for i in range(5)) * .15
def heart(): return mix((tone(slide(.3, [(0, 90), (.3, 42)])) * hit(.3, .004, .07), 1.2, 0), (tone(slide(.3, [(0, 80), (.3, 40)])) * hit(.3, .004, .06), .8, .24))
kit.v2 = lambda x: x * (1 + rng.uniform(-.1, .1))

A8, B8, C8, D8 = range(0, 8), range(8, 16), range(16, 24), range(24, 32)


def track(level):
    def add(f): TRACKS[f.__name__] = (f, level); return f
    return add


# ── regions, all at 72 ──
@track(-25)
def Menu():  # the whole tune, plainly: a piano in an empty hall
    s = Score(50, MINOR, 72, 24)
    s.chords(pad, range(24), .5); s.chords(oohs, [*B8, *C8], .35, octave=1, steps=(0, 4))
    s.figure(piano, A8, .5, (0, 4, 7, 9, 11, 9, 7, 4), length=2)
    s.figure(piano, [*B8, *C8], .3, (0, 4, 7, 4, 9, 4, 7, 4), octave=0, length=2)
    s.tune(CALL + ANSWER, piano, 8, .8, 2); s.tune(CALL + ANSWER, strings, 16, .55, 1); s.tune(CALL + ANSWER, glass, 16, .3, 3, .3, .7)
    return s, 3.4

@track(-27)
def Ashfall():  # cold and nearly empty, the tune only half remembered
    s = Score(45, MINOR, 72, 24)
    for b in range(0, 24, 4): s.put((drone, 33, 16), b, 0, .7, 0, .4)
    s.chords(pad, [*A8], .4, WAIT, 1); s.chords(pad, [*B8, *C8], .4, SONG, 1)
    for b in A8:
        r = WAIT[b]; r -= 7 if r > 4 else 0
        s.put((piano, s.note(r, 1), 3), b, 0, .6, -.2, .6); s.put((piano, s.note(r + 4, 2), 2), b, 1.5 if b % 2 else 2.5, .4, .3, .6)
        if b % 4 == 3: s.put((glass, s.note(r + 8, 3), 2), b, 3, .3, .5, .8)
    s.tune(CALL, piano, 8, .75, 2, wet=.6); s.tune(ANSWER, piano, 12, .7, 2, wet=.6); s.figure(piano, B8, .3, (0, None, 4, None, 9, None, 7, None), octave=1)
    s.tune(CALL + ANSWER, cello, 16, .6, 1, -.15, .5); s.figure(harp, C8, .22, (0, 4, 7, 9, 11, 9, 7, 4), octave=2)
    return s, 3.6

@track(-26)
def Verdant():  # the wood still breathes: harp running, a flute on top
    s = Score(50, DORIAN, 72, 24)
    s.figure(harp, range(24), .5, (0, 4, 7, 9, 11, 9, 7, 4), octave=1); s.figure(harp, [*B8, *C8], .22, (None, 11, None, 14, None, 16, None, 11), octave=2, pan=-.5)
    s.chords(pad, range(24), .32); s.chords(strings, C8, .28, octave=1, steps=(0, 4, 9))
    s.figure(bass, range(24), .35, (0, None, None, None, 4, None, 0, None), octave=-1, length=.9, wet=.1)
    s.tune([(None, 0)][:0] + CALL + ANSWER, flute, 8, .6, 2, .15, .5); s.tune(CALL + ANSWER, ocarina, 16, .5, 2, -.2, .5)
    s.tune([(2, 3), (4, 1), (5, 3), (4, 1), (5, 2), (7, 2), (6, 4), (4, 3), (2, 1), (4, 3), (3, 1), (2, 2), (4, 2), (2, 4)], flute, 16, .32, 2, .4, .5)
    s.beatline(frame, [*B8, *C8], .35, (0, 1.5, (2.5, .6))); s.beatline(shaker, [*B8, *C8], .5, [(i * .5, 1 if i % 2 else .5) for i in range(8)], .4)
    for b in (1, 3, 5, 7): s.tune([(9, .25), (11, .25), (9, .25), (13, .75)], flute, b, .16, 2, .5, .8)
    return s, 2.6

@track(-26)
def Mire():  # wrong notes under water; the lamps answer
    s = Score(40, PHRYGIAN, 72, 24)
    for b in range(0, 24, 4): s.put((drone, 28, 16), b, 0, .8, 0, .4)
    s.figure(marimba, range(24), .5, (0, None, 4, 5, None, 4, 1, None), (0, 0, 1, 0, 0, 0, 5, 1), 1, wet=.5)
    s.chords(oohs, range(24), .5, (0, 0, 1, 0, 0, 0, 5, 1), 1, (0, 4, 8))
    s.tune(CALL + ANSWER, cello, 8, .6, 1, -.2, .5); s.tune(CALL + ANSWER, glass, 16, .55, 3, .2, .8); s.tune(CALL + ANSWER, choir, 16, .35, 1, wet=.6)
    for b in A8: s.put((glass, s.note((11, 8, 12, 9)[b % 4], 2), 2), b, 1 + b % 3, .35, .5 * (-1) ** b, .9)
    s.beatline(frame, [*B8, *C8], .4, (0, (.75, .4), 2, (3.5, .5))); s.beatline(taiko, C8, .35, (0,))
    return s, 3.4

@track(-25)
def Cinder():  # a factory that forgot to stop
    s = Score(48, HARMONIC, 72, 24)
    s.figure(spicc, range(24), .55, (0, 0, 7, 0, 0, 4, 0, 2) * 2, SONG, 0, .25, .3, .25)
    s.figure(bass, range(24), .5, (0, None, None, 0, None, None, 4, None), octave=-1, length=.7, wet=.1)
    s.beatline(taiko, range(24), .55, (0, (1.75, .5), 2.5)); s.beatline(anvil, range(24), .4, (1, 3), .35, .5); s.beatline(chain, range(0, 24, 2), .5, (3.5,), -.5, .5)
    s.beatline(stick, [*B8, *C8], .5, [i * .25 for i in (2, 3, 6, 10, 11, 14)], -.3)
    s.chords(brass, [0, 2, 4, 6], .3, octave=-1, steps=(0, 4), beats=6)
    s.tune(CALL + ANSWER, brass, 8, .5, 0, wet=.4); s.tune(CALL + ANSWER, strings, 16, .5, 1); s.tune(CALL + ANSWER, brass, 16, .35, 0, wet=.4); s.chords(choir, C8, .3, octave=1, steps=(0, 4))
    return s, 2.2

@track(-26)
def Spires():  # high up, thin air: the tune is thrown from one tower to the next
    s = Score(52, DORIAN, 72, 24)
    s.figure(glass, range(24), .3, (0, None, 7, None, 11, None, 9, 14), octave=2, wet=.7, pan=.5)
    s.chords(pad, range(24), .3, octave=1, steps=(0, 4)); s.chords(choir, [*B8, *C8], .25, octave=1, steps=(0, 4))
    s.figure(harp, [*B8, *C8], .4, (0, 4, 9, 11, 14, 11, 9, 4), octave=1, length=1.4)
    s.tune(CALL, flute, 0, .6, 2, -.5, .8); s.tune(ANSWER, ocarina, 4, .55, 2, .5, .8)
    s.tune(CALL + ANSWER, flute, 8, .55, 2, -.3, .7); s.tune(CALL + ANSWER, strings, 16, .5, 2); s.tune(CALL + ANSWER, flute, 16, .35, 3, .4, .8)
    s.beatline(taiko, range(0, 24, 2), .4, (0, (2.5, .5))); s.beatline(frame, C8, .4, (0, 1, 1.5, (3, .6)))
    return s, 4.0

@track(-28)
def Archive():  # a clock, a page, something breathing between the shelves
    s = Score(43, PHRYGIAN, 72, 24)
    for b in range(0, 24, 4): s.put((drone, 31, 16), b, 0, .6, 0, .4)
    s.beatline(stick, range(24), .35, (0, (1, .5), 2, (3, .5)), .6, .5)
    s.figure(piano, range(24), .3, (0, None, None, 5, None, 4, None, None), WAIT * 3, 1, wet=.6)
    s.chords(oohs, [*B8, *C8], .4, WAIT * 3, 0, (0, 4)); s.tune(CALL, glass, 4, .4, 3, .4, .9)
    s.tune(CALL + ANSWER, cello, 8, .6, 1, -.2, .5); s.tune(CALL + ANSWER, piano, 16, .5, 2, .2, .7); s.tune(CALL + ANSWER, choir, 16, .25, 1, 0, .8)
    for b in (3, 7, 11, 15, 19, 23): s.put((bell, s.note(0, 0), 4), b, 2, .3, -.4, .9)
    return s, 4.0

@track(-27)
def Lake():  # the tune and its own reflection, one bar behind
    s = Score(49, LYDIAN, 72, 24)
    s.chords(pad, range(24), .35, octave=0, steps=(0, 4)); s.chords(oohs, [*C8], .3, octave=1, steps=(0, 4, 9))
    s.figure(harp, range(24), .35, (0, 4, 8, 11, None, 11, 8, 4), octave=1, length=1.6, wet=.6)
    s.tune(CALL + ANSWER, piano, 0, .55, 2, -.4, .5); s.tune(CALL + ANSWER, glass, 1, .4, 3, .6, .9)
    s.tune(CALL + ANSWER, strings, 8, .45, 1, -.3); s.tune(CALL + ANSWER, glass, 9, .4, 3, .6, .9)
    s.tune(CALL + ANSWER, choir, 16, .45, 2, -.2, .7); s.tune(CALL, bell, 17, .25, 3, .6, .9); s.tune(CALL + ANSWER, cello, 16, .4, 1)
    return s, 4.2

@track(-28)
def Shop():  # somebody lit a fire and put a kettle on it
    s = Score(53, MAJOR, 72, 24)
    P = (0, 5, 3, 4, 2, 5, 1, 4)
    s.figure(dulcimer, range(24), .4, (0, None, 7, 9, None, 7, 11, None), P, 0, wet=.25); s.figure(bass, range(24), .4, (0, None, None, None, 4, None, None, None), P, -1, length=1.2, wet=.05)
    s.chords(pad, range(24), .22, P, 0, (0, 4, 9, 13))
    T = [(4, 1), (7, 1), (6, .5), (7, .5), (9, 1), (8, 1.5), (7, .5), (5, 2), (5, 1), (7, 1), (9, .5), (10, .5), (9, 1), (8, 4), (9, 1.5), (8, .5), (6, 2), (7, 1.5), (5, .5), (4, 2), (3, 1), (5, 1), (8, 1), (7, 1), (6, 3), (None, 1)]
    T = [(0 if a is None else a, b) for a, b in T]
    s.tune(T[:-1], ocarina, 8, .5, 1, .2); s.tune(T[:-1], piano, 16, .6, 1, -.1); s.beatline(shaker, [*B8, *C8], .35, (1, (1.5, .5), 3, (3.5, .5)), .3)
    return s, 1.4

@track(-26)
def Throne():  # too much light
    s = Score(46, LYDIAN, 72, 24)
    P = (0, 1, 0, 1, 5, 4, 1, 0)
    s.chords(organ, range(24), .3, P, 0, (0, 4, 9)); s.chords(choir, range(24), .4, P, 1, (0, 4, 9)); s.chords(strings, [*B8, *C8], .25, P, 2, (0, 2))
    s.figure(bell, range(24), .22, (0, None, 4, None, 8, None, 11, None), P, 2, wet=.8, pan=.6); s.figure(harp, C8, .3, (0, 4, 7, 9, 11, 14, 11, 9), P, 1)
    s.tune(CALL + ANSWER, choir, 8, .5, 2, wet=.7); s.tune(CALL + ANSWER, strings, 16, .55, 2); s.tune(CALL + ANSWER, bell, 16, .35, 3, .3, .8)
    s.beatline(taiko, range(8, 24, 2), .3, (0,))
    return s, 4.0

@track(-24)
def Ember():  # drums only, no notes: laid under any region when he is close to death
    s = Score(50, MINOR, 72, 8)
    s.beatline(heart, range(8), .7, (0, 2), 0, .1); s.beatline(tom, range(8), .5, ((.75, .6), 1.5, (1.75, .6), (3, .7), 3.5, (3.75, .7)), -.2)
    s.beatline(taiko, range(8), .6, (0, (2.5, .7))); s.beatline(shaker, range(8), .8, [(i * .25, (1, .4, .7, .4)[i % 4]) for i in range(16)], .3); s.beatline(tom, (3, 7), .6, (2, 2.25, 2.5, 2.75, 3.25), .3)
    return s, 1.6

# ── bosses ──
def war(s, riff, lead, second, low, drums, metal_hits=None, chorus=choir):
    s.figure(spicc, [*A8, *B8, *D8], .6, riff * 2, SONG, 0, .25, .3, .2, .25); s.figure(spicc, D8, .4, riff * 2, SONG, 1, .25, .3, .25, -.4)
    s.figure(bass, [*A8, *B8, *D8], .55, (0, 0, None, 0, 0, None, 0, None), SONG, -1, length=.45, wet=.05)
    s.chords(low, [*A8, *D8], .35, SONG, 0, (0, 4)); s.chords(chorus, C8, .55, SONG, 1, (0, 4, 9)); s.chords(chorus, D8, .4, SONG, 1, (0, 4))
    s.tune(CALL + ANSWER, lead, 8, .65, 1); s.tune(CALL + ANSWER, second, 16, .6, 1, wet=.5); s.tune(CALL + ANSWER, lead, 24, .65, 1); s.tune(CALL + ANSWER, strings, 24, .5, 2)
    s.beatline(taiko, [*A8, *B8, *D8], .75, drums); s.beatline(taiko, C8, .6, (0, (2, .5))); s.beatline(snare, [*B8, *D8], .4, (1, 3, (3.75, .5)), .1)
    s.beatline(shaker, [*B8, *D8], .7, [(i * .5, .6 + .4 * (i % 2)) for i in range(8)], .4)
    s.beatline(tom, (7, 15, 23, 31), .8, [2 + i * .25 for i in range(8)], -.2)
    if metal_hits: s.beatline(anvil, [*A8, *B8, *D8], .4, metal_hits, .3, .4)

@track(-23)
def BossBird():
    s = Score(50, MINOR, 144, 32); war(s, (0, 7, 4, 7, 0, 7, 5, 4), strings, flute, brass, (0, 1.5, (2.5, .7), 3)); return s, 2.0
@track(-23)
def BossMother():
    s = Score(40, PHRYGIAN, 120, 32); war(s, (0, 0, 1, 0, 4, 0, 1, None), choir, cello, oohs, (0, (.75, .6), 1.5, 2, (3.5, .8)), None, oohs)
    s.figure(marimba, range(32), .5, (0, 4, None, 5, 4, None, 1, None), SONG, 1, wet=.4); return s, 2.6
@track(-23)
def BossWarden():
    s = Score(48, HARMONIC, 108, 32); war(s, (0, 0, 7, 0, 0, 6, 0, 4), brass, strings, brass, (0, (.5, .6), 1, 2, (2.75, .7), 3), (1, 3, (3.5, .6))); return s, 1.8
@track(-23)
def BossKing():
    s = Score(45, HARMONIC, 132, 32); war(s, (0, 4, 7, 9, 7, 4, 7, 4), brass, choir, organ, (0, 1, (1.5, .7), 2, 3, (3.5, .7)))
    s.chords(organ, range(32), .25, SONG, 0, (0, 4, 9)); s.figure(bell, [*C8, *D8], .25, (0, None, None, None, 4, None, None, None), SONG, 2, wet=.8); return s, 3.4


@track(-23)
def BossMatriarch():
    s = Score(50, DORIAN, 144, 32); war(s, (0, 7, 11, 7, 0, 9, 7, 4), flute, strings, brass, (0, (.5, .5), 1.5, 2, 3, (3.5, .6)))
    s.figure(glass, [*C8, *D8], .3, (0, 7, 4, 11, 7, 14, 11, 7), SONG, 2, wet=.6, pan=.5); return s, 2.8
@track(-23)
def BossLibrarian():
    s = Score(43, PHRYGIAN, 120, 32); war(s, (0, None, 1, 0, 5, None, 4, 1), cello, organ, oohs, (0, 1.5, (2, .6), 3), None, oohs)
    s.beatline(stick, range(32), .5, (0, 1, 2, 3), .6, .4); s.figure(piano, [*B8, *D8], .4, (0, 1, 0, 4, 0, 5, 4, 1), SONG, 2, wet=.4); return s, 3.2
@track(-23)
def BossMirror():  # his own tune, played back at him a beat late
    s = Score(50, HARMONIC, 132, 32); war(s, (0, 4, 0, 7, 0, 4, 7, 9), piano, strings, choir, (0, (.75, .6), 1.5, 2.5, 3))
    s.tune(CALL + ANSWER, glass, 9, .5, 3, .6, .7); s.tune(CALL + ANSWER, glass, 25, .5, 3, .6, .7); return s, 3.0


# ── the air of each place: no notes, only what is out there ──
def bed(sec, *layers):
    y = np.zeros((n(sec + TAIL), 2))
    for x, g, at, pan in layers:
        i = n(at) if at else 0; k = min(len(x), len(y) - i)
        if k > 0: y[i:i + k] += np.stack([x[:k] * np.sqrt((1 - pan) / 2), x[:k] * np.sqrt((1 + pan) / 2)], 1) * g
    return y
def wind(sec, lo, hi, octv, seed):
    s = sec + TAIL; r = np.random.default_rng(seed); k = int(s / 2.5) + 2
    f = np.exp(np.interp(t(s), np.linspace(0, s, k), r.uniform(np.log(lo), np.log(hi), k))); g = np.interp(t(s), np.linspace(0, s, k), r.uniform(.35, 1, k))
    return sweep(r.standard_normal(n(s)), f, octv) * g
def air_loop(y, wet=.3, size=2.4):
    """Fades in and out over the tail, so one round melts into the next."""
    y = hall(y, size, wet)[:len(y)]; k = n(TAIL); ramp = np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    y[:k] *= ramp; y[-k:] *= ramp[::-1]; return y
def bird(points, sec): f = slide(sec, points); return tone(f, None, (1, .15)) * swell(sec, .02, .05)
def scatter(make, count, sec, gain, seed):
    r = np.random.default_rng(seed)
    return [(make(r), gain * r.uniform(.4, 1), r.uniform(1, sec), r.uniform(-.9, .9)) for _ in range(count)]
def crackle(r): return band(r.standard_normal(n(.03)), 1500, 9000, 1) * hit(.03, .0005, .003)

@track(-38)
def AirAshfall(): return air_loop(bed(28, (wind(28, 180, 520, .5, 1), .8, 0, -.4), (wind(28, 300, 900, .35, 2), .5, 0, .5), (wind(28, 60, 120, .8, 3), .8, 0, 0))), None
@track(-38)
def AirVerdant():
    call = lambda r: (lambda a: mix(*[(bird([(0, a), (.05, a * 1.25), (.12, a * .95)], .13), .5, i * .17) for i in range(r.integers(2, 5))]))(r.uniform(1700, 3400))
    return air_loop(bed(28, (wind(28, 400, 1400, .9, 4), .35, 0, -.3), (wind(28, 1500, 4000, .7, 5), .16, 0, .4), *scatter(call, 16, 27, .22, 6)), .5), None
@track(-37)
def AirMire():
    drip = lambda r: (lambda a: tone(slide(.12, [(0, a), (.12, a * 1.9)])) * hit(.12, .002, .025))(r.uniform(450, 1100))
    frog = lambda r: mix(*[(rough(voice(np.full(n(.13), r.uniform(85, 130)), 'o', .3), 45, .9) * swell(.13, .02, .08), .7, i * .2) for i in range(r.integers(1, 4))])
    return air_loop(bed(28, (wind(28, 90, 240, .7, 7), .9, 0, 0), (wind(28, 500, 900, .4, 8), .15, 0, .5), *scatter(drip, 26, 27, .5, 9), *scatter(frog, 7, 27, .3, 10)), .6, 3.0), None
@track(-36)
def AirCinder():
    clank = lambda r: metal(r.uniform(180, 420), 1.2, .3, (1, 1.6, 2.4, 3.3, 4.7), .7)
    s = 28 + TAIL; hum = band(saw(49, s, 8, 1) + saw(49.4, s, 8, 1), None, 220, 1) * .25
    return air_loop(bed(28, (wind(28, 70, 160, 1, 11), 1, 0, 0), (hum, .8, 0, 0), (wind(28, 2500, 5000, .5, 12), .12, 0, -.6), *scatter(clank, 9, 27, .16, 13), *scatter(crackle, 60, 27, .5, 14)), .6, 3.0), None
@track(-38)
def AirShop(): return air_loop(bed(28, (wind(28, 120, 300, .8, 15), .6, 0, 0), *scatter(crackle, 170, 27, .9, 16)), .12, .6), None
@track(-38)
def AirThrone():
    s = 28 + TAIL; hum = sum(tone(hz(m) * (1 + .002 * np.sin(2 * np.pi * .1 * t(s) + m)), None, (1, .2)) for m in (58, 65, 70, 77)) * .12
    return air_loop(bed(28, (wind(28, 250, 700, .5, 17), .5, 0, -.4), (hum, .5, 0, 0), (wind(28, 900, 2600, .3, 18), .2, 0, .5)), .5, 3.4), None

@track(-35)
def AirSpires():
    flap = lambda r: mix(*[(band(r.standard_normal(n(.07)), 200, 1800, 1) * swell(.07, .01, .04), .6, i * r.uniform(.07, .12)) for i in range(r.integers(4, 9))])
    return air_loop(bed(28, (wind(28, 200, 900, .5, 21), 1, 0, -.5), (wind(28, 700, 2200, .3, 22), .55, 0, .6), (wind(28, 60, 140, .9, 23), 1, 0, 0), *scatter(flap, 5, 27, .2, 24)), .4, 3.0), None
@track(-38)
def AirArchive():
    page = lambda r: band(r.standard_normal(n(.35)), 1800, 6500, 1) * swell(.35, .12, .2)
    creak = lambda r: rough(saw(np.linspace(r.uniform(90, 150), r.uniform(70, 120), n(.8)), .8, 6, 1), 23, .9) * swell(.8, .2, .4)
    return air_loop(bed(28, (wind(28, 50, 130, .8, 25), 1, 0, 0), (wind(28, 1500, 2500, .4, 26), .06, 0, .5), *scatter(page, 7, 27, .14, 27), *scatter(creak, 4, 27, .12, 28)), .6, 3.6), None
@track(-37)
def AirLake():
    drop = lambda r: (lambda a: tone(slide(.3, [(0, a), (.3, a * 1.25)])) * hit(.3, .002, .07))(r.uniform(900, 2300))
    return air_loop(bed(28, (wind(28, 120, 400, .8, 29), .5, 0, -.3), (wind(28, 350, 800, .5, 30), .3, 0, .5), *scatter(drop, 18, 27, .3, 31)), .7, 4.0), None


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[1:] or TRACKS:
        f, level = TRACKS[name]
        kit.rng = np.random.default_rng(zlib.crc32(name.encode())); rng = kit.rng
        s, size = f()
        y = s.finish(size) if size else s
        l, p = save(os.path.join(OUT, name + '.wav'), y, level)
        print(f'{name:11} file {len(y) / SR:6.2f}s  loop {len(y) / SR - TAIL:6.2f}s  loud {l:6.1f}  peak {p:.2f}', flush=True)

# The score. One tune, the Ember motif. Between fights there is almost nothing: a low note held, a voice far off, the
# tune once and slowly. That is why a boss is loud: nobody has heard music for ten minutes. (Learned from Dark Souls, 2026-12-24.)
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

    def finish(self, hall_sec=2.6, dark=2300):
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
@wide
def basso(m, s): s += 1.2; y = saw(drift(m, s, 3.6, .003, .8), None, 30, .95) + .10 * noise(s); return band(band(y, 38, None, 1), None, 620, 1) * swell(s, .8, 1.1) * (.8 + .2 * lazy(s, 3, 0, 1)) * .5
def monks(m, s): return men((m,), s + 1.8, 1.3, 1.9, 'o', .1, .10) * .55
def dirge(m, s): return men((m, m - 12), s + 1.2, .5, 1.3, 'a', .1, .08) * .6
@wide
def shiver(m, s): s += 1.5; return band(saw(drift(m, s, 6.3, .006, 0), None, 12, 1.1) * (.6 + .4 * np.sin(2 * np.pi * 9.7 * t(s))), 300, 1500, 1) * swell(s, 1.6, 1.6) * .16
def horn(m, s):
    s += .5; e = swell(s, .28, .6); y = saw(drift(m, s, 4.2, .004, .5), None, 18, .9); return drive(band(y, None, 300, 1) * (1 - e) + band(y, None, 850, 1) * e, 1.8) * e * .5
def gong(m, s): return iron(hz(m), 7, 2.4, .5) * .4
def boom(): return sub(36, 2.2, .55, 2.2, 2.2) * .9 + fit(thud(50, 420, .5, .09), n(2.2)) * .7
def plate(): return fit(iron(110, 2., .4, .7), n(2.)) * .35 + fit(thud(200, 2000, .08, .015), n(2.)) * .4
def groan(): r = kit.rng; return creak(1.8, [(0, r.uniform(8, 14)), (.9, r.uniform(20, 34)), (1.8, 9)], (90, 190, 380), .2) * swell(1.8, .4, .8) * .8
def slow(line): return [(a, b * 2) for a, b in line]
kit.v2 = lambda x: x * (1 + rng.uniform(-.1, .1))

A8, B8, C8, D8 = range(0, 8), range(8, 16), range(16, 24), range(24, 32)


def track(level):
    def add(f): TRACKS[f.__name__] = (f, level); return f
    return add


# ── regions, all at 72 ──
def night(tonic, scale, first, second, roots=(0, 0, 5, 0, 1, 0), voices=(0, 4), cold=0., extra=None):
    """A held low note that moves every four bars, two or three voices over it, the tune once at half speed, and room."""
    s = Score(tonic, scale, 72, 24)
    for i, q in enumerate(roots):
        q -= 7 if q > 4 else 0; s.put((basso, s.note(q, -1), 16), i * 4, 0, .75, 0, .4); s.put((drone, s.note(q, -1), 16), i * 4, 0, .30, 0, .4)
        if i in (1, 3, 4, 5): [s.put((monks, s.note(q + k, 0), 12), i * 4, 2, .42, (-1) ** j * .4, .7) for j, k in enumerate(voices)]
        if cold and i % 2: s.put((shiver, s.note(q + 7, 2), 10), i * 4 + 1, 0, cold, .5, .8); s.put((shiver, s.note(q + 8, 2), 8), i * 4 + 1, 2, cold * .8, -.5, .8)
    s.tune(slow(CALL), first, 6, .55, 0, -.2, .6); s.tune(slow(ANSWER)[:9], second, 15, .5, 0, .25, .7)
    for b, q in ((0, 0), (14, 0)): s.put((boom, None, 0), b, 0, .5, 0, .6); s.put((gong, s.note(q, -1), 4), b, 0, .5, -.2, .8)
    if extra: extra(s)
    return s

@track(-29)
def Menu():
    s = night(38, MINOR, cello, dirge, (0, 0, 5, 3, 0, 0), (0, 4, 9)); s.tune(slow(CALL), monks, 6, .35, 0, .3, .8); return s, 4.6
@track(-33)
def Ashfall(): return night(33 + 12, MINOR, cello, cello, (0, 0, 5, 0, 3, 0), (0, 4)), 4.6
@track(-32)
def Verdant(): return night(38, PHRYGIAN, cello, monks, (0, 0, 1, 0, 5, 0), (0, 4), .25, lambda s: [s.put((groan, None, 0), b, 1, .5, p, .7) for b, p in ((3, -.6), (11, .5), (20, -.2))]), 4.0
@track(-32)
def Mire(): return night(40, PHRYGIAN, dirge, cello, (0, 1, 0, 0, 1, 0), (0, 1, 4), .3), 5.0
@track(-31)
def Cinder(): return night(36, HARMONIC, horn, cello, (0, 0, 5, 5, 1, 0), (0, 4), 0, lambda s: (s.beatline(plate, range(1, 24, 4), .5, (2, (3.5, .4)), .3, .6), s.beatline(boom, range(3, 24, 4), .4, (0,)))), 3.6
@track(-32)
def Spires(): return night(40, MINOR, monks, cello, (0, 5, 0, 3, 0, 0), (0, 4, 9), .35), 5.4
@track(-33)
def Archive(): return night(43, PHRYGIAN, cello, dirge, (0, 0, 1, 0, 0, 1), (0, 1), .3, lambda s: ([s.put((groan, None, 0), b, 2, .5, p, .8) for b, p in ((5, .6), (13, -.5), (21, .2))], [s.put((piano, s.note(0, -1), 6), b, 0, .4, -.3, .9) for b in (2, 10, 18)])), 5.0
@track(-33)
def Lake(): return night(37 + 12, MINOR, monks, monks, (0, 0, 3, 0, 5, 0), (0, 4, 8), .4), 6.0
@track(-31)
def Shop(): # the one warm room, and even here somebody hums it in a low voice
    s = Score(41, MINOR, 72, 24)
    for i, q in enumerate((0, 3, 5, 0, 3, 4)): q -= 7 if q > 4 else 0; s.put((basso, s.note(q, -1), 16), i * 4, 0, .5, 0, .2); [s.put((piano, s.note(q + k, 1), 6), i * 4 + j, 0, .35, .2, .4) for j, k in enumerate((0, 4, 7))]
    s.tune(slow(CALL), oohs, 6, .5, 0, .2, .3); s.tune(slow(ANSWER)[:9], cello, 15, .5, 0, -.2, .3); return s, 2.0
@track(-30)
def Throne(): return night(34, HARMONIC, dirge, horn, (0, 0, 5, 1, 4, 0), (0, 4, 7, 9), .3, lambda s: s.chords(organ, [*range(8, 12), *range(16, 24)], .22, (0,) * 8, 0, (0, 4))), 5.6

@track(-23)
def Ember():  # drums only, no notes: laid under any region when he is close to death
    s = Score(50, MINOR, 72, 8)
    s.beatline(heart, range(8), 1.0, (0, 2), 0, .2); s.beatline(boom, range(8), .45, (0, (2.5, .6)), 0, .4); s.beatline(tom, range(8), .35, ((1.5, .6), (3.5, .8), (3.75, .5)), -.2, .4); return s, 2.6

# ── bosses ──
def war(s, riff, lead, second, low, drums, metal_hits=None, chorus=choir):
    s.figure(spicc, [*A8, *B8, *D8], .6, riff * 2, SONG, 0, .25, .3, .2, .25); s.figure(spicc, D8, .4, riff * 2, SONG, 1, .25, .3, .25, -.4)
    s.figure(bass, [*A8, *B8, *D8], .55, (0, 0, None, 0, 0, None, 0, None), SONG, -1, length=.45, wet=.05)
    s.chords(low, [*A8, *D8], .35, SONG, 0, (0, 4)); s.chords(chorus, C8, .55, SONG, 1, (0, 4, 9)); s.chords(chorus, D8, .4, SONG, 1, (0, 4))
    s.tune(CALL + ANSWER, lead, 8, .65, 1); s.tune(CALL + ANSWER, second, 16, .6, 1, wet=.5); s.tune(CALL + ANSWER, lead, 24, .65, 1); s.tune(CALL + ANSWER, strings, 24, .5, 2)
    s.beatline(taiko, [*A8, *B8, *D8], .75, drums); s.beatline(taiko, C8, .6, (0, (2, .5))); s.beatline(plate, [*B8, *D8], .35, (1, 3), .1); s.beatline(boom, range(32), .7, (0,), 0, .4)
    s.chords(dirge, [*B8, *D8], .45, SONG, 0, (0, 4)); s.chords(monks, A8, .4, SONG, 0, (0, 4, 7)); s.chords(basso, range(32), .5, SONG, -1, (0,)); s.put((gong, s.note(0, -1), 4), 0, 0, .7, 0, .7); s.put((gong, s.note(0, -1), 4), 16, 0, .7, 0, .7)
    s.beatline(tom, (7, 15, 23, 31), .8, [2 + i * .25 for i in range(8)], -.2)
    if metal_hits: s.beatline(anvil, [*A8, *B8, *D8], .4, metal_hits, .3, .4)

@track(-23)
def BossBird():
    s = Score(45, MINOR, 144, 32); war(s, (0, 7, 4, 7, 0, 7, 5, 4), strings, dirge, horn, (0, 1.5, (2.5, .7), 3)); return s, 3.2
@track(-23)
def BossMother():
    s = Score(40, PHRYGIAN, 120, 32); war(s, (0, 0, 1, 0, 4, 0, 1, None), dirge, cello, monks, (0, (.75, .6), 1.5, 2, (3.5, .8)), None, dirge)
    s.figure(cello, range(32), .35, (0, None, None, 1, None, None, 0, None), SONG, -1, wet=.4); return s, 3.6
@track(-23)
def BossWarden():
    s = Score(43, HARMONIC, 108, 32); war(s, (0, 0, 7, 0, 0, 6, 0, 4), horn, strings, horn, (0, (.5, .6), 1, 2, (2.75, .7), 3), (1, 3, (3.5, .6))); return s, 2.8
@track(-23)
def BossKing():
    s = Score(41, HARMONIC, 132, 32); war(s, (0, 4, 7, 9, 7, 4, 7, 4), horn, dirge, organ, (0, 1, (1.5, .7), 2, 3, (3.5, .7)))
    s.chords(organ, range(32), .25, SONG, 0, (0, 4, 9)); s.figure(bell, [*C8, *D8], .25, (0, None, None, None, 4, None, None, None), SONG, 1, wet=.8); return s, 4.2


@track(-23)
def BossMatriarch():
    s = Score(45, MINOR, 144, 32); war(s, (0, 7, 11, 7, 0, 9, 7, 4), strings, dirge, horn, (0, (.5, .5), 1.5, 2, 3, (3.5, .6)))
    s.figure(spicc, [*C8, *D8], .3, (0, 7, 4, 11, 7, 14, 11, 7), SONG, 1, wet=.6, pan=.5); return s, 3.4
@track(-23)
def BossLibrarian():
    s = Score(43, PHRYGIAN, 120, 32); war(s, (0, None, 1, 0, 5, None, 4, 1), cello, organ, monks, (0, 1.5, (2, .6), 3), None, dirge)
    s.figure(piano, [*B8, *D8], .5, (0, None, 1, None, 0, None, 4, None), SONG, -1, wet=.5); return s, 4.0
@track(-23)
def BossMirror():  # his own tune, played back at him a beat late
    s = Score(45, HARMONIC, 132, 32); war(s, (0, 4, 0, 7, 0, 4, 7, 9), cello, strings, dirge, (0, (.75, .6), 1.5, 2.5, 3))
    s.tune(CALL + ANSWER, choir, 9, .4, 1, .6, .8); s.tune(CALL + ANSWER, choir, 25, .4, 1, .6, .8); return s, 4.0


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

# Something is out there, and it is far away: one of these every ten or twenty seconds, never closer.
def far_fall(r): return fit(sub(r.uniform(38, 52), 1.6, .3), n(3)) + fit(grains(1.2, 14, 60, 500, .03, .4), n(3)) * .6
def far_groan(r): a = r.uniform(7, 13); return creak(2.6, [(0, a), (1.2, a * 2.4), (2.6, a)], (r.uniform(80, 120), r.uniform(170, 240), 400), .1) * swell(2.6, .7, 1.2)
def far_throat(r): a = r.uniform(42, 60); return throat([(0, a), (.7, a * 1.5), (2.2, a * .8)], 2.2, 'uo', .8, .6, 1.9) * swell(2.2, .7, 1.2) * .5
def far_drop(r): a = r.uniform(180, 420); return tone(slide(.3, [(0, a), (.3, a * 1.5)])) * hit(.3, .003, .05)
LONG = 56
def place(low, lo, hi, *things, wet=.9, size=4.5, seed=1, more=()):
    """The room itself: a hum between 100 and 250 Hz that wanders, a little wind over it, and the far things."""
    parts = [(wind(LONG, 95, 240, .7, seed), 1., 0, 0), (wind(LONG, 38, 80, .8, seed + 1), low, 0, 0), (wind(LONG, lo, hi, .5, seed + 2), .22, 0, -.5), (wind(LONG, lo * 1.3, hi * 1.2, .4, seed + 3), .16, 0, .5), *more]
    for i, (make, count, gain) in enumerate(things): parts += scatter(make, count, LONG - 3, gain, seed + 10 + i)
    y = bed(LONG, *parts); y = np.stack([band(y[:, c], None, 1700, 1) for c in (0, 1)], 1); return air_loop(y, wet, size), None

@track(-36)
def AirAshfall(): return place(.9, 260, 620, (far_groan, 3, .8), (far_fall, 2, .6), seed=101)
@track(-37)
def AirVerdant(): return place(.6, 300, 800, (far_groan, 6, .8), (far_throat, 2, .5), (far_fall, 1, .5), seed=121)
@track(-36)
def AirMire(): return place(.8, 160, 380, (far_drop, 16, .5), (far_throat, 3, .55), seed=141)
@track(-35)
def AirCinder(): return place(1.2, 200, 500, (far_fall, 4, .8), (lambda r: iron(r.uniform(60, 130), 3., .8, .6), 5, .35), seed=161, more=((fire(LONG + TAIL, .8, 90), .5, 0, .2),))
@track(-37)
def AirShop(): return place(.3, 200, 400, wet=.3, size=1.2, seed=181, more=((fire(LONG + TAIL, 1., 260), 1.1, 0, .1),))
@track(-36)
def AirThrone(): return place(.9, 220, 520, (far_throat, 2, .6), (far_fall, 2, .6), seed=201, more=((men((34, 41), LONG + TAIL, 6, 6, 'u', .08, .1).mean(1), .5, 0, 0),))
@track(-35)
def AirSpires(): return place(1., 380, 1100, (far_groan, 3, .5), (far_throat, 1, .4), seed=221, size=5.5)
@track(-37)
def AirArchive(): return place(1., 180, 340, (far_groan, 5, .9), (far_fall, 1, .5), (lambda r: breath(2.4, 1., 1.3, 'uh', 1.4, .5), 2, .35), seed=241)
@track(-37)
def AirLake(): return place(.7, 200, 460, (far_drop, 10, .5), (far_groan, 2, .6), seed=261, size=6.)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[1:] or TRACKS:
        f, level = TRACKS[name]
        kit.rng = np.random.default_rng(zlib.crc32(name.encode())); rng = kit.rng
        s, size = f()
        y = s.finish(size) if size else s
        l, p = save(os.path.join(OUT, name + '.wav'), y, level)
        print(f'{name:11} file {len(y) / SR:6.2f}s  loop {len(y) / SR - TAIL:6.2f}s  loud {l:6.1f}  peak {p:.2f}', flush=True)

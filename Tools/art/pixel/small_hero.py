# The small hero in movement, dot by dot. Every picture is a table of letters (the letters are in small.py, PAL['Hero']); flame, skull, light in the chest and
# the arc of the blade are stamps laid on it, so they never change their size from one picture to the next.
#   py -3 small_hero.py              -> Temp/small_hero/: Hero and HeroHot (.png, .json), all.png, film.gif, and the feet are checked
#   py -3 small_hero.py run          -> Temp/small_hero/look_run.png, that move at 5x with a ruler and at 1x, to correct a letter
# A picture starts with a line:  # move number time | at x y (upper left corner) | flame kind number | skull kind x y | core size x y | arc kind cx cy R from to thick lowest
# After a line with + comes what lies over the skull (an arm, the blade). x goes right, y goes down, 0 0 is the foot point: between his feet, the lowest dot of a standing foot.
# HeroHot, near death: the same pictures, only the flame is taken from HOT and the light in the chest is one size bigger.
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import small
from small import grid, rgba, smear, SKULL
OUT = os.path.join(small.ROOT, 'Temp', 'small_hero'); W, H, OX, OY = 150, 120, 70, 84
STRIDE = 88        # so many dots of ground are one round of the run (8 pictures, two steps): 11 dots a picture. A standing foot goes back 11 dots a picture, so it stays where it is.
UP = 19            # the middle of his body lies so many dots above the feet (unity.py does the same)

# the skull turned: L level, U up, D down, O the beak open, B thrown back. Behind the letter: where the flame is rooted, from the upper left corner
SK = dict(L=(SKULL, 0, 1), U=(grid('''
........wwww..
.....wwwwwwww.
...wwwwwwwbsss
.Wwwwwwwbkk...
Wwwkkkwbkk....
Wwwkkykbs.....
bwwwkkbbs.....
.bwbbbss......
..bbsss.......
'''), 0, 4), D=(grid('''
..www......
.Wwwwww....
bwwwwwww...
bwwkkkwww..
sbkkykwww..
sbbkkkwwww.
.sbbsbwwww.
..ssbbkwwww
...ssskkbww
.....ssk.ww
.........bw
.........sw
'''), 1, 2), O=(grid('''
.......wwwww..
...wwwwwwwwwww
.Wwwwwwwwwbs.w
bwwkkkwwbk...s
bwwkkykbk.....
sbwwkkbks.....
.sbbbbbbss....
..sssbkbbbb...
......sssss...
'''), 0, 4), B=(grid('''
.......wwwww
......wwwsss
.....wwww...
....wwwwk...
...wwwwbk...
..wwkkwks...
.wwkkkkbs...
wwwkykbbs...
wwwwkkbs....
Wwwwwbss....
.Wwbbs......
..bss.......
'''), 1, 9))
CORE = [(grid(t), x, y) for t, x, y in (('''
oy
yW
.o''', 0, 0), ('''
.oo.
oyyo
oyWy
.oyo
..o.''', -1, -1), ('''
..oo..
.oyyo.
oyWWyo
oyWWyo
.oyyo.
..oo..''', -2, -2))]
FLAME = '''
# up 0 -4 -6
....r...
...ro...
..oo..r.
..roo.oo
..ooyooo
.rooyyoo
..oyy...
..royy..
...o....
# up 1 -4 -6
...r....
........
..ro..r.
..oo.ro.
..ooooo.
.rooyyoo
.ooyyo..
..oyyy..
...o....
# up 2 -4 -6
......r.
..r..ro.
..o..oo.
.roo.oo.
.ooyooo.
..ooyyor
..oyyy..
..royy..
...o....
# up 3 -4 -6
.....r..
........
.....ro.
.r..oor.
.ro.ooo.
..ooyyo.
.royyy..
..oyyy..
...o....
# up 4 -4 -6
..r.....
....r...
...ro...
..roo...
..ooo.r.
.rooyoo.
..oyyyo.
..royy..
...o....
# up 5 -4 -6
...r....
...oo...
..roo...
..ooo...
.rooo.or
..ooyoo.
.royyyo.
..oyyy..
...o....
# back 0 -11 -4
.r.....ooo
......oooyo
oooooooooyyo
.rooooyyyyyyo
..roooyyyyyyo
....ooyyyyyoo
rooooooooo
...r
# back 1 -12 -5
r
......ooooo
.....roooyyo
...roooyyyyyo
oooooyyyyyyyyo
.roooooooyyyyo
....rroyyyyyoo
.....rrrooo
# back 2 -13 -6
r
....r
.....ooooooo
.....roooyyyo
....ooyyyyyyyo
..rooooooyyyyyo
.......rooyyyyo
.......ooyyyyoo
.........ooo
# back 3 -14 -6
r
.........roo
......rooyyoo
......rooooyyo
.....oooyoooyyo
.......ooyyyyyyo
........ooyyyyyo
......roooyyyyoo
......roooooo
.........ro
# lean 0 -7 -8
..rr
..or
..oo
..ooo.o
rroyoooo
oroyyooy
oyooyyyyo
.ooyyyyyo
..ooyyyyo
....ooooo
# lean 1 -6 -10
..r
.
o
or
oor..r
oyoooo
ooyooyo
rooyyyy
.ooyyyyo
.ryyyyyo
..oyyyyo
...ooooo
# lean 2 -5 -11
.r
.
.
..o
o.or
oooor
rooyoo
.oyoyo
.ooyyy
.ooyyyo
.ooyyyo
.oyyyyo
..ooooo
# lean 3 -6 -12
..r
.
.
.
.
..r.o
..oooo
..oooyo
o.oyoyo
o.oyyyy
ooooyyyo
royoyyyo
.ooyyyyo
..oooooo
# tail 0 -11 -1
......royyooo
......ooyyyyo
......ooyyyyo
.....ooyyyyy
.....ooyyyy
....royyyoo
r..royooyo
...oooooo
..orr..o
......or
......r
# tail 1 -13 -1
.......ooyyyooo
.......oyyyyyyo
......oyoyyyyyo
.....oooyyyyyy
....oooyoooyyo
......ooorooo
......oo..r
r.....o
# tall 0 -5 -13
.....r.r
.....o
....oo
r..roo
or.ooo
ooroyo
ryooyo
.oooyoo
.oyoyyooo
.oyyyyoyo
..oyyyoyo
..oyyyyy
...yyyyo
....oyo
....ooo
# tall 1 -3 -15
......r
..o
.ro
.oo
.oo
roor
rooo
royoo.o
ooyooro
oooyooo
ooyyoyr
oyyyoyr
oyyyyy
oyyyyy
.yyyyo
..oyo
..ooo
# tall 2 -3 -16
.......r
.
.
.
..r
..oo..o
..rorrr
..rooo
..rooo
..oooyr
..oyyyo
.ooyyyo
oooyyyo
oyyyoyo
oyyyyy
.yyyyo
..oyo
..ooo
# tall 3 -4 -17
........r
.
.
.
.
.
....r
....ro
.r..oorr
.o.roooo
oo.ooooo
ooooyooo
ooooyooo
oyoyyoyo
ooyyyoyo
.oyyyyy
..yyyyo
...oyo
...ooo
# fwd 0 -1 -8
..r
.oo.rro
.ooooo.r
oyooor
oyoyo
yyyyo
yyyyoo
oyyyyr
oyyyo
ooo
# fwd 1 -1 -7
.....r...r
....ro
...rooro
ooooyoo
yooyoyo
yyyyyyo
oyyyyo
oyyyo
ooo
# past 0 -5 -12
.........r
......rrrr
...rooooor
.roooyor
.oooyor
ryoyyo
oyoyyo..r
oyoyyoooo
oyoyyoyo
.oyyyyyo
.oyoyyy
..yyyyo
...yyyo
....ooo
# past 1 -4 -13
......ror.r
....roor
...roor
...ooor
..royo
..ooyooooo
..ooyooo
.ooyyyo
.ooyyyo
.ooyyyo
oyoyyy
oyoyyy
.yyyyo
.oyyyo
...ooo
# past 2 -4 -13
............r
.
.
.......ror
......oor
....rooo
...oooyo
.rooyoor
oooyyyo
oooyyyo
oyyyyy
oyoyyy
oyyyyo
..yyyo
...ooo
# dart 0 -18 -5
r
...........rooo
............royoo
..........oooooyyy
roooorrooooooyyyyyoo
..roooooooyyyyyyyyyo
....roooyyyooooyyyoo
......rooooyyyyyoo
........oyooooo
....rroooo
......r
# dart 1 -21 -7
r
.
......o
........oooooooooo
.........roooooyyyyo
.......roooyyyyyooyyy
.....rooooooooyyyyyyyoo
.....rr.....roooyyyyyyo
..............oooooyyoo
.............oooyyyyo
................ooo
# small 0 -3 -6
...r...
..ro...
..oo.r.
.roooo.
..oyyo.
..oyyo.
...oo..
# small 1 -4 -4
..r....
.roo...
.oooor.
.royyo.
..oyyo.
...oo..
# small 2 -3 -3
.r...
.ro..
rooo.
.oyyo
..oo.
'''
HOT = '''
# up 0 -7 -22
.......r
.
.
.
.
.o
.......rro
......roo
......ooo
.....rooo
.o..rooor
.o..ooyor
ro.rooyoo
oorooyyoor
oyoooyyooo
oyoooyyyoooro
royooyyyyoooyr
.oyyoyyyyoooyo
.ooyyyyWyyoyyo
.ooyyyyWyyyyyo
.ooyWyyWWyyWyo
..oyWyyWWyyWyo
..oyyWyWWyWWyo
...oyWyWWWyyo
...oyWyyWyyoo
....oyoyyyo
.......ooo
# up 1 -7 -24
......r
.
.
.
.
r
.......o
......or..o
.....ror
....roor
....ooor
...rooor
...royoo
...ooyoor
.rrooyyoo
.roooyyooo
.roooyyyooo
.roooyyyyoooo
..oyoyyyyoooor
..oyyyyWyyooyr
..ooyyyWyyoyor
..oyyyyWyyyyor
..oyWyyWWyyyoo
..oyyyyWWyyWyo
..ooyWyWWyWWyo
...oyWyWWWyyo
...oyWyyWyyoo
....oyoyyyo
.......ooo
# up 2 -7 -21
r
.
.
......r....o
.....ro
.....ooo
....roor
....roor
....oooor
....ooyoo
....ooyoor
....ooyyoor
....ooyyooo.r
...rooyyyoooor
...oooyyyoooor
...oooyyyyoyo
...oyoyyyyoyo
...oyoyyyyyyo
...oyyyWWyyyoo
..ooyyyWWyyyyo
..oyyyyWWyyWyo
..ooyWyWWyWWy
...oyWyWWWyyo
...oyWyyWyyoo
....oyoyyyo
.......ooo
# up 3 -7 -23
r
.
.
............r
.
.
.......o
......rr
......oo
......oor
.....rooor
.....royor
.....royoorro
.....royyoooo
.....royyooyr
.....ooyyooor
....rooyyyyoo
....oooyyyyyo
...oooyyyyyyoo
...oooyyyyyyoo
...oyoyWWyyWyo
..ooyyyWWyyWyo
..oyyyyWWyyWyo
..oyyWyWWyWWy
..ooyWyWWWyyo
...oyWyyWyyoo
....oyoyyyo
.......ooo
# up 4 -6 -21
...........r
.
......o
.
.
.
.o....rr
......ro
......oor..o
......ooo.or
.....royory
.....royooo
.....ooyooor
...roooyooyo
..ooooyyooyor
.roooyyyooyoo
.oyooyyyyoyyo
.oyooyWyyyyyoo
royoyyWyyyWyoo
ooyyyyWWyyWyo
.oyWyyWWyyWyo
.oyyWyWWyWWy
.ooyWyWWWyyo
..oyWyyWyyoo
...oyoyyyo
......ooo
# up 5 -7 -23
.............r
.
.......r
.
.
.
.
.o
........o
.......ror
.......ror
.......oyo
..r...royo
..o..rooyorrr
.ro.rooyooroo
.oo.ooyyooroo
roorooyyoorooo
royoooyyyoooyo
royooyyyyooyyo
royyoyyWyyoyyoo
.oyWyyyWyyyyyoo
.ooyyyyWWyyWyoo
.ooyWyyWWyyWyo
..oyyWyWWyWWy
...oyWyWWWyyo
...oyWyyWyyoo
....oyoyyyo
.......ooo
# back 0 -28 -8
.........o
......................rooor
r...................ooyyyoooo
.......rrrrr.....roooooooyyyoo
.......ooooooooooooooooooyyyyy
........roooyooooooyyyyyyyyyWyy
..........roooyyyyyyyyyyyyyyyWy
...........rooooyyyyyyyWWWWWWyyo
.............roooooyyyyyyyWWWyyo
...............rooooyyyyyyyyyyyo
...o...........rooyyyyyWWWWWyyo
.............rooyyyyooyyyyyyyo
..........ooooooooooooooooooo
.............rrrr
# back 1 -31 -10
.........o
.
.
.......................roor
...................roooooyooooo
r...............rrooooooooyyyoooo
..............rooooooyyyyyyyyyyyy
.......ooooooooooyyyyyyyyyyyyyWWyy
.........roooyyyyyyyyyyyyWWWyyyyWy
...........roooooooooooyyyyWWWWyyyo
..............rroooooooooyyyyWWWyyo
....................royyyyyyyyyyyyo
...................oooooyyyWWWWyyo
....r............ooorrroooyyyyyyo
.........................ooooooo
# back 2 -31 -12
.......r
.
.
.
.................or
..................rooooorooooo
.........o......rooooyoooooyoooo
..............rooooooyoyyyyyyyyoo
............rroooyyyyyyyyyyyyWWyy
..........rooooooooooyyyyyyyyyyWyy
............rrrrrrrooooyyWWWyyyyWy
....................roooyyyWWWWWyyo
.....................roooyyyyWWWyyo
.....................roooooyyyyyyyo
....................ooooyyyyWWWyyo
r......................rooyyyyyyo
.........................ooooooo
...........................oo
# back 3 -28 -13
r
.
.
.
.
....................rroooo
..............rrrroooooooooo
...r........rrooooooyyyyyyyoo
..........roooooooooooooyWyyoo
.........ooooooyyyyooooooyyWyy
.............roooyyyyyyyyyyyWyy
...............rooyyyyyyyyyyyWy
................roooyyyWWWWWWyyo
.................roooyyyyyWWWyyo
......o............ooooyyyyyyyyo
............oooooooooyyyWWWWyyo
..............rooyyyyyyyyyyyyo
................roooooooooooo
..................rrooooo
# lean 0 -18 -19
....r
.
.
.
........oo
........or
........oo
........oor
o.......oyo
.......royor
.......roooor....o
.......rooyoor...oor
.......rooyooooooryor
.....rr.ooyyyooooooyo
.....ro.oooyyyyooooyoo
......oorooyyyyyyoyyyoo
......oyooooyyWyyyyyyyo
......royyoooyyWWyyyWyo
.......royyyyyyyWWWyWWy
........rooyyyyyyWWWyyo
..........ooyyWyyyWWWyo
...........ooyyWWyyWyyo
............ooyyWWWyyo
..............ooyyyoo
.................oo
# lean 1 -20 -22
....r
.
.
.
.
...........o
........r
........o
.......ror
r......roo
.......roor
.......rooor
........ooooor.....o
........royooooor..or
........rooyyoooooooor
.........rooyyyoooooyo
..........ooyyyyyoooyo
..........rooyyyyyyoyooo
...........oooyyWyyyyyyo
...........oyooyyWyyyWyyo
............oyyyyyWyyyWyo
............royyyyWWWyWWy
.............ooyyyyWWWyyo
..............oyyyyyWWWyo
..............ooyWWyyWyyo
...............ooyWWWyyo
................ooyyyoo
..................ooo
# lean 2 -21 -20
............r
.
.
.
r
..........o
..........o
..........ror.....o
..........roorr..ro
...........oooorroo
...........royooooor
............ooyyooyo
............rooyyoyoor
.............ooyyyoyooo
.............rooyyyyyyoo
.............rooyyyyyyyoo
..............ooyyyyyyWyo
..............ooyyWyyyWyyo
..............oooyyWyyyWyo
..............ooyyyWWWyWWy
...............oyyyyWWWyyo
...............oyyyyyWWWyo
...............ooyWyyyWyyo
................oyyWWWyyo
................oooyyyoo
..................oooo
# lean 3 -16 -23
.......r
.
.
.
.
.
...r
.
.
.......r
.......oo...o
........oor.o
........oooroo
o.......roooooor
........royoooyoo
........royooooyoo
........royyoooyyoo
......r.rooyyoooyyoo
......rorooyyoooyyyo
......rooooyyyyoyWyo
......rooooyyyyyyWWyo
......rooooyyWWyyyWyo
.......oyoooyyWWyyWWy
.......ooyyoyyyWWWyyo
.......royyyyyyyWWWyo
........oooyyWWyyWyyo
.........oooyyWWWyyo
...........oooyyyoo
...............oo
# tail 0 -21 -4
................rooooo
...............oooyyyyo
..............oyyyWWWyyo
.............ryoyyyyyyyyo
.............oooyyyWWWyyo
............oooyyyWWWWyyo
............ooyyyWWyyyWy
...........oooyyWyyyWWyy
...........ooyyyyyyWWyy
..........rooyyyoyWyyoo
.........rooyyyoyyyyoo
...o....rooyyyooyyooo
........ooyyooooyoo
.......ooyooooroyo
......ooooorr.oyor
.....roorr....ooo
.....or.......oo
....r........ror
.............o
r...........o
.
.......r
# tail 1 -23 -4
.................ooooooo
................ooyyyyyyo
...............ooyyWWWWyyo
..............royyyyyyyyyyo
..............oyyyyyyWWWyyo
.............ooyyyyWWWWWyyo
............ooyyyyWWyyyyWy
...........oyoyyyyyyyyyWyy
..........oooyyyyyyyoyWyy
..........royyooooooyyyyo
..........ooyooooooyyyoo
..........oyoor..rooooo
..........ooor...ro
r.........oor....r
.........ror
.....o...rr
.........o
.
.
.
.
.
.
.
.
.
.......r
# tall 0 -8 -29
........r
.
.
.
.
o
.........r
.........o
........ro..o
........oo
.......roo
..r...rooo
..r...rooo
.o...rooor
.o...royor
.or..ooyor
ror.royyoo
roo.royyoo
roorooyyoor
.oyoooyyyoo..r
.ooyooyyyooo.o
.royooyyyooo.oo
..oyyoyyyyooooo
..ooyyyyWyyoooor
...oyyyyWyyooyor
...oyyyyWyyoyyo
...oyWyyWWyyyyo
...ooyyyWWyyWyo
....oyWyWWyyWyo
....oyWyWWyWWo
.....yWWyWyWyo
.....oyyyyyyo
......ooyyyo
........ooo
# tall 1 -9 -33
.........r
.
.
.
.
.
r
.
.
........o.....o
.......ro
.......oo
......roo
......roo
......ooo
......oyor
.....royor
.....royoor
.....royyor
.....rooyoor
....r.ooyyoo
....o.ooyyoor
....orooyyyoo
....roooyyyooo.o
....roooyyyyooro
.....oooyyyyoooo
.....oyoyyyyooyo
.....oyoyyWyooyr
.....oyyyyWyoyor
....ooyyyyWyyyor
....ooyyyWWyyyoo
....ooyyyWWyyyyo
.....oyWyWWyyWyo
.....oyWyWWyWWo
......yWWyWyWyo
......oyyyyyyo
.......ooyyyo
.........ooo
# tall 2 -9 -31
r
.
.
.
................r
.
.
.
..........o
.........r
.........o
........ro
........ror
........roo
........roor
........rooo
........royor..o
........royoo.or
........royoooo
........ooyyooo
........ooyyoyr
.......rooyyoyo
......oooyyyooo
......oooyyyyyo
......oooyWyyyor
.....rooyyyyyyoo
.....oyoyyWyyyyo
....royoyyWyyWyo
....ooyyyyWyyWyo
....ooyyyWWyyWyo
....ooyyyWWyyWyo
.....oyWyWWyWWo
.....oyWWyWyWyo
......oyyyyyyo
.......ooyyyo
.........ooo
# tall 3 -7 -30
...............r
.
.
........r
.
.
.
.
.
o
........o
........or
........oo
........oor
........oor
.......rooo.o
...r...royoro
..rr..roooooo
..or..ooyoooo
..or.rooyoooo
.oyr.ooyyooooo
.oyroooyyoooyo
.oyoooyyyoooyor
royoooyyyoooyoo
.oyoooyyyoooyoo
.oyyooyWyyoyyoo
.oyyyyyWyyoyyoo
.ooyyyyWWyyWyoo
..oyWyyWWyyWyo
..ooyWyWWyyWyo
...oyWyWWyWWo
....yWWyWyWyo
....oyyyyyyo
.....ooyyyo
.......ooo
# fwd 0 -4 -21
...............r
.......r
.
.
.
.
............ro
.........rrooo
....ro.roooor
...ro.rooyor
..rorrooyoo
..oyrooyyor
..oyooyyoor
.royooyyoo
.royoyyyoor
.ooyoyyyooo
.oyyoyWyyoo.o
ooyyyyWyyoooo
ooyyyyWyyooyo
oyyyyWWyyyyor
oyWyyWWyyyyo
.yWWyWWyWyoo
.oyyWWWyWyo
..oyyWyyyo
...oyyyoo
....ooo
# fwd 1 -4 -24
.........r
.
.
.
.
.
.
.
.............o....r
............o
...........or
..........oor
.........roo
........rooor
........ooyor
.......ooyyorror
.....roooyoooor
....ooooyyooor
...oooyyyyoyo
..ooyyyyyoyoo
.ooyyyyyyoyoo
ooyyyyWyyyyoo
oyyyyWWyyyyoo
oyWyyWWyyWyo
oyWWyWWyWyyo
.oyyWWWyWyo
..oyyWyyyo
...oyyyoo
....ooo
# past 0 -6 -24
...............r
...o
.
.
.
.
...........o
.
.......rrrrrrr
.....rooooooor
....oooyoorr
..roooyoor
..oooyoor
.rooyyoo
.ooyyyor
oooyyyoo
oyoyyyoo....ro
oyoyyyooo.ooor
oyyyWyyooooyo
oyyyWyyooyyor
oyyyyWyyyyyo
oyyyyWyyyyyo
oyyyyWWyyWyo
ooyWyWWyyWy
.oyWyyWWyWy
.oyyWyWWyyo
..oyWWyyyyo
...oyyyyyo
....ooooo
# past 1 -5 -26
.....r
.
.
.
.
.
..............o
........rrooo
......roooo
.....rooor
....roooo
....ooyor
...royoor
...ooyoo
..rooyoo
..ooyyoor
.rooyyoor
.oooyyoorooooor
.ooyyyoooyoor
.ooyyyyoyor
oooyyyyyyo
ooyyWyyyyo
ooyyWyyyyo
ooyyWyyyyo
ooyyWWyyWy
ooyyWWyyWy
oyyyyWWyWy
ooyWyWWyyo
.oyWWyyyyo
..oyyyyyo
...ooooo
# past 2 -6 -21
............o
...................r
..o
.
.
.
...........roo
..........roorr
........rooooor
......roooyyo
.....roooyyor
....oooyyoyo
...oooyyoyyo
..oooyyyoyyo
..ooyyyyoyyo
.oooyyyoyyyo
.ooyyWyoyyyo
royyyWyyyyyo
ooyyyWyyyWyo
oyyyyWWyyWy
ooyyyWWyyWy
ooyWyyWWyWy
.oyyWyWWyyo
..oyWWyyyyo
...oyyyyyo
....ooooo
# dart 0 -37 -7
...........o.................rrr
...........................oooyoooo
...........................rrroyyyooo
...........................oooooyyyyyo
r.......rrrrrr.........roooooooooyyWWyy
.........rroooooorrroooooooyyyyyyyyyyWyo
............rooyooooooooyyyyyyWWWWWWyyyo
.............rrooyyyyyyyyyyyyyyyyWWWWWyy
...............rrooooyyyyyyyyyyyyyyyyyyo
.................rroooooooooyyyyyyyWWWoo
.....................rroooyyyyyyyyyyyyo
......................rooyyyoooooooooo
....................rooyyoooooooo
...............ooroooyooor
......r..........rrrrr
# dart 1 -38 -11
.....r
.
.
.
...................ro
....................rooorrrroooooooo
....................roooyoooyyyyyyyyoo
.........o........rooooooooyyyyyyyWWyyo
................roooyyyyyyyyyyyyyoyyWWyy
.............rroyoooooooooyyyyyyyyyyyyWyo
...........rororrrrrrrrooooyyyyWWWWWWyyyo
.........................ooooyyyyyWWWWWyy
...........................oooooyyyyyyyyo
..........................roooooooyyyWWoo
.........................oooooyyyyWWWyyo
.............................roooyyyooo
...............................roooo
.
.
r
# small 0 -5 -17
.....r
.
.
r
.....o
....ro..o
...roo
...oyo
...oyo
..royor
.rroyoor
.oooyyoo
.ryoyyyooo
..ooyyyooo
..oyyyyyoyr
..oyyyWyyo
..oyyyWyWyo
..oyyyWyWyo
..oyWyWyWy
...oyyyyo
.....ooo
# small 1 -10 -10
......r
.
r
.....r
.....oor.o
.....oyooor
......oyoooo
......ooyyyyo
......royyyWyo
......royWyyWo
.......oyyWyWy
.......oyyyWyo
.......oyWWyyo
........oyyoo
# small 2 -2 -8
...r
.r
.
o
..oro
.rooo
ooyoyo
yoyyyy
yyyWyy
oWyWyy
.oyyo
'''
MOVES = '''
# idle 0 170 | at -16 -18 | flame up 0 | skull L -8 -25 | core 0 -3 -12
........l..kk
......llmdkkk
.....lmmmmdkkm
....lmmmmmmdkkmm
...lmmdmmmdmkkdmd
...lmdmmmddmdkkkdd
...lmdmmddddkkkkdhb
....ldmddddkkkkkhhh
....lmdddddkkkkkhbe
....lmdddkkkkkkk.kkii
...lmmddkkkkkddk...kkii
...lmdddkddkkddde....kkii
...lmdddkdd..kkdde.....kkii
..lmmddkddkd..kkde.......kkii
..lmddddkdkd...kde.........kkii
.lmmddkkddk...dkhe...........kki
.lmddkkddkk...H.hh
lmmddk.dkk....H.hh
lldd...dk....HH.hhhb
# idle 1 130 | at -17 -19 | flame up 1 | skull L -8 -25 | core 0 -3 -13
.........l..kk
.......llmdkkk
......lmmmmdkkm
.....lmmmmmmdkkmm
....lmmdmmmdmkkdmd
....lmdmmmddmdkkkdd
....lmdmmddddkkkkdhb
.....ldmddddkkkkkhhh
.....lmdddddkkkkkhbe
.....lmdddkkkkkkk.kkii
.....lmdddkkkkkkk...kkii
....lmmddkkkkkddk.....kkii
....lmdddkddkkddde......kkii
....lmdddkdd..kkdde.......kkii
...lmmddkddkd..kkde.........kkii
...lmddddkdkd...kde...........kki
.lmmddkkddkk...dkhe
.lmddkkddkk....H.hh
lmmddk.dkk.....H.hh
lldd...dk.....HH.hhhb
# idle 2 170 | at -18 -19 | flame up 2 | skull L -8 -26 | core 0 -3 -13
..........l..kk
........llmdkkk
......lmmmmmdkkm
.....lmmmmmmmdkkmm
....lmmmdmmmdmkkdmd
....lmmdmmmddmdkkkdd
....lmmdmmddddkkkkdhb
.....lmdmddddkkkkkhhh
.....lmmdddddkkkkkhbe
......lmdddkkkkkkk.kkii
......lmdddkkkkkkk...kkii
.....lmmddkkkkkddk.....kkii
.....lmdddkddkkddde......kkii
.....lmdddkdd..kkdde.......kkii
...lmmddkddkdd..kkde.........kkii
...lmddddkdkdd...kde...........kki
..lmmddkkddkk...dkhe
..lmddkkddkk....H.hh
lmmddk.dkk......H.hh
lldd...dk......HH.hhhb
# idle 3 170 | at -18 -19 | flame up 3 | skull L -8 -26 | core 0 -3 -13
..........l..kk
........llmdkkk
......lmmmmmdkkm
.....lmmmmmmmdkkmm
....lmmmdmmmdmkkdmd
....lmmdmmmddmdkkkdd
....lmmdmmddddkkkkdhb
.....lmdmddddkkkkkhhh
.....lmmdddddkkkkkhbe
......lmdddkkkkkkk.kkii
......lmdddkkkkkkk...kkii
.....lmmddkkkkkddk.....kkii
.....lmdddkddkkddde......kkii
.....lmdddkdd..kkdde.......kkii
...lmmddkddkdd..kkde.........kkii
...lmddddkdkdd...kde...........kki
..lmmddkkddkk...dkhe
..lmddkkddkk....H.hh
lmmddk.dkk......H.hh
lldd...dk......HH.hhhb
# idle 4 130 | at -17 -18 | flame up 4 | skull L -8 -26 | core 0 -3 -12
.........l..kk
.......llmdkkk
......lmmmmdkkm
.....lmmmmmmdkkmm
....lmmdmmmdmkkdmd
....lmdmmmddmdkkkdd
....lmdmmddddkkkkdhb
.....ldmddddkkkkkhhh
.....lmdddddkkkkkhbe
.....lmdddkkkkkkk.kkii
....lmmddkkkkkddk...kkii
....lmdddkddkkddde....kkii
....lmdddkdd..kkdde.....kkii
...lmmddkddkd..kkde.......kkii
...lmddddkdkd...kde.........kkii
.lmmddkkddkk...dkhe...........kki
.lmddkkddkk....H.hh
lmmddk.dkk.....H.hh
lldd...dk.....HH.hhhb
# idle 5 170 | at -15 -18 | flame up 5 | skull L -8 -25 | core 0 -3 -12
.......l..kk
.....llmdkkk
....lmmmmdkkm
...lmmmmmmdkkmm
..lmmdmmmdmkkdmd
..lmdmmmddmdkkkdd
..lmdmmddddkkkkdhb
...ldmddddkkkkkhhh
...lmdddddkkkkkhbe
...lmdddkkkkkkk.kkii
..lmmddkkkkkddk...kkii
..lmdddkddkkddde....kkii
..lmdddkdd..kkdde.....kkii
.lmmddkddkd..kkde.......kkii
.lmddddkdkd...kde.........kkii
.lmmddkkddk..dkhe...........kki
.lmddkkddkk..H.hh
lmmddk.dkk...H.hh
lldd...dk...HH.hhhb
# run 0 50 | at -26 -22 | flame back 0 | skull L 3 -25 | core 0 6 -15
.............ll
...........llmmlllll
.........llmmmmmmmmmmmmmmmmmmmmmmm
........lmmmmmmmddmmmmmmmmmmmmmmmmm
............mmmddddddddmmmmmmmmmmmm
................dddkdddddddddddddddd
..................ddkkkkkkkkkkkkkkkk
....................dkkkkkkkkkkkkkkkd..hh
..........ddddddddddddddkkkkkkddkkkkkdHhh
.........dddddddddddddmmdddkdddkkkkkkkkk
...........kkdddddddmmdddkkmmddkkk..kk
.............kkkddhbddkkkkddmmmkk
...............iihhhkkkkkkkdddmm
...........iiiikkhhkkkk..kkkkddmmm
.......iiiikkkk...H......kkkkkkkkm
...iiiikkkk.....HHHHHHHkkkkk...kkke
Wiikkkk.........H...HHHkkkkk....kdde
.kk.....................kkkk.....kdhe
..................................khh
...................................hhh
....................................hh
.....................................hh
....................................hhhhb
# run 1 50 | at -26 -20 | flame back 1 | skull L 3 -24 | core 0 6 -14
........lllllll...............l
........lmmmmmmlllll.....mmmmmmmmm
...........lmmmmmmmmmmmmmmmmmmmmmmm
............ldddddmmmmmmmmmmmmmmmdm
.............ldddddddddmmmmmdddddddd
...............ddddkddddddkkkkkkkkkk
.................dkdkkkkkkkkkkkdkkkkd...hh
.........dd........ddkkkkkkdkkddkkkkkddHhh
.........dddddddddddddmmdddkdddkkkkkkkkkk
..........kdddddddddmmdddkkmmddkkk..kk
...........kkkddddhbddkkkkddmmkkk
.............kkiihhhkkkkkkkddmmm
...........iiiikkhhkk.....kkkddmm
.......iiiikkkk.............kkkdmk
...iiiikkkk...............HHHkkkkk
Wiikkkk...................HHkddkkk
.kk........................hhe
..........................hhh
..........................hh
..........................hh
.........................hhhhb
# run 2 50 | at -26 -21 | flame back 2 | skull L 3 -23 | core 0 6 -15
........l..................mmmmm
........lllll...........mmmmmmmmmm
..........lmmlllllllmmmmmmmmmmmmmmm
...........lmmmmmmmmmmmmmmmmmmddddd
...........lddddmmmmmmmmmmmkkkdddddd
.............lddddddddddkkkkkkkkkkkk
..............lddddkkkkkkkkkkkddkkkkd...hh
.................dkkkkkkmdddkkddkkkkkddHhh
........dd......ddddddmmdddkdddkkkkkkkkkk
........ddddddddddddmmdddkkmdddkkk..kk
.........kkdddddkkhbddkkkddmmdkkkkkk
...........kkkkiihhhkkkkddddddkkkkkk
...........iiiikkhh...kddddkkdkkkkkk
.......iiiikkkk......kdddd.......kkk
...iiiikkkk.........kkddd........Hk
Wiikkkk............kdkkk.........HH
.kk...............kdde...........HH
.................hhde............HHH
...............hhhh................H
..............hhh
...............hh
................hhb
# run 3 50 | at -25 -22 | flame back 3 | skull L 3 -24 | core 0 6 -16
.......................mmmmmmmm
....................mmmmmmmmmmmmm
.......ll........llmmmmmmmmmmmmmmm
........lllllllllmmmmmmmmmdddddddd
.........lmmmmmmmmmmmmmkkkkkkkddddd
..........ldmmmmmmmmkkkkkkkkkkkkkkk
..........lldddddddkkkkkmmdddddkkkkd
.............dkkkkkkdddmdddkkddkkkkkdhh
..............dddddddmmdddkdddkkkkkkHhh
............ddddkkkkmdddkkmdddkkk..kkk
.......ddddddkkkkkhbdkkkddmmdkkkkk
........kkkkkkkiihhhkddddddddkkkkkkk
..........kiiiikkhhddddddkkkdkkkkkkk
.......iiiikkkkkddkdddkk.......kkkkkk
...iiiikkkkhhhhhddkkk.............kkkk
Wiikkkk...hhhhhhe..................kHH
.kk......hh.........................HHH
.........b...........................HH.H
.....................................HHHH
# run 4 50 | at -24 -22 | flame back 0 | skull L 3 -25 | core 0 6 -15
.......................mmm
...................mmmmmmmmmmm
.................lmmmmmmmmmmmmmm
...............llmmmmmmmmmdddmmmm
............lllmmmmmmmddddddddddd
......llllllmmmmmmmkkkkkkkkkkddddd
........lmmmmmmmmmkkkkkkkkkkkkkkkk
.........lmmmmmkkkkddddmmdddddkkkkk
.........lkkkkkdddddddmdddkkddkkkkkhh
............ddddddddmmdddkdddkkkkkHhh
...........ddkkkkkkmdddkkmdddkkk..kk
........ddddkkkkkkhbdkkddmmdkkk
......dddkkkkk.iihhhk.kdddddkkk
.......kkkkiiiikkhh...kddmkdkkkkk
.......iiiikkkkh......kddm.kkkkkk
...iiiikkkk..hhhhhhhddkdd.....kkkk
Wiikkkk......b...hhhddkdd......kkk
.kk..................kkkk.......kkH
.................................HH
..................................HH
..................................HH
...................................HH
..................................HHHHH
# run 5 50 | at -24 -21 | flame back 1 | skull L 3 -24 | core 0 6 -14
...................mmmmm
................llmmmmmmmmmmm
...............lmmmmmmmmmmmmmmmm
.............llmmmmmmmdddddmmmmmm
...........llmmmmmmkkkkdddddddddm
........lllmmmmmmmkkkkkkkkkkdddddd
.....lllmmmmmmmmkkkkkkkkkkdkkkkkkk
.........lmmmmdddddddddmmddkkdkkkkd
.........lm.ddddddddddmdddkkddkkkkhh
.........l.dddddddddmmdddkdddkkkkHhh
.........dddkkkkkkdmdddkkmmddkkk..k
........ddkkkkkkkkhbdkkkddmmkkk
.......ddkk....iihhhkkkkkddmmkk
...........iiiikkhh.....kkddmmkk
.......iiiikkkk..........kkkdmmk
...iiiikkkk............hhhdkkdmk
Wiikkkk................hhhhdkkk
.kk.....................bHHHk
........................HHHk
........................HH
........................HH
.......................HHHHH
# run 6 50 | at -24 -22 | flame back 2 | skull L 3 -23 | core 0 6 -15
................llmmm
..............llmmmmmmmmmm
............llmmmmmmmmmmmmmmmmmm
...........lmmmmmmmdddddmmmmmmmmm
.........llmmmmmmkkkkddddddddmmmm
.......llmmmmmmkkkkkkkkkkddddddddd
......lmmmmmm..d.....kkdkkkkkkkkkk
..........m.dddddddddddmdkkkkkkkkkd
..........ddddddddddddmdddkkddkkkkhh
.........ddkkdddddddmmdddkdddkkkkHhh
........ddkkkkkkdddmdddkkmmmmmkk..k
.......ddkk....kkkhbdkkkdddddmmmm
.......d.......iihhhkkkkkdddddddm
...........iiiikkhh..kkkkkkkkkkkk
.......iiiikkkk.....kkkkk.....kke
...iiiikkkk........kkkkk......he
Wiikkkk..........kkkkkk.......hh
.kk.............kkkkk.........hh
...............HHkk...........hhh
.............HHHH...............b
............HHH
.............HH
..............HHH
# run 7 50 | at -25 -23 | flame back 3 | skull L 3 -24 | core 0 6 -16
...............llll
............lllmmmmmmmm
...........lmmmmmmmmmmmmmmmmmmmmm
.........llmmmmmmmddddmmmmmmmmmmmm
........lmmmmmmdddkdddddddmmmmmmmm
.......l...l....dkdkkkkdddddddddddd
...........l.......dkkkkkkkkkdkkkkk
...........dddddddddddkkkkkkkkkkkkkd
..........dddddddddddddmdddkkddkkkkkdhh
.........ddkdddddddddmmdddkdddkkkkkkHhh
........ddkkkkddddddmdddkkmmmdkkk..kkk
..............kkkkhbdkkkkdddmmmmm
...............iihhhkkkkkkddddddmmm
...........iiiikkhhkkkkkkkkkkkkdddm
.......iiiikkkk.kkkkkkkkk.....kkkkke
...iiiikkkk.HHHHHkkkkk...........kdde
Wiikkkk....HHHHHHk................khh
.kk.......HH.......................hhh
..........H.........................hh.b
....................................hhhh
# jump 0 50 | at -28 -15 | flame lean 0 | skull L -1 -20 | core 0 3 -10
...........................d
.......................llmmmmmm
.....................mmmmmmmmmddd
...................lmdddddddmmkkkd
.................llmddkkkkkkmmkkkkd
................lmmhbkmmmkkkkkkkkkkd
..............ilmmhhhmmmkdkkkkkkkkkkd
........iiiiiilmmmhhmmmkdkkkkmmmmmkkkhh
..iiiiiikkkkklmmmdmmmdkdkkkkddddddm.Hhh
Wikkkkkk.....lmmdmmmdkddkkkdddkkkkk..k
.k..........lmmmmmmdkdkkkkkkkkkhde
............lmmmmmdkdkkkkkkkkkhhe
...........lmmmmmkddkkkkHkkkkkhh
...........lm..lmk.lkkkHHkk...hh
...............lk...lkH......hhhhb
....................HHHHH
# jump 1 80 | at -15 -24 | flame tail 0 | skull U 0 -31 | core 0 3 -18
................lll
..............llmmml
............lmmmmmmddd
...........lmdddmmmkkkk
...........ldddkmkkkkkk
..........lmddkdkkkkkkk
..........mddkkdkkkkkkkk
.........ldddkkkkkkkkkkk
.........lddkkkkkkkk..kkhh
........lmddkkkkkmk....Hhh
........lmhbkkkkdmk.....k
.......lmhhhkkkkdmm
.......lmhhkkkkkddm
......lmmkmkkkkkkdm
......lmkmkkkkkkkkmm
......lmkmkkkkkkkkkm
.....lmmkdkkkkkkkkkk
.....lmkmdkkkHkkkke
....llmkmdkkHH..khe
....lmmmddkkH...hh
...klmmmkHlk....hh
...kl..lk.lk....hh
..ki...lk..l.....b
..ki...l
.ki....l
.ki
ki
.W
# jump 2 80 | at -21 -23 | flame back 1 | core 0 3 -18 | skull L 0 -30
.....................llll
.................llllmmmm
................lmmmmmmmmddd
...............lmmdddmmmkkkkd
..............lmdddkkdkkkkkkkdd
.............lmddkkdkkkkkkkkkkkhh
............lmddkmdkkkkkkkk.kkHhh
...........lmmdkmddkkkkmkk.....k
...........lmhbmddkkkkdmm
..........lmhhhdddkkkkddmmm
.........lmmhhdddkkkkkkkddmm
.........lmmkmddkkkkkkkkkkdm
........lmmkmdddkkk.kkkk.kkk
........lmkmdddkkk..kkk.kke
.......lmkmmddkkkkkkkkk.khe
......klmmmkddkkkHHkkkk.hh
.....klm.lmkddkkHHHk....hh
....ki...lkkkHlk........hhh
...ki....lkk.Hlk..........b
..ki.....lk....l
.ki
ki
W
# jump 3 90 | at -27 -23 | flame lean 1 | core 0 3 -18 | skull L 0 -30
.......................llllllll
.....................llmmmmmmmm
...................llmmmmmmmmmmddd
.................llmmmmddddmmmmkkkddddhh
...............llmmmddddkkkdkkkkkkkkkHhh
..............lmmmmddkkkkkdkkkkkk.kkkkk
.............lmmmmmdkmmdkdkkkkkkk
............lmmmmkhbmddkddkkkmmm
...........lmmmkkhhhddkddkkkdddmmmm
..........lmmkkmmhhddkdkkkkkddddddm
.........lmmkmmmmdddkkkkkkkkkkkkkkk
.......ilmmmmmmmdddkkkkkk...kkkkkk
....iiikkk..lmmkddkkkkk.....kkhhh
.iiikkk.....lmkk..lkkk.....kkkhh
Wkkk........lk....lkk..HHHHHkkhhh
..................lk.HHHHHHkk...b
.....................H
# jump 4 90 | at -29 -24 | flame up 3 | core 0 3 -17 | skull L 0 -29
...................lllll
.................llmmmmmlll
...............llmmmmmmmmmmllllll........hh
.............llmmmmmkkkmmmmmmmmmm...ddddHhh
..........lllmmmkkkkmmmmmmmmmmmmmdddkkkkkk
.......lllmmmkkkmmmmmddddddddddmmkkkkkkk
.........lmmmmmmmmmhbdkkkkkkkdkkkkkkk
Wiiiiiiiiiilmmmmmdhhhkdkkkkkkkkkkkk
.kkkkkkkkkklmmkdddhhkkkddddkkkkkkkk
...........lkkkdddddddddddkkkkmmkk
.................lkkkkkkkkkkkddmm
.................lkkkkkkkkkkkkddmmm
..................lk.........kkkddmm
.............................kkkkkdm
.............................kkk.kkk
............................kkkk.kke
...........................Hkkkk.khe
........................HHHHkk...hhh
.......................HHHHH.....hhh
......................HH..........hhh
......................H.............b
# jump 5 80 | at -26 -35 | flame tall 0 | skull L 0 -28 | core 0 3 -16
.............l
.............ll
.............lm...l
.............lm...l
.............lmm.lm
.............lmm.lmm
..........l..lkmldmm
..........lllmkmddkm
...........lmmmkdddk
Wi.........lmdmkdddkl
.kii.......lmdddkdddkl
..kkii......lmddkdddkdl
....kkii....lmdddkdddkdl
......kkii...ldddkdddkddl..............hh
........kkii.lddddkdddkddld...........Hhh
..........kkiilddddkddkddddddd.......dkk
............kkiidhbdkkdmmmdddddddddddkk
..............kkhhhdmmmdddddddkkkkkkkk
................hhdmddddkkddddkkkkkkk
.................lkddkkkkddddkkk
..................lkkdddddmddkkk
...................lkkkkdkmmmkk
....................lkkkkkddmm
.........................kkddmm
.........................kkkddmm
.........................kkkkkdmm
.........................kkk.kkdm
........................kkkk..kkk
.......................Hkkkk..kke
....................HHHHkk....he
...................HHHHH......hh
..................HH..........hh
..................H...........hhh
................................b
# jump 6 80 | at -27 -34 | flame tall 2 | skull L 0 -28 | core 0 3 -16
................l
................l
................ll
..........l....lmm
..........ll...lmmm
..........lml..lmmm
..........lmmllmmmm
..........lmkddmmmdl
..........lmmkddmmdkl
.......lllmmmkddddddkl
........lmmmmdkddddddkl
........lmmmmddkdddddkdll
.........ldddddkddddddkddl
Wii......lddddddkdddddkdddld............hh
.kkiiii...lddddddkkddddkddddddd.......dHhh
...kkkkiiiiddddddddkkdddmmmdddddddddddkkk
.......kkkkiiiidddhbdmmmdddddddkkkkkkkkk
...........kkkkiihhhmddddkkddddkkkkkkkk
..............lkkhhdddkkkkddddkkk
...............lkddkkkdddddmddkkk
.................kkdkkkkkdkmmmkk
...................kkkkkkkkddmm
.....................l....kkddmm
..........................kkkddmm
..........................kkkkkdmm
..........................kkk.kkdm
.........................kkkk..kkk
........................kkkkk..kke
.......................HHkk....khe
.....................HHHHk.....hhh
....................HHHH.......hhh
...................HH...........hhh
...................H..............b
# jump 7 70 | at -28 -14 | flame tall 1 | skull L 1 -17 | core 0 3 -8
..........lll
..........lmmlllllllll
...........lmmmmmmmmmmlll....d
...........lmddddddddddmmlllllll
.........llmmdddddddddddmmmmmmmml
.......llmmmmmdddddddmmmddddmmmmddd
Wi.......lmmmmddddddmddddkkkkkkkkkkd
.kiiiiii...mddddkkkmddkkkddkkkkkkkkkd
..kkkkkkiiiiiidddddhbkdddkkkkkdddkkkkd
........kkkkkkiiiihhhddkkkkkkddddhkkkkd
............kkkkkkhhkkkkkkkkddkkhhe.kkk
...................lkkkkk..kk...hh...kk
...................HH...........hh...khh
...................HH..........hhhhb.Hhh
..................HHHHH...............k
# jump 8 80 | at -18 -16 | flame up 0 | skull L -3 -22 | core 0 2 -12
.............lllllll
...........llmmmmmmml
.........llmmdmmmmmmmk
.......llmmmdmmmmmdddkk
......lmmmmdmmmkmkkddmk
.....lmmmmdmmmkdkkkkddm
....lmmmmdmmmdkdkkkkkdd
...lmmmmdmmddkdkkkmmmkdhb
...lmmmdmmdddkdkkkddmmhhh
..lmmmdmmdddkddkkkddddhhkii
.lmmmdmmdddkddkkkkkkkkkk.kkii
.lmmmmmddddkkkkkkkkkhhe....kkii
lmmmmmmkddkkkkkkkkkkhh.......kkii
....lmk..lkkkHHHkk..hh.........kkii
....lk....lkHHH.....hh...........kkii
............HH.....hhhhb...........kkii
...........HHHHH.....................kkiW
.......................................k
# strike 0 60 | at -18 -36 | flame up 1 | skull L -6 -24 | core 0 -1 -12
.W
ki
.ki
.ki
..ki
..ki
...ki
...ki
....ki
....ki
.....ki
.....ki
......ki
......ki
.......ki
.......ki
........khb
........hhh
........hhd
........ddd.mmmmll........hh
........dddmddddmmlddddddHhh
........kddddkkkmmmkkkkkkkk
........lkkkkmmmmmmkkkkkk
.......lmdmmmmmmmmkk
......lmmdmmkmmmkkkk
.....lmmdmmmkmddkkkk
.....lmmdmmkddddkkmm
....lmmdmmmkddddkkdmmm
....lmdmmmdkddddkkdddmmm
...lmmdmmdkdddddkkkkkddm
...lmdmmmdkdddddkkkkkkkk
..lmmmmmdkddddkkkkkkk.ke
..lmmmmmkkdddkkkkkk...hh
.lmmmmmkkkkkkkkkk.....hh
.....lmkk...kkk........h
......lk....HH.........hh
...........HHHHH......hhhhb
# strike 1 60 | at -32 -27 | flame fwd 0 | skull L -9 -22 | core 0 -4 -10
Wi
.kii
..kkii
....kkii
......kkii
........kkii
..........kkii
............kkii.hb
..............kkhhh
................hhdm
.................kddm
..................kddmmm
...................kddddmmmll..........hh
....................kkkddddmmlddd....dHhh
.....................llkkkkmmmkkkddddkkk
...................llmmmmmmmmmkkkkkkkk
..................lmmmmmmkmmmkkkkkkkk
.................lmmmmkmmkmddkk
.................lmmmmkmmkdddkkm
.................lmmmkmddkddddkmmmm
................lmmmmkddddkdddddddmmm
................lmmmmkddddkddddlkdddme
................lmmmkdddddkdddddlkkkkde
...............lmmmmkdddddkddkkkkl..kdhh
...............lmmmmddkkkdkdkkkkkk...khhh
...............lmm..lkkkkkkkkkk........hh
...............l.....lkk...kkk..........hh
.....................HHHHH.............hhhhb
# strike 2 70 | at -11 -20 | flame lean 2 | skull L 0 -24 | core 0 5 -13 | arc full 7.5 -16 33 -125 12 10 0
.......................w
......llll..sbbkkssbbwww
...lllmmmmmddssbbbkkk.sbw
.llmmmmmmmmmddksssss...sw
lmmmmdmmmmmmmmdkkdmmmmm.s
lmdddmmmmmdmmmmdkkddmmmmmmhhb
lm.dmmmddddmmddkkkkdddmmmmhhheiii
m..lmdddddddddkkkkkkkddddkhh.kkkkiiii
..lmddkkdddddkkkkkkk......b......kkkkiiii
..lmdk..kddddkkkkkkk.................kkkkiiii
.lmdk...kkddddddkddddd...................kkkkiiii
.ldk....kkdddddkkkddddddd....................kkkk
lld....kkddddkk...kkddddddk
ld....kkddddkk......kkkdddde
d....kkdddkk...........kddde
....kkddkk..............kdde
...kkddk................kde
..HHkk..................ke
.HHH...................hh
.HH....................h
HHH...................hhhhb
# strike 3 35 | at -15 -16 | flame back 2 | skull L 3 -22 | core 0 7 -11 | arc thin 7.5 -15 33 -88 38 8.5 0
.lllllll...........d
.lmmmmmmlllllllllllllll
..lmmmmmmkkkkmmmmmmmmmmmmmm
...lkkkkkmmmmmmmmmmmmmdddddmmmm
..lmmdddddddmmmmmmmmmmkkkkdddddm
.lmmmdddddddddkkkdkkkkkkk.kkkkddmm
lmmmmmdkkkkkkkdddkkkkkkkk.....kkkmmhb
.....lmkkkkkkkkkkkkkmmmm.........khhh
.....lkkk...kkkkkkkddddmmmm.......hhkii
.....lk....kkkkkkkddddddddm..........kkii
.........kkkkkkkkkkkkkkkkkk............kkii
.......kkkkkkkkk.........kke.............kkii
.....kkkkkkkk............khh...............kkii
...HHHHkkk................hh.................kkii
..HHHH....................hh...................kkii
...HH......................hh....................kkiW
....HHH...................hhhhb....................k
# strike 4 35 | at -16 -14 | flame lean 3 | skull L 4 -20 | core 0 8 -9 | arc sliver 7.5 -15 33 -75 48 8.5 0
.........lllllll.....dd
.......llmmmmmmmlllllllll
lllllllmmmmmmkkmmmmmmmmmmmm
.lmmmmmmmmkkkmmmmmmmmmmmdddmm
...lmmmkkkmmmdddddddmmmmkkdddm
....lkkmmmmddddddkkdkkkkkkkdddm
....lddddddddddkkddkkkkmmmmkkddm
...lmmddddddkkkdddkkkkdddddm.kkdm
..lmmmmdddkkkddddkkkkddkkkkk...kdhb
........ldkkkkkkkkkkkk....kke...hhhii
.......kklkkkkkkkkk.......khh...hhkkkiiii
....HHHHkklkkk.............hh........kkkkiiii
...HHHHHk..................hh............kkkkiiii
....HH......................hh...............kkkkiiW
.....HHH...................hhhhb.................kk
# strike 5 110 | at -15 -14 | flame up 4 | skull L 3 -20 | core 0 7 -9
...................dd
.........llllllllllllll
........lmmmmmmmmmmmmmmmm
......llmmmmkmmmmmmmmmdddm
.....lmmmmmkmmmmmmmmmmkdddm
....lmmmmmkmmdddkddkkkkkdddm
...lmmmmmkmmdddkddkkkkmmkddd
..lmmmmmmkdddddkdkkkkddddkkdm
.lmmmmmmkdddddkddkkkddkkkkkkdm
lmmmmmmkdddddkdddkkkk....kkkkdhb
lmmmmmkdddddkkddkkk......khh.hhhii
...lmmkkdddkkkkkkkk.......hh.hhkkkiiii
..Hlmkkk.lkkkk..kk........hh......kkkkiiii
...lk.....lkk..............hh.........kkkkiiii
....HHH...................hhhhb...........kkkkiiW
..............................................kk
# strike 6 60 | at -16 -16 | flame up 5 | skull L -3 -23 | core 0 3 -12
...............llll
............lllmmmmm
.........lllmmmmmdddm
.......lldmmmmmmmkdddm
......lmmdmmmkmmmmkdddm
.....lmmdmmmmkmmkkkkddd
....lmmdmmmmkddkkkmmkkdm
...lmmmdmmmdkdkkkddmmmkdm
...lmmdmmmddkdkkkddddmmkdhb
..lmmdmmmddkddkkkkkkkddmhhhi
..lmmdmmdddkddkkkk..kkkkhhkkiii
.lmmdmmdddkkkkkkkk....ke....kkkiii
.lmmmmmddkkkkkkk......hh.......kkkiii
lmmmmmkkkkkkHk........hh..........kkkiii
lm.lmm...kkH...........h.............kkkiii
...lm....HH............hh...............kkkW
........HHHHH.........hhhhb
# strike2 0 60 | at -27 -14 | flame fwd 1 | skull L 1 -20 | core 0 4 -10
............................mlll........hh
......................llllmmmmmmdddd..dHhh
.....................lmmmmddddmmkkkkddkkk
....................lmmmddddkkmmkkkkkkkk
...................lmmddkkkkmmmmmk.kkkk
..................lmmdkkmmdkdkkkkk
.................lmhbkmmmddkdkkkmmmmm
..............iilmhhhkmmdddkdkkdddddm
........iiiiiikklmhhkmmdddkddkkdkkkkk
..iiiiiikkkkkk.lmmmmkmddddkkdkk....ke
Wikkkkkk.......lmmmkmkddddkkkkk....hh
.k.................lkkkddkkk..l....hh
..................Hlkkkklkkk........h
..................HH.....lk.........hh
.................HHHHH.............hhhhb
# strike2 1 60 | at -30 -13 | flame fwd 0 | skull L 1 -18 | core 0 3 -8
..............................d
..............................dlll
.........................lllmmmmmmldd
........................lmmmddddmmmlkdd...hh
.......................mmdddddkkmmmmlkkddHhh
.....................mmddkkkkkkkmmmkkkkkkkk
....................mddkkmkmmdddkdkkddkkk
...................hbdkmmmkmddddkdkkddkk
Wiiiiiiiiiiiiiiiiihhhkmmmmkdddddkddkk.kke
.kkkkkkkkkkkkkkkkkhhmmmmmmkdddddkddd..khh
...................lmmmmmkkkkdddkkkkl..hh
...................lmmHHlkkkkkkkkkkkkl.hh
....................HH...lkk...kkk......hh
...................HHHHH...............hhhhb
# strike2 2 70 | at -16 -41 | flame back 0 | skull U 2 -28 | core 0 7 -15 | arc full 7.5 -16 33 75 -62 10 0
.......................................W
......................................ki
.....................................ki
.....................................ki
....................................ki
....................................ki
...................................ki
...................................ki
..................................ki
..................................ki
.................................ki
.................................ki
................................ki
................................ki
...............................ki
...............................ki
..............................khb
..............................hhh
.............................mhh
............................mdk
..........................mmdk
...................llll.mmddk
...............llllmmmmmdddk
............lllmmmmmmmdddkk
...........lmmmmmmmmmmkkkk
..........lmmmmmmmddkkkkkk
.........lmmmmmddkddkkkkkk
........lmmmkmddkddkkkkkk
.......lmmmkmddkddkkkkkkk
......lmmmkmdddkddkkkmkk
.....lmmmkmdddkddkkkdmm
....lmmmmkdddkdddkkkddmm
...lmmmmkdddkdddkkkkkddmmm
..lmmmmkdddkkddkkkk.kkkddmm
..lmmmkddddkkkkkkk....kkkdm
.lmmmkkkddkkkkkkk.......kkke
lm..lkkkkddkk............kde
....lkkkHHlkk.............hhh
....lkkHHHklk..............hh
....lkHHH..................hh
.......HH...................hh
........HHH................hhhhb
# strike2 3 35 | at -10 -50 | flame tail 1 | skull U -1 -30 | core 0 4 -17 | arc thin 7.5 -17 33 55 -92 8.5 0
..............W
.............ki
..............ki
..............ki
..............ki
..............ki
..............ki
..............ki
...............ki
...............ki
...............ki
...............ki
...............ki
...............ki
................ki
................ki
................ki
................ki
................khb
................hhh
................hhd
.................dd
.................ddd
.................ddd
..................ddd
.................mddd
................mddd
...............mdddk
..........llllmdddk
.........lmmmmdddk
........lmmmmdddk
.......lmmmmmkkkkk
......lmmmmmdkkkkk
.....lmmmmkdkkkkkk
.....lmmmmkdkkkkkk
....lmmkmdkdkkkkk
....lmmkddkdkkmmk
...lmmkmddkdkkdmk
...lmmkdddkdkkdmm
..lmmkmdddkddkkdmm
..lmmkddddkddkkkdmm
.lmmmkddddkdddkkkdmm
.lmmkdddddkdddk.kkdm
.lmmkdddddkkkkkk.kkke
lmmkddkdddkkkkkk..kde
lmmkdkkkddkkk......kdh
lmHHlkkk.lkkk.......hh
.HHHlkk...lk.........hh
HHH.lk...............hh
.HH.lm................hh
..HHH................hhhhb
# strike2 4 35 | at -20 -42 | flame back 3 | skull U -3 -29 | core 0 2 -16 | arc sliver 7.5 -17 33 30 -105 8.5 0
W
ki
.ki
..ki
...ki
....ki
.....ki
......ki
.......ki
........ki
.........ki
..........ki
...........kihb
............hhh
............hhd
.............ddd
.............ddd
..............ddm
..............dddm
...............dddm
...............kdddm
................kdddml
.................kdddmlkkk
................lmkdddmkkk
...............lmmmkkkkkkk
...............lmmmkddkkkkk
..............lmmmmkddkkkkk
..............lmmmddkdkkkk
..............lmkmddkdkkkk
.............lmmkdddkddkmm
.............lmmkdddkddddmm
.............lmmkddddkddldmm
............lmmmkddddkdddldmm
............lmmkdddddkddddldmm
............lmmkdddddkdddddldm
............lmmkddddddkddddklke
............lmmkddddddkkkkkkkde
............lmmkddkddddkkkkkkkdh
............lHHldkkkddkkk.....hh
...........HHHklkkkk.lkkk......hh
..........HHH...lkk...lk.......hh
...........HH...lk..............hh
............HHH................hhhhb
# strike2 5 110 | at -26 -29 | flame up 2 | skull L -3 -26 | core 0 2 -14
Wi
.kii
..kkii
....kkii
......kkii
........kkii
..........kkii
............kkii.hb
..............kkhhh
................hhd
.................kdm....llll
..................ddmmmmmmmmlkkk
..................kddddddddmmkkk
...................kkkkkkkkmmkkk
....................lmmmmmmmkkkk
...................lmmmmmkmdkkkk
..................lmmmkmmkddkkkk
..................lmmmkmmkddkkm
.................lmmmkmmdkddkkmm
.................lmmmkmddkddkkdmm
................lmmmmkddddkddkddmmm
................lmmmkmddddkddkkkddmm
................lmmmkdddddkdddkkkkdm
...............lmmmmkdddddkdddk..kkke
...............lmmmkddkdddkkkkkk..kdde
...............lmmmkdkkkddkkkkkk...khh
...............lmmHHlkkk.lkkk.......hhh
...............lmHH.lkk...lk.........hh
.................HH..l................hh
..................HHH................hhhhb
# strike2 6 60 | at -16 -19 | flame up 3 | skull L -6 -25 | core 0 0 -13
.........................................W
.............llll.....................iii
...........llmmmmlk................iiikkk
.........llmmmmmmmkk............iiikkk
.......lldmmmmmdddmm.........iiikkk
......lmmdmmmmmkkdddmmmhb.iiikkk
.....lmmdmmmkmmkkkkdddhhhikkk
.....lmmdmmmkddkkkkkkkhhkk
....lmmdmmmdkddkkmm
...lmmmdmmdkdddkkdmm
...lmmdmmddkddkkkddmmm
..lmmmdmmddkddkkkkkddmm
..lmmdmmdddkddkkkkkkkdm
.lmmmdmdddkdddkkkk..kkk
.lmmdmmdddkkkkkkkk..kke
.lmmmmddddkkkkkk....khe
lm.lmmkddkkkHHk.....hhh
l..lmk..lkkkH........h
...lm....lkHH........hh
..........HHHHH.....hhhhb
# up 0 60 | at -17 -15 | flame lean 0 | skull L -3 -21 | core 0 2 -11
............lllllll
..........llmmmmmmmm
........llmmdmmmmdddm
......llmmmdmmmmmkdddm
.....lmmmmdmmmkmkkkdddm
....lmmmmdmmmkdkkkkkdddm
....lmmmmdmmdkdkkkmkkkddmmhb
...lmmmmdmddkdkkkdmmmmkkkhhhii
...lmmmdmdddkdkkkddddddk.hhkkkiiii
..lmmmdmdddkddkkkdddkkkk......kkkkiiii
.lmmmdmmddkddkkkkkkk.kk...........kkkkiiii
.lmmmmmdddkkkkkkkkkk.hh...............kkkkiiW
lm.lmmmddkkkkkkkkkkk.hh...................kk
...lmm..lkkkHHHk.....h
...lm....lkHH........hh
..........HHHHH.....hhhhb
# up 1 60 | at -18 -13 | flame back 1 | skull U -4 -21 | core 0 1 -9
..........lllllllll
........llmmdmmmmmmmm
.......lmmmdmmmmmmdddm
......lmmmdmmmkmmmkdddm
.....lmmmdmmmkddkkkkkddm
....lmmmmdmmdkddkkkmmkddmm
...lmmmmdmmdkddkkkddddkdddmmhb
...lmmmdmmdkdddkkkdddddkkkkhhhiiiiiiiiiiiiiiiiiW
..lmmmdmmdkdddkkkkddkkkde..hhkkkkkkkkkkkkkkkkkk
.lmmmdmmddkdddkkkkkkk.hhe
.lmmmmmddkkkkkkkkkkkk.hh
lm.lmmmkkkkkkkkkk.....hh
...lmm...kkkHH........hh
...........HHHHH.....hhhhb
# up 2 70 | at -12 -22 | flame tail 0 | skull U -5 -30 | core 0 1 -17 | arc full 0 -20 32 15 -112 10 0
.........llll
........lmmmmlkk
.......lmmmmmmkk
.......lmmmmkkkkk
......lmmmmkkkkkk
......lmmkdkkkkkk
.....lmmmkdkkdkkk
....lmmmmkkkkdkk
....lmkmkdkkkmdk
...lmmkmkdkkdmmk
...lmkmdkkkkddmm
..lmmkmdkkkkkddm
..lmmkddkkkkkkdmm
.lmmkmdkdkkkkkkdmm
.lmmkdkkkkkkkkkkdm
.lmmkdkkkkkkk..kkk
lmmkddkk.kkkk..kke
lmmkkdkkkkkk...khe
l.lm..lkHHk....hhh
..ll...lHH.....hhh
...l..HHH......hh
.......HH.......hh
........HHH......hhb
+ -14 -50
.W
ki
.ki
.ki
..ki
..ki
...ki
...ki
....ki
....ki
.....ki
.....ki
......ki
......ki
.......ki
.......ki
........ki
.........hb
........hhh
........hhk
........dd
........dd
.......mdd
.......ddd
.......ddd
.......kddm
........kddm
.........kddm
..........kddm
...........ddd
...........kddd
............kk
# up 3 35 | at -23 -42 | flame tail 1 | skull U -5 -30 | core 0 1 -17 | arc thin 0 -20 32 -20 -142 8.5 0
W
.i
.ki
..ki
...ki
....ki
.....ki
......ki
.......ki
........ki
.........ki
..........ki
...........kihb
............hhh
............hhdm
.............kdd
..............ddm
..............kddm
...............kddm
................kddm
.................kddmmll
..................kdddmmlkk
...................kdddmmkk
..................lmkkkdkkkk
..................lmmmdkkkkk
..................lmkmdkkkkk
.................lmmkddkkkkk
.................lmmkddkkkk
................lmkmkddkkkk
................lmkmkddkkmk
...............lmmkmdkdkkmm
...............lmkmddkddkdm
...............lmkmddkddkdmm
..............lmmkdddkddkkdmm
..............lmmkdddkkkkkkdm
..............lmkmdddkkkkkkkk
.............lmmkkkddkkk..kke
.............lmmkkkklkk...khe
.............l..lkkHHlk...hhh
................lkkHH.l...hhh
.................lHH......hh
..................HH.......hh
...................HHH......hhb
# up 4 35 | at -30 -30 | flame back 2 | skull U -5 -29 | core 0 1 -16 | arc sliver 0 -20 32 -35 -155 8.5 0
W
.iii
.kkkiii
....kkkiii
.......kkkiii
..........kkkiii..hb
.............kkkihhh
................khhdm
...................kdm
....................kdmmmm.llll
.....................kddddmmmmmlkk
......................kkkdddddmmkk
.........................kkkkkdkkkk
........................lmmmmddkkkk
........................lmmkdddkkkk
.......................lmmmkdddkkkk
.......................lmmmkdddkkk
.......................lmkmdkddkkk
......................lmmkddkddkkm
......................lmmkddkdddkmm
......................lmmkddkdddkdmm
......................lmmkddkddddddmm
.....................lmmkddddkdddkkdm
.....................lmmkddddkkkkkkkk
.....................lmmkdkddkkkkkkke
.....................lmmkdkkddkk..he
.....................lmmkkkkklkk..hh
.....................l..lkkk..lk..hh
........................lkk.......h
.........................lH.......hh
..........................HHH....hhhhb
# up 5 110 | at -31 -20 | flame lean 3 | skull U -5 -28 | core 0 1 -15
............................llll
...................hb.....mmmmmml
Wiiiiiiiiiiiiiiiiihhhm...mmddddmmkk
.kkkkkkkkkkkkkkkkkhhkdmmmddddkkmmkk
.....................kdddkkkkmmmkkk
......................kkkmmkmmkkkkk
......................lmmmmkmdkkkkk
.....................lmmmkmkddkkkk
.....................lmmmkmkddkkmm
....................lmmmkmdkddkkdm
....................lmmmkmdkddkkdmm
...................lmmmkmddkddkkkdmm
...................lmmmkmddkddkkkkdmm
...................lmmkmdddkddkk.kkdm
...................lmmkmdddkkkkk..kkk
..................lmmkmddddkkkkk..kke
..................lmmkmkddkkkkk...khe
..................l..lmk.lkkk.....hhh
.....................lm...lk.......h
.....................l....HH.......hh
.........................HHHHH....hhhhb
# up 6 60 | at -15 -18 | flame up 0 | skull L -7 -26 | core 0 -1 -13
...........llll
.........llmmmmlkk
.......llmmmmmmmkk
......lmdmmmmdddmk
.....lmmdmmmmkdddm
....lmmdmmmkmdkddd
....lmmdmmmkddkkddd
...lmmdmmmdkddkkkdd
..lmmmdmmdkdddkkddhb
..lmmdmmddkddkkkdhhh
.lmmmdmmddkddkkkkhhkii
.lmmdmmdddkddkkkkkkkkkii
.lmmdmdddkdddkkkk.kkk.kkii
.lmdmmdddkkkkkkkk.kke...kkii
lmmmmddddkkkkkk...khe.....kkii
lmmmmmddkkkHHk....hhh.......kkii
l.lmm..lkkkH.......h..........kkii
..lm....lkHH.......hh...........kkiW
.........HHHHH....hhhhb...........k
# down 0 60 | at -20 -46 | flame up 1 | skull L 0 -31 | core 0 4 -18
.........W
.........ki
.........ki
.........ki
..........ki
..........ki
..........ki
...........ki
...........ki
...........ki
............ki
............ki
............ki
.............ki
.............ki
.............ki
..............ki
..............khb
........l.....hhh
.......lml....hh
......lmmml...dd
.....lmmkkmllldd
...llmmmmmkkddddlll
lllmmmmmmdddkkddmmmlldd
.lmmmmmmddddddkddddmmdddd
...lmmdddddddddkkkddddddddd
....lddkkkddddddddkkkdddkkkdd
....ldddddkkkkkkddddddddkkkkkd
....lmkdddddddddkkkdddddkkkkkkd
.....lmkkkdddddddddddmmmkkk.kkkhh
.........kkkdkkkkkkdkddmmmmmm.Hhh
............kkkkkkkkkdddddddm..k
..............l.....kkdddkkkk
.....................kkkkkke
......................kkkkhe
......................kkkhh
....................Hkkkkhh
.................HHHHHkk.hhh
...............HHHHHH......b
...............H
# down 1 60 | at -17 -41 | flame up 2 | skull D 1 -33 | core 0 5 -19
............................................W
...........................................i
..........................................ik
.........................................ik
........................................ik
.......................................ik
......................................ik
.....................................ik
....................................ik
........l..........................ik
........ll........................ik
.......lmm.......................ik
..ll...lkmm.....................ik
..lmlllmmkm..................hhbk
...lmmmmmmkl...............mhhhh
...lmddmmmdkll...........mmdhhh
...lmddddddkddll.......mmddkk
..lmmmkdddddkdddll.d.mmdddk
llmmmmdkkddddkdddmlmmdddkk
.lmmmmdddkkddddddmmdddkk
...lmddddddkkdddddddkkdk
....lddddddddkkddkkkddkkk
......lddddddddkddddddkkk
.......lddddddddddmmmmmmmmm
........lddddkkkdkddddddddm
..........lkkkkkkkdddddddkk
...........lkkk..kkddkkkde
..................kkkkkkhe
...................kkkkhh
...................Hkkkhh
................HHHHHkkhhh
..............HHHHHH.....b
..............H
# down 2 70 | at -14 -37 | flame tall 0 | skull D 3 -33 | core 0 6 -19 | arc full 3 -19 32 -28 100 10 99
...l.....l
...ll...lm
...lm...lmm
...lml.lmmm
...lmmldmmm
...lmmddmmm
...lmmdddkdk
lllmmmddddkk
.lmmmmddddkdk
.lmmmmdddddkd
..lddddkdddkdl
..ldddddkdddkdl
...ldddddkddkddl
...lddddddkddkddl
....lddddddkdkddddd
.....ldddddkddddddddd
......ldddddkddddddddk
.......ldddddkddddddkkk
........lddddddddddkmmmm
......H..lddddddmmmddddm
....HHHHHHlkkkdkdddddddd
....H..HHHkkkkkkdddddkdk
.........Hkkkkkkkdkk..kh
..........kkkkkkkk....hh
...........kkkk.......hhh
.......................hhh
.........................b
+ -2 -21
....mmm
.
....k..m
.....dd
.....k..m
.
.......ddm
.......ddk
......mdd
.....mddk
.....ddk
....hbk
...hhh
...hh
...ki
...ki
...ki
..ki
..ki
..ki
..ki
..ki
..ki
.ki
.ki
.ki
.ki
.ki
.ki
ki
.W
# down 3 35 | at -16 -38 | flame tall 1 | skull D 3 -33 | core 0 6 -19 | arc thin 3 -19 32 0 135 8.5 99
........l
........ll
........lm
...l....lmm
...ll...lmm
...lml..lmmm
...lmmllmmmm
....lmddmkmdd
....lmdddmkdd
....lmdddddkdl
llllmmmddddkddl
lmmmmmmdddddkddl
.lmmmmmdkddddkddl
..lddddddkddddkddl
...lddddddkdddkdddl
....lddddddkdddkddddd
....llddddddkkddddddddd
......ddddddddkddddddddk
........lddddddkddddddkkk
.........ldddddddddddkkkk
..........ldddddddmmmmmmmm
........H..lkkkkdkdddddddm
......HHHHHHkkkkkkddddddkk
......H..HHHkkkkkkkddkkdde
...........kkkkkkkkk...khe
.............kkkk......hhh
.......................hhh
........................hhh
..........................b
+ -17 -21
..................mmm
.
.
...................dd
.................md.k
.................dd
.................ddd
.................ddd
................mddk
..............mmddk
.............hbdkk
............hhhk
...........khh
..........ki
.........ki
........ki
.......ki
......ki
.....ki
....ki
...ki
..ki
.ki
ki
W
# down 4 35 | at -17 -37 | flame tall 2 | skull D 3 -33 | core 0 6 -19 | arc sliver 3 -19 32 20 150 8.5 99
.......l
.......ll
.......lml
.......lmm
..ll...lmml
..lmll.lmmdl
...lmmlmmkddl
...lmddmmmkddl
....lddddmdkddl
....lmddddddkddl
....lmdddddddkddl
llllmmmddddddkdddl
lmmmmmmdkdddddkdddl
.lmmmmmddkkddddkdddl
..lddddddddkddddkddddd
...lddddddddkkdddddddddd
....ldddddddddkdddddddddk
......dddddddddkkddddddkkk
........ddddddddddddddkkkk
..........dddddddddmmmkkk
............lkkkkdkddmmmmmm
.............lkkkkkdddddddm
..........H.....kkkkdddkkkk
........HHHHHHkkkkkkkk..kke
........H...HHkkkkkk....he
...............kkk......hh
........................hh
........................hhh
..........................b
+ -24 -21
.........................mmm
........................m
...........................k
.......................m..k
......................md
.....................mdd
....................mdd
...................mdd
.................hbdk
................hhhk
..............iihh
............iikk
..........iikk
........iikk
......iikk
....iikk
..iikk
Wikk
.k
# down 5 110 | at -18 -35 | flame tall 3 | skull D 2 -32 | core 0 5 -18
.........l
...l.....ll
...ll....lm
...lml..lmm
...lmml.lmmm
....lmdlmkmm
....lmdddmkdl
....lmddddmkdl
llllmmmdddddkdl
lmmmmmmddddddkdl
.lmmmmmdkddddkddll
..lddddddkddddkdddl
...lddddddkkdddkdddld
....ldddddddkdddkddddd
....lddddddddkdddddddddd
......ldddddddkkddddddddk
.......lddddddddkddddddkkk
........lddddddddddddddkkk
.........ldddddddddmmdkkkk
...........ddkkkkdkdmmmmk
.............lkkkkkddddmmmm
..............l...kkddddddm
..................kkkkkkkkk
............H.Hkkkkkk...kke
..........HHHHHHkkkk....he
..........H...Hkkkkk....hh
........................hh
........................hhh
..........................b
+ -26 -20
..........................mmm
.........................m
........................m...k
.......................m..kk
.....................mmddk
..................hbmddd
...............iihhhkkkk
...........iiiikkhh
.......iiiikkkk
...iiiikkkk
Wiikkkk
.kk
# down 6 60 | at -27 -34 | flame tall 0 | skull L 0 -28 | core 0 3 -16
................l
................l
................ll
..........l....lmm
..........ll...lmmm
..........lml..lmmm
..........lmmllmmmm
..........lmkddmmmdl
..........lmmkddmmdkl
.......lllmmmkddddddkl
........lmmmmdkddddddkl
........lmmmmddkdddddkdll
.........ldddddkddddddkddl
Wii......lddddddkdddddkdddld............hh
.kkiiii...lddddddkkddddkddddddd.......dHhh
...kkkkiiiiddddddddkkdddmmmdddddddddddkkk
.......kkkkiiiidddhbdmmmdddddddkkkkkkkkk
...........kkkkiihhhmddddkkddddkkkkkkkk
..............lkkhhdddkkkkddddkkk
...............lkddkkkdddddmddkkk
.................kkdkkkkkdkmmmkk
...................kkkkkkkkddmm
.....................l....kkddmm
..........................kkkddmm
..........................kkkkkdmm
..........................kkk.kkdm
.........................kkkk..kkk
........................kkkkk..kke
.......................HHkk....khe
.....................HHHHk.....hhh
....................HHHH.......hhh
...................HH...........hhh
...................H..............b
# hurt 0 80 | at -19 -41 | flame past 0 | skull B -14 -31 | core 0 -6 -16
...............................W
..............................ki
.............................ki
.............................ki
............................ki
............................ki
...........................ki
...........................ki
..........................ki
..........................ki
.........................ki
.........................ki
........................ki
........................ki
.......................ki
.......................ki
......................khb
.hh...................hhhmmmml
Hhh.................mmhhmmmmml
.kkd...............mddkmmmmml
.kkkd..........mmmmddkdddddml
..kkkd......mmmmmddkkdddddkkmmmmml
...kkkdddmmmmddddkkdddkkkkmmmmmml
....kkkkkddddddkkdkkkkddddmmmml
.....kkkkkkkkkkkkkdddddddddddl
........kkkdddkkkdddddddkkkdddl
.........ddddddkkddkkkkkdkkkmmml
..........dddddkkkkmmmmmkkkmmmml
...........ddddmmmdddddmk
...........dddkddddddddkddh
............dkkdddddkk.kdhhhh
.............dkkdkkkkk....hhh.b
...............kkkkkkkkk...hhhh
..................kkkkkkk
.....................kkkk
......................kkHH
........................HHH
.........................HH.H
.........................HHHH
# hurt 1 100 | at -21 -31 | flame past 1 | skull B -16 -28 | core 0 -8 -13
.......................................iW
.....................................iik
...................................iikk
.................................iikk
...............................iikk
.............................iikk
...........................iikk
.......................hbiikk
.....................mhhhkk
....................mdhhk
..................mmdkk..mmmmmmml
................mmddk..mmmmmmmmml
...............mdddkmmmmmmmmmmml
.hh.........mmmddkkmmmddddkkkdl
Hhh......mmmmmddkmmmddkkkkddddmmm
.kkd.....mmmdddkddkkkkdddddddmmmmml
..kkddddddddddkkkkddddddddddmmmmm
...kkkkkkkkkkkkkkkddddmmmddhdl
....kkkkkkkddddkkkddddddmdhhhlb
..........ddddddkkddddddmdkhhhh
...........ddddddkdddddkkkkmmml
............ddddkddddd
.............ddkkddddkkkk
...............dkkdkkkkkkkk
.................kkkkkkkkkHHHH
.........................kkHHH.H
............................HHHH
# hurt 2 110 | at -30 -14 | flame lean 2 | skull D -7 -22 | core 0 -2 -9
.........................llll
........................mmmmml........hh
......................mmdddmdddd.....Hhh
.....................mdddkkmkkkkdd..dkk
....................mdddkmmkkkkkkkddkk
...................mddkkkmmmkdkkkkkkk
...................ddkmmkmmdkdddddkk
..................dddmmkmmdddkdddlkk
..................ddmmmkmdddddkddklll
..................hbmmmkdddddddkdkkk
...............iihhhmmmkdddddddkddkhh
...........iiiikkhhmmmkkkdddkkkkkkkhh
.......iiiikkkk...lmmmkkkkkkkkkkkkklh
...iiiikkkk........lmmkkHHHkkk......hh
Wiikkkk.............Hl.............hhhhb
.kk
# dash 0 25 | at -25 -16 | flame back 0 | skull L 4 -21 | core 0 6 -12
.................lllllllll...dd
.......llllllllllmmmmmmmmmllllllll
.......lmmmkkkkkkkkkkkmmmmmmmmmmmml
.........lmmmmmmmmmmddddmmmdddmmmmm
........lmdddddddddddddmddddkkdkkkk
......llmmdddkkkkkkkkmmddkkkdkkkkkk
....llmmmmmmkkkkkdddmddkkddkkkkkk
............kkkkkkkhbdkkkkkkkkkk
..............iiiihhhkkkkkkkkm
........iiiiiikkkkhhkkkkkkkddmmm
..iiiiiikkkkkk....kkkkk...kkkddm
Wikkkkkk.......kkkkkkk......kkkk
.k..........HHHHkkkkk.......hhe
...........HHHHHk...........hh
............HH.............hhh
.............HHH............hh
.............................hhb
# dash 1 45 | at -27 -15 | flame dart 0 | skull L 9 -17 | core 0 9 -11
...................................d
..lllllllllllllllllllllllllllllllllllll
...lmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmml
.....lddkkkkkkkkkkkkkkkkkddddddddddddddk
.llllkkkddddddddddddddddddddddmmmmddddkk
........hldkkkkkkkkkkkkkkkkmmmddddddkkk
.......hhlkkkkkkkkkddddmmmmdddddkkkkk
.......b..HHHHkkkkkhbmmddddkkkkkkkk
WiiiiiiiiHHHHHHkkkhhhkkkkkkk
.kkkkkkkHHkkkkkkkkhhk
........H
# dash 2 50 | at -29 -15 | flame dart 1 | skull L 9 -17 | core 0 9 -11
.....................................d
................lllllllllllllllllllllllll
...lllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmml
......lmmmmmmmmmmmdkkkkkkkkddddddddddddddk
llllllkkkmkkkkkkkkkdddddddddddddmmmmddddkk
.........hlddkkkkkkkkkkkkkkkkmmmddddddkkk
........hhlkkkkkkkkkkddddmmmmdddddkkkkk
........b...HHHHkkkkkhbmmddddkkkkkkkk
..WiiiiiiiiHHHHHHkkkhhhkkkkkkk
...kkkkkkkHHkkkkkkkkhhk
..........H
# dash 3 60 | at -24 -18 | flame back 3 | skull L 4 -22 | core 0 5 -14
..............llllllllll....d
......llllllllmmmmmmmmmmllllllll
......lmmmmmmmmmkkkkkkmmmmmmmmmml
........mmkkkkkkmddddddmmdddmmmmm
..........ldddddddddddmdddkkddkkk
..........ldddddddddkmdddkddkkkkk
.........lmmdkkkkkkkmddkkddkkkkk
........lmmmmddddddmdkkdddkkkkk
..............lkkkhbkddkkkkkkmm
..............lkkhhhdkkkkkkkddmmm
...........iiilkkhh.kkkkkkkkkdddm
.......iiiikkkk.....kkkkk...kkkkk
...iiiikkkk........kkkkk.......kke
Wiikkkk..........Hkkkkk........khe
.kk............HHHHkk...........hh
..............HHHH..............hh
...............HH...............hh
................HHH..............hh
................................hhhhb
# kneel 0 80 | at -16 -18 | flame up 0 | skull L -4 -23 | core 0 2 -12
...........................b
...........................h
..............llll.........h
...........lllmmmml.......hb
.........llmmmmmmmmmm...mhhhe
.......lldmmmmmmddddmmmmdhhi
......lmmdmmmkmmkkkdddddk.ki
.....lmmdmmmmkmkkkkkkkkk..ki
....lmmdmmmmkddkkkkkk.....ki
...lmmmdmmmdkdkkkmmmm.....ki
...lmmdmmmdkddkkkdddmmmm..ki
..lmmdmmmddkddkkkddddddm..ki
..lmmdmmddkddkkkkkkkkkkk..ki
.lmmdmmdddkddkkkkkk..kk...ki
.lmmmmmddkkkkkkkkkk..hh...ki
lmmmmmmddkkkkkkkkkk..hh...ki
lm.lmm..lkkkHHk......h....ki
...lm....lkH.........hh...ki
...........HHH......hhhhb.ki
# kneel 1 120 | at -16 -17 | flame up 2 | skull D -4 -22 | core 0 2 -9
...........................b
...........................h
...........................h
..............llll........hb
..........llllmmmmmm....mhhhe
.......lllmmmmmmddddmmmmdhhi
......lmmmmmmmmmkkkdddddk.ki
.....lmmmmkmmmkmmmkkkkkk..ki
....lmmmmkmmmmkdkkkmmmmm..ki
...lmmmmmkmdddkdkkkddddm..ki
...lmmmmkmdddkddkkdddddd..ki
..lmmmmmkddddkddkkddkkde..ki
..lmmmmkdddddkddkkk..he...ki
.lmmmmmkdddddkddkk...hh...ki
.lmmmmkkdddkkkkkkk...hh...ki
lm..lmkkkkkkkkkkkk...h....ki
....lmk.HHkkkkkkkk...hh...ki
.....H..............hhhhb.ki
# kneel 2 160 | at -16 -17 | flame up 3 | skull D -3 -21 | core 0 2 -9
...........................b
...........................h
...........................h
..............llll........hb
..........llllmmmmmm....mhhhe
.......lllmmmmmmddddmmmmdhhi
......lmmmmmmmmmkkkdddddk.ki
.....lmmmmkmmmkmmmkkkkkk..ki
....lmmmmkmmmmkdkkkmmmmm..ki
...lmmmmmkmdddkdkkkddddm..ki
...lmmmmkmdddkddkkdddddd..ki
..lmmmmmkddddkddkkddkkde..ki
..lmmmmkdddddkddkkk..he...ki
.lmmmmmkdddddkddkk...hh...ki
.lmmmmkkdddkkkkkkk...hh...ki
lm..lmkkkkkkkkkkkk...h....ki
....lmk.HHkkkkkkkk...hh...ki
.....H..............hhhhb.ki
# kneel 3 120 | at -17 -17 | flame up 4 | skull L -4 -21 | core 1 2 -9
............................b
............................h
............................h
...............llll........hb
...........llllmmmmmm....mhhhe
........lllmmmmmmddddmmmmdhhi
.......lmmmmmmmmmkkkdddddk.ki
......lmmmmkmmmkmmmkkkkkk..ki
.....lmmmmkmmmmkdkkkmmmmm..ki
....lmmmmmkmdddkdkkkddddm..ki
...lmmmmmkmdddkddkkdddddd..ki
..lmmmmmmkddddkddkkddkkde..ki
.lmmmmmmkdddddkddkkk..he...ki
.lmmmmmmkdddddkddkk...hh...ki
lmm.lmmkkdddkkkkkkk...hh...ki
....lmkkkkkkkkkkkkk...h....ki
.....lkH.HHkkkkkkkk...hh...ki
......H..............hhhhb.ki
# kneel 4 180 | at -18 -17 | flame tall 1 | skull O -5 -22 | core 1 2 -9
.............................b
.............................h
.............................h
................llll........hb
............llllmmmmmm....mhhhe
.........lllmmmmmmddddmmmmdhhi
.......llmmmmmmmmmkkkdddddk.ki
......lmmmmmkmmmkmmmkkkkkk..ki
.....lmmmmmkmmmmkdkkkmmmmm..ki
....lmmmmmmkmdddkdkkkddddm..ki
...lmmmmmmkddddkddkkdddddd..ki
..lmmmmmmmkddddkddkkddkkde..ki
.lmmmmmmmkdddddkddkkk..he...ki
lmmmmmmmkkdddddkddkk...hh...ki
.....lmkkkdddkkkkkkk...hh...ki
.....lkkkkkkkkkkkkkk...h....ki
.......HH.HHkkkkkkkk...hh...ki
.......H..............hhhhb.ki
# dead 0 90 | at -18 -27 | flame past 2 | skull B -13 -29 | core 0 -5 -14
........................................iW
......................................iik
....................................iikk
..................................iikk
................................iikk
..............................iikk
............................iikk
.......................hb.iikk
.hh...................hhhikk
Hhh.................mmhh.k
.kkd.....lllllkk...mddk
..kkdddddddmmmmmmmmddk
...kkkkkkkkddddddddkk
....kkkkkkkkkkkkkkk
.......lmmmdkdddlk
.......lmkmddkdddl
......lmmkdddkddddll
......lmmkddddkdddddlllll
......lmmkdddddkddddkmmm
......lmmdkdddddkddddkmmm
......lmmdkdddddkddddkddm
.......lmdkdddddkkkkkkkkk
.......lmkkkdddkkkkkkkkke
.......lmkkkkkkkkkkkk..hh
........lmk...kkkkk....hh
........lm...HHHH.......h
..............HH........hh
...............HHH.....hhhhb
# dead 1 110 | at -14 -14 | flame lean 1 | skull U -7 -22 | core 0 -1 -11
..........llll
.......lllmmmmld
.....llmmmmmmmddd
....lmmmmmdddmkkkd
...lmmmkmmdddmkkkk
...lmmmkmmkddmkkkkd
..lmmmkmmdkdddkkkkkd
..lmmmkmddkdddkk.kkk
.lmmmmkdddkkddkm.kkk
.lmmmmkdddkdkdmmm.kk
.lmmmkddddkdddhbmmkk
lmmmmkdddkkkkhhhdmkhh
l..lmkkkkkkkkhhkkdHhh.e
...lmkHhkkkhhhddkkdkhheiiiiiiiiiiiiiiiiiW
.....H.b.HHhhkdddkkk...kkkkkkkkkkkkkkkkk
# dead 2 260 | at -15 -12 | flame small 0 | skull D -3 -20 | core 0 2 -8
.............lllll
..........llllmmmml
.......lllmmmmmmmmm
......lmmkmmmmmdddmk
.....lmmkmmmmkmkdddk
....lmmmkmmmmkkkkddm
...lmmmkmmmdkdkkkkddm
..lmmmkmmmddkdkkmmddd
.lmmmmkmmdddkdkkdmddd
.lmmmkmmddkkkkkkddddd
lm.lmmmkkkkkkkkkkkdhb..e
...lmmHHhkkkhhhddkhhhhheiiiiiiiiiiiiiiiiiW
......H.b.HHhhkdddhhk...kkkkkkkkkkkkkkkkk
# dead 3 90 | at -16 -11 | flame small 1 | skull D 5 -14 | core 0 6 -6
....................dd
.............llllllddd
..........lllmmmmmmlllll
.......lllmmmkmmmmmmmmmml
.....llmmmmkkmmmdddddmmmm
....lmmmmkkmmddddkkkkdddm
...lmmmkkmddddkkkdkkkkkddm
..lmmkkmdddkkkdddkkkkkkkddm
.lmmkmmddkkkkkkdkkkk....kddm
lm.lmmkkkkkkkkkkkkk.....ekdhb
...lmkhhHkkkhddkkkk.......hhhiiiiiiiiiiiiiW
.....Hb..Hhhkdddkkk.......hhkkkkkkkkkkkkkk
# dead 4 220 | at -21 -8 | flame small 2 8 -7
..............................Wwww
..............................Wwwwwww
................llllllllllll.bwwwwwwwww
.............lllmmkkmmmmmmmmlbwwkkkwwwwww
...........llmmkkkdddddddddddsbwkkykwwwwww
..........lmmkkdddddkkkkkkoyddsbbkkssbbwww
hhhhh..lllkkkkkkkkkkdddddddoddkssbbbkkk.sbw
bHHHlllmkkmmddddddddddddmmmdhbkhhsssssiiiswiiiiiiiiW
.H..lmmmmkkkkkkkkkkkkkkkkdddhhk...kkkkkkkkskkkkkkkk
# dead 5 260 | at -21 -9
............................r
...........................ro.Wwww
...........................oyoWwwwwww
.............................bwwwwwwwww
................llllllllllll.bwwkkkwwwwww
.............lllmmkkmmmmmmmmlsbwkkykwwwwww
..........lllkkkkkddkkkkkkrdddsbbkkssbbwww
hhhhh..lllkkkkkkkkkkddddddddddkssbbbkkk.sbw
bHHHlllmkkmmddddddddddddmmmdhbkhhsssssiiiswiiiiiiiiW
.H..lmmmmkkkkkkkkkkkkkkkkdddhhk...kkkkkkkkskkkkkkkk
# dead 6 400 | at -21 -15
.............................e
............................e
............................e
.............................e
.
............................s
.
..............................Wwww
..............................Wwwwwww
.............................bwwwwwwwww
................llllllllllll.bwwkkkwwwwww
.............lllmmkkmmmmmmmmlsbwkkkkwwwwww
..........lllkkkkkddkkkkkkddddsbbkkssbbwww
hhhhh..lllkkkkkkkkkkddddddddddkssbbbkkk.sbw
bHHHlllmkkmmddddddddddddmmmdhbkhhsssssiiiswiiiiiiiiW
.H..lmmmmkkkkkkkkkkkkkkkkdddhhk...kkkkkkkkskkkkkkkk
# wall 0 140 | at -25 -32 | flame tall 1 | skull -L -15 -27 | core 0 -6 -15
..............................l
.........................l...ll
.........................l...ml
........................lml.lml
........................mmmldml
........................dmkddml
.......................dddkddmmll
.......................ddkdddmmml
......................dddkdddkdml
......................ddkdddkddml
.....................dddkdddkddml
.....................kdkdddkdddml
.....................kdkddkddddml
.....................kkdddkddddl
....................dddddddddddl
................mmmmmmdddkdddddlH
...............mdddddddddkkddddHH
..............mdkkkkkkdddkkkddkkH
............bhdk..kkkddddkkkkkk
............hhh...kkkdmdddkkk
............ihh....kmmmkdd
...........ik.....mmmddkk
..........ik....mmmdddkkkk
.........ik.....mddkkkkkkk
........ik......kkkk..kkk
.......ik........ekk..kkk.......H
......ik..........eh..kkkkkkkHH.H
.....ik...........hhh.kkkkkkHHHHH
....ik.............hh.kkkkkkkHHHH
...ik..............hh...........H
..ik...............b
.ik
W
# wall 1 140 | at -25 -32 | flame tall 3 | skull -L -15 -27 | core 0 -6 -15
.........................l
.........................l....l
........................lml..ll
........................mml.lml
........................mmmldml
........................dmkddml.l
.......................dddkddmmll
.......................ddkdddmdml
......................dddkdddkdml
......................ddkdddkddml
.....................dddkdddkddml
.....................kdkdddkdddml
.....................kdkddkddddml
.....................kkdddkddddl
....................dddddddddddl
................mmmmmmdddkdddddlH
...............mdddddddddkkddddHH
..............mdkkkkkkdddkkkddkkH
............bhdk..kkkddddkkkkkk
............hhh...kkkdmdddkkk
............ihh....kmmmkdd
...........ik.....mmmddkk
..........ik....mmmdddkkkk
.........ik.....mddkkkkkkk
........ik......kkkk..kkk
.......ik........ekk..kkk.......H
......ik..........eh..kkkkkkkHH.H
.....ik...........hhh.kkkkkkHHHHH
....ik.............hh.kkkkkkkHHHH
...ik..............hh...........H
..ik...............b
.ik
W
'''

# ---------- putting a picture together
def flames(t): return {(k, int(i)): (grid(b), int(x), int(y)) for h, b in (s.split('\n', 1) for s in t.strip().split('# ')[1:]) for k, i, x, y in [h.split()]}
FL = (flames(FLAME), flames(HOT))
def read():
    m = {}
    for s in ('\n' + MOVES.strip('\n')).split('\n# ')[1:]:
        h, b = s.split('\n', 1); q = [x.split() for x in h.split(' | ')]; p = {x[0]: x[1:] for x in q[1:]}; b, *o = b.split('\n+ '); p['body'] = grid(b); p['ms'] = int(q[0][2])
        if o: xy, t = o[0].split('\n', 1); p['over'] = (grid(t), *map(int, xy.split()))
        m.setdefault(q[0][0], []).append(p)
    # with his wings open: the body of the high point of the jump, and the cloak spread out behind it. The hem flutters, the body does not
    base = m['jump'][3]; m['glide'] = [dict(base, wings=[k], ms=ms) for k, ms in ((0, 70), (1, 80), (2, 80), (1, 80))]; m['glide'][0]['ms'] = 70
    return m
def wings(k):                                               # near wing back and up, far wing forward and darker. Ribs run from the shoulder, the hem hangs between them
    im = Image.new('L', (W * 1, H)); d = ImageDraw.Draw(im); X, Y = OX, OY; g = np.full((H, W), '.', '<U1'); f = (0, 1.6, -1.2)[k]
    def cloth(root, tips, c, rim, rib, sag):
        rx, ry = root; pts = [(X + rx, Y + ry), (X + tips[0][0], Y + tips[0][1])]
        for i in range(len(tips) - 1):
            (a, b), (e, h) = tips[i], tips[i + 1]; pts += [(X + (a + e) / 2 * .93 + rx * .07, Y + (b + h) / 2 - sag + f * (1 if i % 2 else -1)), (X + e, Y + h)]
        im.paste(0, (0, 0, W, H)); d.polygon(pts, fill=1); m = np.asarray(im) > 0; g[m] = c; lo = m & ~np.roll(m, -1, 0); g[lo] = rib
        for a, b in tips[:-1]: im.paste(0, (0, 0, W, H)); d.line([(X + rx, Y + ry), (X + a, Y + b)], fill=1); g[(np.asarray(im) > 0)] = rib
        im.paste(0, (0, 0, W, H)); d.line([(X + rx, Y + ry), (X + tips[0][0], Y + tips[0][1])], fill=1, width=1); g[np.asarray(im) > 0] = rim
    cloth((4, -20), ((31, -35 + f), (28, -24 + f), (20, -15), (8, -11)), 'k', 'm', 'd', 3); cloth((1, -21), ((-37, -38 - f), (-35, -24 - f), (-26, -13), (-14, -8), (-3, -8)), 'd', 'l', 'k', 3.4)
    return g
def lay(g, t, x, y): z = g[y + OY:y + OY + t.shape[0], x + OX:x + OX + t.shape[1]]; z[t != '.'] = t[t != '.']; return g
def arc(kind, cx, cy, R, a0, a1, th, low):                 # full: smear() itself, 70 ms. thin: its bright rim, the tail already broken. sliver: five chips, and after that nothing
    cx, cy, R, a0, a1, th, low = map(float, (cx, cy, R, a0, a1, th, low)); s = smear(W, H, (cx + OX, cy + OY), R, a0, a1, th); yy, xx = np.mgrid[0:H, 0:W] + .5; dx, dy = xx - cx - OX, (yy - cy - OY) * 1.1; r = np.hypot(dx, dy); u = (np.degrees(np.arctan2(dy, dx)) - a0) / (a1 - a0)
    if kind == 'thin': s[(u < .30) | (r < R - th * .62 * np.clip(u, 0, 1) ** .9) | ((u < .55) & ((u * 22).astype(int) % 3 == 0))] = '.'; s[s == 'W'] = 'i'; s[(s != '.') & (r > R - 1.7) & (u > .6)] = 'W'
    if kind == 'sliver':
        s[:] = '.'
        for a, b, off, wide, c in ((.22, .33, .3, 1.1, 'e'), (.40, .56, .8, 1.2, 'i'), (.62, .80, 1.4, 1.6, 'i'), (.70, .84, 5.2, 1.1, 'e'), (.86, .99, 2.6, 1.3, 'i')): s[(u > a) & (u < b) & (r > R + .5 - off - wide) & (r < R + .5 - off)] = c
    s[int(low) + OY + 1:] = '.'; return s
# ---------- one blow for every weapon. The picture has to end where the blow ends: reach and width are those of Assets/Data/Weapons, and PlayerCombat stretches its boxes by the same numbers
# hand and tip of the blade in every picture that shows a blow, in dots from his foot point
BLADE = {'strike': {2: (17, -14, 38, -9), 3: (20, -9, 37, 0), 4: (18, -5, 35, 0), 5: (16, -4, 33, 1), 6: (10, -7, 27, 0)},
         'strike2': {2: (15, -25, 23, -41), 3: (6.5, -31, 4, -50), 4: (-6.5, -29, -20, -42), 5: (-9, -21, -25, -29), 6: (8, -12, 25, -19)},
         'up': {2: (-5, -33, -13, -50), 3: (-9, -29, -23, -42), 4: (-9, -23.5, -30, -30), 5: (-12, -17.5, -30, -17.5), 6: (4, -9, 20, 0)},
         'down': {2: (2, -9, 0, 7), 3: (-4, -10, -17, 3), 4: (-7, -11, -24, -3), 5: (-8, -14, -25, -9), 6: (-9, -17, -26, -21)}}
MIDDLE = -16                                             # the height of the middle of his body: the boxes are stretched from there
def bare(p, n, i, line=None):                                       # the same picture with an empty hand
    x0, y0, x1, y1 = line or BLADE[n][i]; L = np.hypot(x1 - x0, y1 - y0)
    def out(b, x, y):
        b = b.copy(); yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]] + .5; xx, yy = xx + int(x) - x0, yy + int(y) - y0; u, v = (xx * (x1 - x0) + yy * (y1 - y0)) / L, (xx * (y1 - y0) - yy * (x1 - x0)) / L
        b[(u > 1.5) & (u < L + 4) & (abs(v) < 2.6) & np.isin(b, list('kiwWeI'))] = '.'; return b
    q = dict(p, body=out(p['body'], *p['at']))
    if 'over' in p: q['over'] = (out(p['over'][0], *p['over'][1:]), *p['over'][1:])
    return q
def shaft(hand, way, back, ahead):                       # a black spear, its edge lit from above, the head pale. It lies behind him
    g = np.full((H, W), '.', '<U1'); (x, y), (a, b) = hand, way; L = np.hypot(a, b); a, b = a / L, b / L
    for t in np.arange(-back, ahead, .4):
        head = t > ahead - 9; wide = min(2.4, .2 + (ahead - t) * .45) if head else .8
        for o in np.arange(-wide, wide + .1, .4):
            j, i = int(np.floor(y + b * t + a * o + OY)), int(np.floor(x + a * t - b * o + OX))
            if 0 <= j < H and 0 <= i < W: g[j, i] = ('i' if o < 0 else 'w') if head else ('k' if g[j, i] == '.' else g[j, i])
        j, i = int(np.floor(y + b * t - .9 * abs(a) + OY)), int(np.floor(x + a * t - .9 * abs(b) + OX))
        if not head and 0 <= j < H and 0 <= i < W: g[j, i] = 'i'
    return g
# the blade where no blow is drawn: found by its lit edge, the longest straight line of that colour. These few hide behind his cloak and were read off the picture
HIDDEN = {('jump', 1): (-9, -5.5, -14.5, 3), ('jump', 2): (-12, -9.5, -20.5, -1), ('jump', 3): (-16, -11.5, -26.5, -8.5), ('jump', 4): (-18, -16.5, -28.5, -16), ('dash', 1): (-17, -6, -27, -5.5), ('dash', 2): (-17, -6, -27.5, -5.5)}
def blade(p, n, i):
    if n == 'glide': n, i = 'jump', 3
    if (n, i) in HIDDEN: return HIDDEN[n, i]
    P = np.array([(a + int(x) + .5, b + int(y) + .5) for g, x, y in [(p['body'], *p['at'])] + ([p['over']] if 'over' in p else []) for b, a in zip(*np.nonzero(g == 'i'))]); best = None
    for a in range(len(P)):
        for b in range(a):
            d = P[a] - P[b]; L = np.hypot(*d)
            if L < 8: continue
            m = abs((P[:, 0] - P[b, 0]) * d[1] - (P[:, 1] - P[b, 1]) * d[0]) / L < 1.1
            if best is None or m.sum() > best[0]: best = (m.sum(), m, d / L, P[b])
    _, m, d, o = best; t = (P[m] - o) @ d; e = sorted((o + d * t.min(), o + d * t.max()), key=lambda q: np.hypot(q[0], q[1] + 14)); return (*e[0], *e[1])
def carried(m):                                          # the same life with another weapon in his hand
    out = {}
    for n, v in m.items():
        if n in BLADE: continue
        fists, spear = [], []
        for i, p in enumerate(v):
            l = blade(p, n, i); q = bare(p, n, i, l); fists.append(q); x, y, a, b = l; d = np.array((a - x, b - y)) / np.hypot(a - x, b - y)
            if n in ('idle', 'kneel') or (n, i) in (('hurt', 2), ('jump', 8)): way, back, ahead = (.06, -1), -y - .5, 46 + y        # upright beside him, its foot on the floor
            elif n in ('run', 'jump', 'dash', 'glide'): way, back, ahead = tuple(-d), 20, 34                                       # carried by the middle, the head in front
            else: way, back, ahead = tuple(d), 10, 34
            spear.append(dict(q, under=((x, y), way, back, ahead), dry=n in ('idle', 'run', 'kneel', 'dead') or (n, i) in (('jump', 0), ('jump', 7), ('jump', 8), ('hurt', 2))))
        out[n + '-cinder-fists'], out[n + '-lumen-spear'] = fists, spear
    return out
def armed(m, hot=0):
    def pose(n, i, ms, **k): p = bare(m[n][i], n, i) if k.pop('empty', 1) else dict(m[n][i]); p.pop('arc', None); p.update(ms=ms, **k); return p
    out = carried(m)
    T = {2: 70, 3: 35, 4: 35, 5: 110, 6: 60}; TIP = {'s': (7.5, -16, 33, -62, 48), 'u': (0, -20, 32, -148, -42), 'd': (3, -19, 32, 35, 145)}      # the wind round the head of a thrust
    for n in BLADE:
        up = n in ('up', 'down')
        # fists: his hand is empty, and what is seen of the blow stays close to it
        order = {'strike': (2, 2, 3, 5, 6), 'strike2': (3, 3, 4, 5, 6)}.get(n, (2, 2, 3, 5, 6)); src = 'strike' if n == 'strike2' else n
        out[n + '-cinder-fists'] = m[n][:2] + [pose(src, o, T[k], **({'arc': m[n if k < 5 else src][k]['arc']} if k < 5 else {}), stretch=(.9, .6) if up else (.6, .9)) for k, o in zip(T, order)]
        # spear: no cut but a thrust. The arm stays out, the shaft slides back into the hand
        hand, way = {'strike': ((17, -14), (1, .04)), 'strike2': ((17, -14), (1, .04)), 'up': ((-5, -33), (.12, -1)), 'down': ((2, -9), (-.05, 1))}[n]; src = 'strike' if n == 'strike2' else n
        out[n + '-lumen-spear'] = m[n][:2] + [pose(src, 2, T[k], **({'arc': [m[src][k]['arc'][0], *TIP[n[0]], *m[src][k]['arc'][-2:]]} if k < 5 else {}), stretch=(.55, 1.6) if up else (1.6, .55), under=(hand, way, 14 + d, a - d)) for k, d, a in zip(T, (0, 1, 4, 9, 14), (44 if n[0] == 's' else 36,) * 5)]
        for word, r in (('', 1.15), ('-drawn', 1.15 * 1.35)):
            out[n + '-moonless-katana' + word] = m[n][:2] + [dict(q, stretch=(.8, r) if up else (r, .8)) for q in m[n][2:]]
    return out
def draw(p, hot=0):
    if 'arc' in p and hot and 'stretch' not in p: q = p['arc']; p = dict(p, arc=[*q[:3], float(q[3]) * 1.22, *q[4:]])      # near death his blow reaches a quarter further, and that has to be seen
    g = arc(*p['arc']) if 'arc' in p else np.full((H, W), '.', '<U1')
    if 'arc' in p and 'stretch' in p:
        a, b = (v * (1.22 if hot else 1) for v in p['stretch']); jj, ii = np.mgrid[0:H, 0:W] + .5; jj, ii = np.floor((jj - OY - MIDDLE) / b + MIDDLE + OY).astype(int), np.floor((ii - OX) / a + OX).astype(int); ok = (jj >= 0) & (jj < H) & (ii >= 0) & (ii < W)
        z = np.full((H, W), '.', '<U1'); z[ok] = g[jj[ok], ii[ok]]; g = z; g[int(float(p['arc'][-1])) + OY + 1:] = '.'
    if 'under' in p:
        z = shaft(*p['under'])
        if p.get('dry'): z[OY:] = '.'                      # nothing of it goes into the floor
        g[z != '.'] = z[z != '.']
    if 'skull' in p: k, sx, sy = p['skull'][0], *map(int, p['skull'][1:]); t, cx, cy = SK[k[-1]]
    if 'flame' in p:
        f, fx, fy = FL[hot][p['flame'][0], int(p['flame'][1])]
        if len(p['flame']) > 2: lay(g, f, int(p['flame'][2]) + fx, int(p['flame'][3]) + fy)
        elif k[0] == '-': lay(g, f[:, ::-1], sx + t.shape[1] - cx - fx - f.shape[1], sy + cy + fy)          # he looks the other way
        else: lay(g, f, sx + cx + fx, sy + cy + fy)
    if 'wings' in p: z = wings(p['wings'][0]); g[(z != '.') & (g == '.')] = z[(z != '.') & (g == '.')]
    lay(g, p['body'], *map(int, p['at']))
    if 'core' in p:
        c, x, y = map(int, p['core']); z, ox, oy = CORE[c + hot]
        if c + hot:                                          # a big light warms the cloth round it: two rings, and only cloth takes it
            m = np.zeros(g.shape, bool); m[y + oy + OY:y + oy + OY + z.shape[0], x + ox + OX:x + ox + OX + z.shape[1]] = z != '.'; cloth = np.isin(g, list('kdml'))
            for l, n in (('H', 1 + c + hot), ('s', 1)): g[nd.binary_dilation(m, iterations=n) & cloth] = l
        lay(g, z, x + ox, y + oy)
    if 'skull' in p: lay(g, t[:, ::-1] if k[0] == '-' else t, sx, sy)
    if 'over' in p: lay(g, *p['over'])
    return g
def cut(g): ys, xs = np.nonzero(g != '.'); return g[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min() - OX), int(ys.min() - OY)
def moves(hot=0): m = read(); return {n: [(draw(p, hot), p['ms']) for p in v] for n, v in {**m, **armed(m)}.items()}

# ---------- into the game: a sheet and its list. items is what ArtSheetImporter reads; dx, dy (upper left corner from the foot point) and ms are as in pack.py; times are the lines of Times.txt
def sheet(name, mv, BW=1024):
    x = y = rh = 0; put = []
    for n, v in mv.items():
        for i, (g, ms) in enumerate(v):
            c, dx, dy = cut(g); h, w = c.shape
            if x + w > BW: x, y, rh = 0, y + rh + 1, 0
            put.append((f'{n}_{i}', c, x, y, w, h, dx, dy, ms)); x += w + 1; rh = max(rh, h)
    im = Image.new('RGBA', (BW, y + rh)); items = []
    for n, c, x, y, w, h, dx, dy, ms in put: im.paste(rgba(c, 'Hero'), (x, y)); items.append(dict(name=n, x=x, y=y, w=w, h=h, px=-dx / w, py=(dy + h + UP) / h, dx=dx, dy=dy, ms=ms))
    im.save(os.path.join(OUT, name + '.png'), optimize=True); json.dump(dict(w=im.width, h=im.height, items=items), open(os.path.join(OUT, name + '.json'), 'w')); print(name, im.size, len(items), 'pictures')
    return [' '.join([name, n] + [str(ms) for _, ms in v]) for n, v in mv.items()]

# ---------- looking at it
BG = (82, 77, 98); LINE = (150, 140, 150)
def look(name, k=5, cols=4, hot=0):
    F = [g for g, _ in moves(hot)[name]]; B = [cut(g) for g in F]; x0 = min(b[1] for b in B) - 3; x1 = max(b[1] + b[0].shape[1] for b in B) + 3; y0 = min(b[2] for b in B) - 3; y1 = max(2, max(b[2] + b[0].shape[0] for b in B)) + 2; w, h = x1 - x0, y1 - y0; rows = -(-len(F) // cols); im = Image.new('RGB', (max(w * k * cols, (w + 2) * len(F)), h * k * rows + h + 8), BG); d = ImageDraw.Draw(im)
    for i, g in enumerate(F):
        X, Y = i % cols * w * k, i // cols * h * k; q = rgba(g[y0 + OY:y1 + OY, x0 + OX:x1 + OX], 'Hero')
        for v in range(-70, 71, 5):
            if x0 <= v < x1: d.line((X + (v - x0) * k, Y, X + (v - x0) * k, Y + h * k), fill=(92, 87, 110)); d.text((X + (v - x0) * k + 1, Y), str(v), fill=(150, 145, 160))
            if y0 <= v < y1: d.line((X, Y + (v - y0) * k, X + w * k, Y + (v - y0) * k), fill=(92, 87, 110)); d.text((X, Y + (v - y0) * k), str(v), fill=(150, 145, 160))
        d.line((X, Y + (1 - y0) * k, X + w * k, Y + (1 - y0) * k), fill=LINE); b = q.resize((w * k, h * k), 0); im.paste(b, (X, Y), b); im.paste(q, (4 + i * (w + 2), rows * h * k + 4), q)
    im.save(os.path.join(OUT, f'look_{name}{"_hot" * hot}.png')); print(name, [p['ms'] for p in read()[name]])
def everything(k=5):
    rows = []
    for t, mv in (('', moves()), ('hot ', moves(1))):
        for n, v in mv.items():
            B = [cut(g) for g, _ in v]; up = max(-b[2] for b in B); dn = max(b[2] + b[0].shape[0] for b in B + [(np.zeros((1, 1)), 0, 0)]); lf = max(-b[1] for b in B); rt = max(b[1] + b[0].shape[1] for b in B); w = (lf + rt + 3) * k; im = Image.new('RGB', (w * len(v), (up + dn + 3) * k + 14), BG); d = ImageDraw.Draw(im); d.line((0, (up + 1) * k + 14, im.width, (up + 1) * k + 14), fill=LINE)
            for i, ((c, dx, dy), (_, ms)) in enumerate(zip(B, v)): q = rgba(c, 'Hero').resize((c.shape[1] * k, c.shape[0] * k), 0); im.paste(q, (i * w + (lf + dx) * k, 14 + (up + dy) * k), q); d.text((i * w + 6, 2), f'{t}{n} {i}   {ms} ms' + ('   the blow lands' if n in ('strike', 'strike2', 'up', 'down') and i == 2 else ''), fill=(250, 240, 210))
            rows.append(im)
    im = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 6 for r in rows)), (40, 37, 50)); y = 0
    for r in rows: im.paste(r, (0, y)); y += r.height + 6
    im.save(os.path.join(OUT, 'all.png'), optimize=True); print('all.png', im.size)
def film(k=4, vw=200, vh=132, floor=110):                   # every move three times, true speed, on one floor line with a mark every 11 dots. He goes forward where the game moves him
    fr, du = [], []
    def shot(g, x, y, word, ms):
        im = Image.new('RGB', (vw, vh), BG); d = ImageDraw.Draw(im); d.line((0, floor + 1, vw, floor + 1), fill=LINE); [d.line((q, floor + 2, q, floor + 3), fill=LINE) for q in range(0, vw, 11)]
        if word.endswith('wall'): d.rectangle((int(x) + 8, 0, vw, floor), fill=(58, 54, 72)); d.line((int(x) + 8, 0, int(x) + 8, floor), fill=LINE)
        q = rgba(g, 'Hero'); im.paste(q, (int(x) - OX, floor - OY + int(round(y))), q); im = im.resize((vw * k, vh * k), 0); ImageDraw.Draw(im).text((8, 6), word, fill=(250, 240, 210)); fr.append(im); du.append(ms)
    for t, mv in (('', moves()), ('near death: ', moves(1))):
        still = mv['idle'][0][0]
        for n, v in mv.items():
            x = 40.
            for r in range(3):
                x = x if n == 'run' else 60. if n == 'dash' else 90.; y = 0
                if n == 'jump':                              # as the game picks them: by the speed upwards, the two falling pictures in turn
                    shot(v[0][0], x, 0, t + n, 50); T = 640.
                    for s in range(0, 640, 40): q = s / T; i = 1 if q < .2 else 2 if q < .36 else 3 if q < .5 else 4 if q < .62 else 5 + (s // 80) % 2; shot(v[i][0], x + s * .05, -40 * 4 * q * (1 - q), t + n, 40)
                    shot(v[7][0], x + 32, 0, t + n, 70); shot(v[8][0], x + 32, 0, t + n, 80); shot(still, x + 32, 0, t + n, 250); continue
                for i, (g, ms) in enumerate(v):
                    if n == 'run': shot(g, x, 0, t + n, ms); x = x + STRIDE / 8 if x < vw + 20 else -20.
                    elif n == 'wall': shot(g, x, y - 50, t + n, ms / 2); shot(g, x, y - 43, t + n, ms / 2); y += 14
                    else: shot(g, x, -20 if n == 'down' else 0, t + n, ms); x += {'dash': .48, 'hurt': -.09}.get(n, 0) * ms * (n != 'dash' or i < 3)
                if n in ('strike', 'strike2', 'up', 'down', 'hurt', 'dash', 'kneel'): shot(mv['jump'][5][0] if n == 'down' else still, x, -20 if n == 'down' else 0, t + n, 250)
                if n == 'dead': du[-1] += 600
    cols = [BG, LINE, (250, 240, 210), (58, 54, 72)] + [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in small.PAL['Hero'].values()]; pal = Image.new('P', (1, 1)); pal.putpalette([q for c in cols for q in c] + list(BG) * (256 - len(cols)))
    f = [i.quantize(palette=pal, dither=0) for i in fr]; f[0].save(os.path.join(OUT, 'film.gif'), save_all=True, append_images=f[1:], duration=[max(20, int(d / 10 + .5) * 10) for d in du], loop=0); print('film.gif', len(f), 'pictures', sum(du) / 1000, 's')
def feet():                                                 # the soles of neighbouring pictures laid over each other: moved on by 11 dots they must be the same dots
    F = [g for g, _ in moves()['run']]; ok = True
    for i in range(8):
        a, b = F[i], F[(i + 1) % 8]; A = {x - OX for x in np.nonzero(np.isin(a[OY], list('hbH')))[0]}; B = {x - OX + STRIDE // 8 for x in np.nonzero(np.isin(b[OY], list('hbH')))[0]}
        if A and B and not (i % 4 == 3): good = B <= A; ok &= good or i % 4 == 2; print(i, '->', (i + 1) % 8, 'sole', [int(q) for q in sorted(A)], 'next', [int(q) for q in sorted(B)], 'stands' if good else 'lifts' if i % 4 == 2 else 'SLIDES')
        else: print(i, 'sole', [int(q) for q in sorted(A)], '| in the air' if not A else '| last touch')
    return ok
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 1: [look(n.replace('_hot', ''), hot=int(n.endswith('_hot'))) for n in sys.argv[1:]]
    else: t = sheet('Hero', moves()) + sheet('HeroHot', moves(1)); open(os.path.join(OUT, 'Times.txt'), 'w', newline='\n').write('\n'.join(t) + '\n'); everything(); film(); feet()

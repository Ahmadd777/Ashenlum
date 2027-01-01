# The ends of the town's ground, for the town as it stands now (before step 3). From the project folder:  py -3 Docs/Studio/Design/town_now.py [go]
# Without "go" it only says whether everything still fits. Afterwards: town.py, then PlaceBuilder.Town().
import sys
F = 'Tools/art/pixel/town.py'; raw = open(F, encoding='utf-8', newline='').read(); s = raw.replace('\r\n', '\n'); bad = 0
def ed(a, b):
    global s, bad
    if s.count(a) != 1: bad += 1; print('!!', s.count(a), 'times:', a[:80])
    else: s = s.replace(a, b)
ed("safety((4, 11.5), (32, 11.5), 3.2); post(4, 11.5); post(32, 11.5)",
   "def upright(x, y0, y1): stand(f'upright {x} {y0}', [(x, y0), (x, y1)], False)     # a net that hangs upright: here the way ends, and he cannot fall off it. Picture: side_net (Art)\n"
   "safety((-.5, 11.5), (32.7, 11.5), 3.2); post(32.7, 11.5)                           # from the wall 'left end' on: who slid down the wall fell through\n"
   "[upright(*u) for u in ((34., 7.5, 13.), (125., 9., 57.8))]")
ed("safety((34, 7.5), (76, 7.5), 3.); safety((85, 9), (121, 9), 3.); step(80.5, 9.)", "safety((34, 7.5), (76, 7.5), 3.); safety((76, 7.5), (85, 9), .8); safety((85, 9), (125, 9), 3.); step(80.5, 9.)")
ed("(85, 9), (121, 9))]", "(85, 9), (125, 9))]")
if not bad and 'go' in sys.argv: open(F, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if '\r\n' in raw else s); print('in')
else: print('fits' if not bad else 'DOES NOT FIT')

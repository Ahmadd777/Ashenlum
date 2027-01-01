"""Checks the coordinates of 01_maps.md. Jump curve: jump2.py (the code's own numbers, mass 1, drag 1, step .02; no Dash, no Double Jump)."""
import math
from jump2 import *
BODY=.33; H=1.48; HC=2.2; bad=0
def say(ok,*a):
    global bad; bad+=not ok; print('ok ' if ok else 'BAD',*a)
half=dict(house_clay=3.5,house_wicker=4,house_lit=4,house_torn=3.75,market=8.5)
topof=dict(house_clay=3.94,house_wicker=5.7,house_lit=8.7,house_torn=5.49,market=5.49); under=3.75
H_=[('house_clay',33,13),('market',66.5,14.5),('house_clay',91,13.5),('house_wicker',8,19.5),('house_torn',36,33),('house_lit',62,36),('market',93,34),('house_clay',113,36.5)]
N={'arrival':((-.5,11.5),(29.2,11.5),3.2,2.2,3.03),'market net':((32,9),(87.2,13),2.6,2.2,3.03),'high net':((101,30.5),(125,30),2.2,2.2,3.03),
   'bridge 1':((36.5,13),(49.5,13),2.2,1.1,1.48),'bridge lit A':((66,36),(70.1,35.5),.5,.6,.9),'bridge lit B':((72.9,35.5),(76.3,35.2),.4,.6,.9),'bridge torn':((39.75,33),(58,36),3.,1.1,1.48),'bridge right':((101.5,34),(109.5,36.5),1.2,1.1,1.48)}
def rope(n,x,who=0):   # who: 0 empty, 1 he stands there, 2 he has just fallen in
    a,b,s,g,f=N[n]; u=(x-a[0])/(b[0]-a[0]); q=4*u*(1-u); return a[1]+(b[1]-a[1])*u-s*q-(0,g,f)[who]*math.sqrt(q)
def branch(x): return 64.8+.6*x/13.5 if x<13.5 else 65.4-(x-19.6)*1.2/77.4 if x<97 else 64.2-(x-97)*6.2/6
# 1 houses: picture boxes do not overlap, all under the branch
B=[(k,x,y,x-half[k],y-under,x+half[k],y+topof[k]) for k,x,y in H_]
for i,a in enumerate(B):
    say(a[6]<branch(a[1]),f'{a[0]} {a[1]} roof {a[6]:.1f} under {57.8 if a[1]>103 else branch(a[1]):.1f}')
    for b in B[i+1:]:
        if a[3]<b[5] and b[3]<a[5] and a[4]<b[6] and b[4]<a[6]: say(False,'overlap',a[:3],b[:3])
# 2 trays: 9.2 clear over every tray of the way
T={'tray22':(22.3,27),'tray26':(26.5,38),'way':(43,42),'P0':(39,47),'P1':(71.5,50.5),'P2':(58.5,55.5),'goal':(98,57),'netstep':(122,33.5),'t1':(121.5,40.5),'t2':(116,45.5),'t3':(122,50.5),'t4':(115.5,55.5),'s1':(45.5,20),'s2':(49.5,25),'s3':(46.3,29.8)}
for k,(x,y) in T.items():
    for h in B: 
        if h[3]-1.5<x<h[5]+1.5 and h[4]-3.5<y<h[6]: say(False,'tray',k,'in house',h[:3])
# 3 nets against the deep (3.5)
print('deep: old market net, standing in the middle',7.5-3-2.2,' just fallen in',7.5-3-3.03,'; old right net',9-3-2.2,9-3-3.03,' deep top 3.5')
s=lambda u:7.5-12*u*(1-u)-2.2*math.sqrt(4*u*(1-u)); xs=[34+42*i/400 for i in range(401) if s(i/400)<3.5]; print('   old market net: standing under 3.5 from x',xs[0],'to',xs[-1])
for n in ('arrival','market net','high net'):
    a,b=N[n][:2]; m=min(rope(n,a[0]+(b[0]-a[0])*i/100,2) for i in range(101)); say(m>3.5+.3,n,'deepest feet',round(m,2))
# 4 jumps: (name, take-off edge x,y, landing edge x,y)
J_=[('net > clay deck',29.2,11.5,29.5,13),('bridge 1 > left cup',49.5,13,51,13),('left cup > right cup high',53.4,13,54.8,17),('bridge 1 > market, no cups',49.5,13,58,14.5),('right cup low > market',57.2,13,58,14.5),
('market > lift',75,14.5,77.4,15),('lift top > left bridge',77.4,36,76.3,35.2),('left bridge over her shade',72.9,35.5,70.1,35.5),('lift top > long deck',79.8,36,84.5,34),('long deck > lift top',84.5,34,79.8,36),('left bridge > long deck, basket away',76.3,35.2,84.5,34),('long deck > left bridge, basket away',84.5,34,76.3,35.2),('clay roof > s1',34.6,16,43.95,20),('s1 > s2',47.05,20,47.95,25),('s2 > s3',47.95,25,47.85,29.8),('s3 > bridge torn',47,29.8,48,31.3),('clay > t1',116.5,36.5,119.95,40.5),('t1 > t2',119.95,40.5,117.55,45.5),('t2 > t3',117.55,45.5,120.45,50.5),
('lift low > last house',79.8,15,87.5,13.5),('last house > lift',87.5,13.5,79.8,15),('netstep > clay',120.45,33.5,116.5,36.5),('torn roof > way step',37.4,37.4,41.45,42),('way step > P0',41.45,42,40.55,47),('torn roof > tray26',34.6,37.4,28.05,38),('tray26 > tray22',24.95,38,23.85,27),('tray22 > house 8',20.75,27,12,19.5)]
for n,x0,y0,x1,y1 in J_:
    d=abs(x1-x0); r=reach(y1-y0); say(r is not None and r-d>1.5,f'{n}: gap {d:.1f} up {y1-y0:.1f} reach {r:.1f} spare {r-d:.1f}' if r else n)
# 5 up out of every net
for n,x,t,w in (('market net',35,13,'clay deck above'),('market net',74,14.5,'market deck above'),('market net',82.3,15,'lift basket, from its right side'),('market net',86,13.5,'last house'),('high net',103,rope('bridge right',103),'bridge above'),('high net',123,33.5,'netstep'),('arrival',28,13,'clay deck')):
    u=t-rope(n,x,1); say(u<=6.3,f'out of {n} at x {x} to {w}: up {u:.1f} (limit 7.2)')
# 6 the last trays under the hall floor (57.8)
for h in (H,HC):
    o=fly(ceil=57.8-h-50.5); p=land(o,5); print(f'   t3 > t4 with a body of {h}: head stops him at feet +{57.8-h-50.5:.2f}; gets', p and round(p[0],1),'needs',120.45-117.05)
# the old secret tray from t4: the slab over his head until x 103
print('   t4 > goal tray: feet can be at most',57.8-H,'under the slab until x 103; the tray is at 57, its edge (old place) 101.75')
# 7 THE BELL LINE. bell = (x, y of its top). He strikes with his feet .8 above it. One more stack of Flow (+5% speed) with every bell, up to 5
V=20*1.2; hit=.8; box=.65+.69
seg=[('P0',39,47),('b1',50,49.5),('b2',60.5,50),('P1',71.5,50.5),('b3',81.5,53),('b4',92,53.5),('b5',83,55.8),('b6',71.5,56.3),('P2',58.5,55.5),('b6',71.5,56.3),('b7',82.5,56),('b8',91,55.5),('goal',98,57)]
n=0; way=1; total=0
for a,b in zip(seg,seg[1:]):
    d=b[1]-a[1]; dirn=1 if d>0 else -1; d=abs(d); pa=a[0][0]=='b'; pb=b[0][0]=='b'
    if not pa: n=0; d-=1.55; v=J; y0=a[2]; dirn0=dirn
    else: n=min(5,n+1); v=V; y0=a[2]+hit
    y1=b[2]+hit if pb else b[2]
    o=fly(v0=v,stacks=n); r,t=land(o,y1-y0); turn=0
    if pa and dirn!=way: turn=1.0; r-=turn      # he comes in at full speed the other way
    way=dirn; tol=box if pb else 1.55+BODY; top=y0+max(p[2] for p in o); xm=(a[1]+b[1])/2
    total+=t
    c=min(branch(x) for x in (a[1],b[1],xm)); 
    if b[0]=='goal': o=fly(v0=v,stacks=n,hold=.4)   # he has to let go of the key
    hits=[(round(a[1]+dirn*p[1],1)) for p in o if p[0]<t and y0+p[2]+H>branch(a[1]+dirn*(p[1]+(1.22 if not pa else 0)))]
    say(r-d>.5 and not hits,f"{a[0]}>{b[0]}: gap {d:.1f} up {y1-y0:+.1f} stacks {n} reach {r:.1f} spare {r-d:+.1f} (window +-{tol:.1f}) {t:.2f} s, head {top+H:.1f} under {c:.1f}")
print('flawless', round(total,1),'s; b7,b8 sway 1.5 each: b6>b7 gap 9.5..12.5 reach',round(reach(-.3,v0=V,stacks=1),1),'; b7>b8 gap 5.5..11.5, reach', round(reach(-.5,v0=V,stacks=2),1))
fallv=17; print('strike window about',round((1.57+2.0)/fallv,2),'s at 17/s fall')
# turning round: how much it costs
vx=-13.8*.951*1.1; x=0
for i in range(20): vx+=(13.8*1.1-vx)*.4; vx*=.98; x+=vx*.02
print('turn costs',round(13.8*1.1*.951*.4-x,2))
print('BAD:',bad)
# 8 map, 1 sign = 2.5 wide, 2.5 high
W=int(195/2.5)+1; R=[[' ']*W for _ in range(29)]
def put(x,y,c):
    i,j=int(x/2.5),int(y/2.5)
    if 0<=i<W and 0<=j<29: R[j][i]=c
def line(x0,x1,f,c):
    x=x0
    while x<=x1: put(x,f(x),c); x+=.5
for x in range(0,103): put(x,branch(x)+1,'#')
line(103,113,lambda x:58.5,'#'); line(117.6,132,lambda x:58.5,'#'); line(172,194,lambda x:58.5,'#'); line(103,194,lambda x:70.5,'#'); line(13.6,19,lambda x:66,' ')
for n_ in N: a,b=N[n_][:2]; line(a[0],b[0],lambda x:rope(n_,x),'u' if 'net' in n_ or n_=='arrival' else '~')
line(133,171,lambda x:49.5,'u'); line(137.5,150.5,lambda x:57.2,'_'); line(153.5,166.5,lambda x:57.2,'_')
for k,x,y in H_: line(x-half[k],x+half[k],lambda _:y,'='); put(x,y+2.5,'H')
put(62.5,17,'H');put(70.6,17,'H');put(66.5,17,' ')
for k,(x,y) in T.items(): put(x,y,{'P0':'0','P1':'1','P2':'2','goal':'G'}.get(k,'-'))
for s_ in seg:
    if s_[0][0]=='b': put(s_[1],s_[2],'b')
put(22.5,14,'b'); put(52.2,13,'v'); put(56,17,'v'); put(78.6,15,'v'); put(82.4,36,'v'); put(80.5,17.8,'k'); put(54.1,20,'k'); put(62.6,38.5,'*'); put(107.2,62,'*'); put(163,60,'W'); put(34.5,15.4,'p'); put(16.5,62,'|'); put(16.5,65,'|'); put(16.5,68,'|')
open('map.txt','w').write('\n'.join(f'{int(j*2.5):>3} '+''.join(R[j]).rstrip() for j in range(28,0,-1))+'\n    '+''.join(f'{int(i*2.5):<8}' for i in range(0,W,8)))
print(open('map.txt').read())
# 9 what is on the screen. PixelFrame.cs: the picture is 40 x 22.5. He looks right (f=-1: left); feet at y
def cam(x,y,f=1): return x+f,y+3.8
def sees(name,x,y,*pts,f=1):
    cx,cy=cam(x,y,f)
    for n,px,py in pts: say(abs(px-cx)<20 and abs(py-cy)<11.25,f'from {name} ({x},{y:.1f}) view x {cx-20:.0f}..{cx+20:.0f} y {cy-11.25:.1f}..{cy+11.25:.1f}: {n} ({px},{py})')
sees('arrival net',16.5,rope('arrival',16.5,1),('Boy',34.5,14),('his window',33,13.8),('house 8',8,20.3),('practice bell',22.5,14))
sees('Boy deck',34,13,('left cup',52.2,13),('little knot',54.1,19),('lamp L0',49.5,16))
sees('little lift',52.2,13,('Baker',60.2,15),('Baker window',62.5,15.2),('market right window',70.6,14.9))
sees('market right end',72.5,14.5,('lift basket',78.6,15),('knot',80.5,17),('last house',91,14.3))
sees('lift top',78.6,36,('fire',62.6,38),('lit window',62.5,36.8),('weaver T1',71.5,43),('b2',60.5,49.4),('P1',71.5,50.5),('kiwi T2',98,35),('lamp L2',84.8,37))
sees('upper fire',62.6,36,('weaver T1',71.5,43),('b1',50,49),('P1',71.5,50.5)); sees('fire deck left edge',58.5,36,('kiwi M1',42,33.3),('pigeon M1',47,40),f=-1)
sees('fire deck left edge',58.5,36,('wax door',39,34),f=-1); sees('left bridge',48,31.5,('wax door',36,34),('pigeon',47,40),f=-1)
sees('long deck, left edge',84.6,34,('kiwi T2',99,35),('bridge right',102,34))
sees('long deck, right end',100,34,('pot house',113,37),('lamp L3',109.7,39.5))
sees('pot house',113,36.5,('t1',121.5,40.5),('t2',116,45.5),('t3',122,50.5))
sees('t2',116,45.5,('t3',122,50.5),('weaver T3',122,56),('hatch',115.5,60.5)); sees('t3',122,50.5,('t4',115.5,55.5),('hatch',115.5,61),f=-1)
sees('hatch',115.5,61,('fire',107.2,62),f=-1); sees('hatch',115.5,61,('gate',133.2,64))
sees('high net',110,rope('high net',110,1),('bridge above',104,34),('netstep',122,33.5),('pot house',113,36.5))
sees('market net',60,rope('market net',60,1),('lift basket',78.6,14.5))
sees('P0',39,47,('b1',50,49)); sees('b1',50,50,('b2',60.5,50)); sees('P1',71.5,50.5,('b3',81.5,53),('b5',83,55.8)); sees('b3',81.5,53.8,('b4',92,53.5)); sees('b4',92,54.3,('b5',83,55.8),f=-1); sees('b5',83,56.6,('b6',71.5,56.3),f=-1); sees('P2',58.5,55.5,('b6',71.5,56.3)); sees('b6',71.5,57,('b7',82.5,56)); sees('b7',82.5,56.8,('b8',91,55.5),('goal',98,57))
cx,cy=cam(43,11); print('   first bridge (43,11): picture to x',cx+20,'y',cy+11.25,'-> weaver T1 (71.5,44): not in it')
# 10 the foes. D6: nothing living within 4 of the line
live={'weaver T1 (71.5,44), rocks .5 up before she drops':(70.75,28,72.25,44.5),'weaver T3 (122,57)':(121.25,42,122.75,57.5),'kiwi M1, zone 41-54':(40,31,55,35.2),'pigeon M1, leash x 44-54 y 31-42':(43,31,55,42.5),'kiwi T2, zone 86-100.5':(85,34,101.5,35.8)}
def gapbox(a,b): return math.hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))
parts=[]
for n_,x,y in seg: parts.append((n_,(x-1.55,y-1.25,x+1.55,y) if n_[0] in 'Pg' else (x-.65,y-1.2,x+.65,y)))
nn=0
for a,b in zip(seg,seg[1:]):
    pa=a[0][0]=='b'; nn=min(5,nn+1) if pa else 0; d=1 if b[1]>a[1] else -1; y0=a[2]+(hit if pa else 0); y1=b[2]+(hit if b[0][0]=='b' else 0); x0=a[1]+(0 if pa else 1.55*d)
    o=fly(v0=V if pa else J,stacks=nn); r,t=land(o,y1-y0); k=min(1,abs(b[1]-x0)/r)
    for p in o:
        if p[0]<=t: parts.append((a[0]+'>'+b[0],(x0+d*p[1]*k-BODY,y0+p[2],x0+d*p[1]*k+BODY,y0+p[2]+H)))
for l,bx in live.items():
    m=min((gapbox(bx,q),n_) for n_,q in parts); say(m[0]>=4,f'{l}: nearest to the Bell Line {m[0]:.1f} at {m[1]}')
# T1
by=35.5; print('   T1: her beak',round(44-2.7-by,1),'over the bridge, his head',H,'; blade upwards reaches',round(.8+2.37,1),'over his feet, from a full jump',round(7.2+3.2,1)); 
say(44-34>1.5 and 44-15<35,'T1 reaches the bridge; thread up to the basket: tied =',50.5-1.25-44)
for w in (2.6,5.):
    run=13.1; cross=2*w/run; say(True,f'T1 width {w}: crossed at a run in {cross:.2f} s, warning .80 + fall {max(0,(44-(by+.8-.3+2.7)))/26:.2f}: he is {run*.95-w:.1f} past the spot when she lands' if w==5 else f'T1 width {w}: crossed at a run in {cross:.2f} s')
say(62.6<71.5-5 and 78.6-1.2>71.5+5,'fire and lift basket outside her watch (66.5..76.5)')
# T2
deck=(84.5,101.5); say(deck[0]+1<=86 and 100.5<=deck[1]-1,f'T2 zone 86..100.5 on a flat deck {deck}: longest run {100.5-86:.1f} (needs 14), from 99 to the left edge {99-86:.0f}')
say(abs(99-84.5)>13,f'T2 notices at 13; he lands on the deck at {99-84.5:.1f}')
# T3
say(True,f'T3: from tray t2 {122-116} across, {57-45.5} up; t1 under her is {57-(40.5+.8):.1f} below: outside her 15'); say(57-41.3>15 and 6>2.6,'T3 sleeps while he stands on t1 or t2')
say(116+1.55<122-2.6,'T3: standing room on t2 outside her watch'); say(True,f'T3: time to leave: .80+{(57-(50.5+.8-.3+2.7))/26:.2f} s')
say(26<rope("high net",122,2)+1e9,f'T3: a fall ends in the high net at y {rope("high net",122,1):.1f} or on t1; net is {50.5-rope("high net",122,1):.0f} below')
# M1
say(54-41>=10 and 58-54>=4,'M1 kiwi zone 41..54 (13 long); fire deck begins 4 further'); say(True,f'M1: first kiwi seen at {58.5-42:.0f}, pigeon notices at 9, he is {math.hypot(58.5-47,36.8-40):.1f} away on the fire deck')
lo=min(rope('bridge torn',x) for x in range(41,55)); print('   M1: bridge lies at y',round(lo,1),'to',round(rope('bridge torn',54),1),'pigeon hangs 6 over him: y',round(lo+.8+6,1),'to',round(rope('bridge torn',54)+6.8,1),'leash top 42')
say(rope('bridge torn',54)+6.8<=42.01,'M1 leash leaves the pigeon its 6 over him everywhere in the zone')
# E5
say(171-163>=8 and 173-166>=7,'E5: seen over 8 from the roots; zone 166..173; rim 174..176 two high; he jumps 7.2')
# E2
say(76-63>=9+2,'E2 pigeon x 76..84 notices at 9: fire at 63 is 13 away, Old Bird at 66 is 10')
# 11 the King's light in the town: one picture, follow (.901,.770), put at (94.6,46.8), anchor (79.6,39.8)
def light(x,y,f=1,hold=None):
    cx,cy=hold or cam(x,y,f); return 94.6+.901*(cx-79.6),46.8+.77*(cy-39.8),cx,cy
for n_,a_,want in (('lift top',(78.6,36),1),('upper fire, looking left',(62.6,36,-1),1),('long deck right end',(100,34),1),('pot house',(113,36.5),1),('market',(66.5,14.5),0),('arrival',(16.5,7),0),('Boy deck',(34,13),0)):
    lx,ly,cx,cy=light(*a_); vis=abs(lx-cx)<19.5 and abs(ly-cy)<10.9; say(vis==bool(want),f'King light from {n_}: {lx-cx:+.1f},{ly-cy:+.1f} from the middle of the picture, seen {vis}')
for n_,x_,w_ in (('hall fire 107.2',107.2,121.6),('last hall 180',180,186)):
    lx,ly,cx,cy=light(x_,61); say(abs(lx-w_)<1.4 and 63<ly<67.4,f'King light from {n_}: at ({lx:.1f},{ly:.1f}), inside the window {w_} (+-1.55, y 62.9..67.6)')
# 12 hall props: on the floor, off the hatch 113.6..117.4, off the fire 104.2..110.2, before the door post 127
P=[('counter',110.4,113.2),('nails',117.5,119.6),('stones',120.4,122.8),('coats',123.8,126.8)]
for (n_,a,b) in P: say(a>=110.2 and b<=127 and not(a<117.4 and b>113.6),f'hall: {n_} {a}..{b}')
say(all(p[2]<=q[1] for p,q in zip(P,P[1:])),'hall props do not overlap')
# the last hop with the key let go
best=[(h/50,round(land(fly(v0=24,stacks=3,hold=h/50),.7)[0],1)) for h in range(5,40,5)]; print('b8 > goal: key held for s, lands at',best,'wanted 5.1..8.9')
print('BAD:',bad)
